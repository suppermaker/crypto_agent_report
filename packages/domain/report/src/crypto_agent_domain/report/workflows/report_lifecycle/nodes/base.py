from __future__ import annotations

from contextlib import asynccontextmanager
from pathlib import Path
from types import SimpleNamespace
from typing import Any

from langchain.agents import create_agent
from langchain_core.callbacks.manager import adispatch_custom_event
from langchain_core.messages import AIMessage, AnyMessage, RemoveMessage, SystemMessage, ToolMessage
from langchain_core.runnables import RunnableConfig
from langchain_core.runnables.config import ensure_config, get_async_callback_manager_for_config

from crypto_agent_infra.llm.completion.qwen import qwen3_max
from crypto_agent_domain.report.tools.sessions import FileSessionStore
from crypto_agent_domain.report.domain.report_memory import MemoryNamespace, ReportMemoryService
from crypto_agent_domain.report.domain.report_memory.message_archive import (
    CallableSummaryGenerator,
    GeneratedConversationSummary,
    MessageArchiveService,
    StructuredConversationSummary,
)
from crypto_agent_domain.report.middleware import build_memory_context
from crypto_agent_domain.report.domain.material_extraction import tokenize_unicode
from crypto_agent_domain.report.token_budget import available_input_tokens, estimate_tokens

from ..context import (
    DirWatchConfig,
    ReportState,
    build_ctx_buffer,
    build_snapshot,
    clamp_summaries,
    refresh_snapshot,
    store_tool_result,
)
from ..lifecycle import ReportSession, ServiceResult, UserIntent
from ..prompts import build_system_prompt
from ..tools import read_local_file, read_published_report_chapter, run_image_agent_tool
from ..runtime_config import (
    DEFAULT_CHAPTER_ID,
    LOGGER,
    _build_lifecycle_store,
    _build_memory_artifact_object_store,
    _configurable,
    _lifecycle_runtime_config,
)

WINDOW_SIZE = 6
SUMMARY_TRIGGER_EVENTS = 12
SUMMARY_RETAIN_MESSAGES = 6

_BASE_AGENT = create_agent(
    model=qwen3_max,
    tools=[read_local_file, read_published_report_chapter, run_image_agent_tool],
    system_prompt=build_system_prompt(phase="orchestrator"),
    state_schema=ReportState,
)

async def _emit_content(message: str, config: RunnableConfig | dict[str, Any] | None) -> None:
    LOGGER.info("[report_orchestrator] %s", str(message).strip())
    callback_manager = get_async_callback_manager_for_config(ensure_config(config))
    if callback_manager.parent_run_id is None:
        return
    await adispatch_custom_event(
        "content::custom",
        {"chunk": SimpleNamespace(content=message)},
        config=config,
    )


async def _emit_thinking_start(config: RunnableConfig | dict[str, Any] | None) -> None:
    callback_manager = get_async_callback_manager_for_config(ensure_config(config))
    if callback_manager.parent_run_id is None:
        return
    await adispatch_custom_event("thinking::beginning", {}, config=config)


async def _emit_thinking_end(config: RunnableConfig | dict[str, Any] | None) -> None:
    callback_manager = get_async_callback_manager_for_config(ensure_config(config))
    if callback_manager.parent_run_id is None:
        return
    await adispatch_custom_event("thinking::ending", {}, config=config)


@asynccontextmanager
async def _fold_process_logs(config: RunnableConfig | dict[str, Any] | None):
    await _emit_thinking_start(config)
    try:
        yield
    finally:
        await _emit_thinking_end(config)


async def _fail_lifecycle_stage(
    *,
    stage_label: str,
    result: ServiceResult,
    config: RunnableConfig | dict[str, Any] | None,
    close_process_logs: bool = False,
) -> dict[str, Any]:
    message = _format_lifecycle_failure_message(stage_label, result)
    LOGGER.error(
        "[report_orchestrator] %s failed error_code=%s details=%s",
        stage_label,
        result.error_code,
        result.error_details,
    )
    if close_process_logs:
        await _emit_thinking_end(config)
    await _emit_content(f"{message}\n", config)
    return {
        "service_result": result,
        "lifecycle_status": "failed",
        "process_logs_fold_open": False,
        "messages": [AIMessage(content=message)],
    }


def _format_lifecycle_failure_message(stage_label: str, result: ServiceResult) -> str:
    message = f"{stage_label}失败：{result.message or result.error_code or '未知错误'}"
    data = result.data if isinstance(result.data, dict) else {}
    failed_chapters = data.get("failed_chapters")
    if isinstance(failed_chapters, list) and failed_chapters:
        names = []
        for item in failed_chapters[:3]:
            if not isinstance(item, dict):
                continue
            title = str(item.get("chapter_title") or item.get("section_id") or "").strip()
            reason = str(item.get("message") or item.get("error_class") or "").strip()
            if title and reason:
                names.append(f"{title}（{reason}）")
            elif title:
                names.append(title)
        if names:
            suffix = "等" if len(failed_chapters) > len(names) else ""
            message += f"。失败章节：{'、'.join(names)}{suffix}"
    generated_data_path = data.get("generated_data_path")
    if generated_data_path:
        message += f"。已保存已完成章节到：{generated_data_path}"
    writer_run_id = data.get("writer_run_id")
    if writer_run_id:
        message += f"。数据库写作任务：{writer_run_id}"
    missing_variable = data.get("missing_variable")
    if missing_variable:
        message += f"。缺失模板变量：{missing_variable}"
    return message


def _last_user_text(messages: list[AnyMessage] | None) -> str:
    """提取最近一条用户文本，作为缺省当前任务描述。"""
    for message in reversed(messages or []):
        if isinstance(message, dict):
            role = message.get("type") or message.get("role")
            content = message.get("content", "")
        else:
            role = getattr(message, "type", None) or getattr(message, "role", None)
            content = getattr(message, "content", "")
        if role not in {"human", "user"}:
            continue
        if isinstance(content, str):
            return content
        return str(content)
    return ""


def get_current_section_task(state: ReportState | dict[str, Any]) -> dict[str, Any]:
    """从状态中构建当前任务；没有章节任务时回退为 orchestrator 通用任务。"""
    section_task = state.get("section_task")
    if isinstance(section_task, dict):
        return dict(section_task)
    chapter_id = state.get("current_chapter_id") or DEFAULT_CHAPTER_ID
    prompt = state.get("current_task_prompt") or _last_user_text(state.get("messages"))
    return {"chapter_id": chapter_id, "prompt": prompt}


def _ctx_artifact_store(state: ReportState | dict[str, Any], config: RunnableConfig | dict[str, Any] | None) -> FileSessionStore:
    """为工具大结果缓存选择物理根目录；逻辑 key 仍由 ctx_artifacts 管理。"""
    cfg = _configurable(config)
    root = cfg.get("ctx_artifacts_root") or state.get("ctx_artifacts_root")
    if not root:
        root = Path.cwd() / "output"
    return FileSessionStore(root)


def _metrics_summary(generated_data_path: str) -> str:
    """生成稳定、低成本的目录摘要，避免 Turn 0 读取大文件内容。"""
    root = Path(generated_data_path).expanduser()
    if not root.exists():
        return "数据目录不存在"
    file_count = 0
    total_bytes = 0
    for path in root.rglob("*"):
        if not path.is_file():
            continue
        file_count += 1
        total_bytes += path.stat().st_size
    return f"文件数：{file_count}；总字节数：{total_bytes}"


def prepare_context_state(
    state: ReportState | dict[str, Any],
    config: RunnableConfig | dict[str, Any] | None = None,
    dir_watch_config: DirWatchConfig | None = None,
) -> dict[str, Any]:
    """准备本 turn 的 snapshot 与 ctx_buffer，返回可直接 merge 的 replace 字段。"""
    cfg = _configurable(config)
    current_turn = int(state.get("current_turn", 0) or 0)
    snapshot = dict(state.get("snapshot") or {})
    generated_data_path = state.get("generated_data_path") or cfg.get("generated_data_path")
    watch_cfg = dir_watch_config or DirWatchConfig()

    if generated_data_path and not snapshot:
        snapshot = build_snapshot(str(generated_data_path), metrics_extractor=_metrics_summary)
    elif generated_data_path and snapshot and current_turn % max(watch_cfg.check_every_n_turns, 1) == 0:
        refreshed = refresh_snapshot(snapshot, watch_cfg)
        if refreshed is not None:
            snapshot = refreshed

    runtime_state = {**state, "snapshot": snapshot}
    summaries = clamp_summaries(runtime_state.get("summaries", {}) or {})
    runtime_state["summaries"] = summaries
    section_task = get_current_section_task(runtime_state)
    ctx_buffer = build_ctx_buffer(
        runtime_state,
        section_task,
        prev_chapter_id=state.get("prev_chapter_id"),
    )

    thread_id = state.get("thread_id") or cfg.get("thread_id")
    updates: dict[str, Any] = {
        "snapshot": snapshot,
        "summaries": summaries,
        "ctx_buffer": ctx_buffer,
        "current_turn": current_turn + 1,
        "current_chapter_id": section_task.get("chapter_id") or DEFAULT_CHAPTER_ID,
    }
    if thread_id:
        updates["thread_id"] = thread_id
    return updates


def _runtime_messages(state: ReportState | dict[str, Any], ctx_buffer: str) -> list[AnyMessage]:
    """构建本次模型输入：ctx_buffer 承载业务上下文，历史消息只取滑动窗口。"""
    window = list(state.get("messages") or [])[-WINDOW_SIZE:]
    return [SystemMessage(content=ctx_buffer)] + window


async def _generate_structured_summary(
    events: list[Any],
    previous: StructuredConversationSummary | None,
    model: Any,
) -> dict[str, Any]:
    """Invoke the configured report model through a strict structured-output boundary."""
    if model is None:
        raise ValueError("conversation_summary_model is required when summary compaction is enabled")
    structured_model = model.with_structured_output(GeneratedConversationSummary)
    history = [event.content for event in events]
    prompt = (
        "将以下对话归纳为结构化长期摘要。只保留明确事实、决策、偏好、约束、"
        "未解决问题、被否定的假设和工件引用；不得臆测。系统会覆盖标识和水位字段。\n"
        f"已有摘要：{previous.model_dump(mode='json') if previous else None}\n"
        f"新增归档事件：{history}"
    )
    result = await structured_model.ainvoke(prompt)
    if isinstance(result, (GeneratedConversationSummary, StructuredConversationSummary)):
        return result.model_dump(mode="json")
    if isinstance(result, dict):
        return result
    raise TypeError("conversation summary model returned an unsupported result")


async def _sanitize_tool_messages(
    messages: list[AnyMessage],
    state: ReportState | dict[str, Any],
    config: RunnableConfig | dict[str, Any] | None,
) -> tuple[list[AnyMessage], dict[str, dict[str, Any]]]:
    """将返回状态中的大 ToolMessage 落盘并替换为摘要，避免后续 turn 堆积原文。"""
    ctx_artifacts: dict[str, dict[str, Any]] = dict(state.get("ctx_artifacts") or {})
    if not messages:
        return messages, ctx_artifacts
    if not any(isinstance(message, ToolMessage) for message in messages):
        return messages, ctx_artifacts

    store = _ctx_artifact_store(state, config)
    runtime_cfg = _lifecycle_runtime_config(state, config)["configurable"]
    thread_id = str(state.get("thread_id") or runtime_cfg.get("thread_id") or "")
    owner_user_id = str(state.get("owner_user_id") or runtime_cfg.get("user_id") or "")
    tenant_id = str(state.get("tenant_id") or runtime_cfg.get("tenant_id") or "")
    object_store = _build_memory_artifact_object_store(runtime_cfg)
    manifest_store = _build_lifecycle_store(_lifecycle_runtime_config(state, config)).session_store
    namespace = None
    if owner_user_id and tenant_id and thread_id:
        namespace = MemoryNamespace(
            tenant_id=tenant_id,
            owner_user_id=owner_user_id,
            thread_id=thread_id,
            report_id=state.get("active_report_id"),
            version_id=state.get("active_version_id"),
        )
    elif object_store is not None:
        raise ValueError("tenant_id, owner_user_id and thread_id are required for remote tool artifacts")
    chapter_id = str(state.get("current_chapter_id") or DEFAULT_CHAPTER_ID)
    output: list[AnyMessage] = []

    for message in messages:
        if not isinstance(message, ToolMessage):
            output.append(message)
            continue
        raw = message.content if isinstance(message.content, str) else str(message.content)
        entry = await store_tool_result(
            tool_call_id=message.tool_call_id,
            tool_name=message.name or "tool",
            raw_result=raw,
            chapter_id=chapter_id,
            thread_id=namespace.namespace_id if namespace is not None else thread_id,
            session_store=store,
            namespace=namespace,
            object_store=object_store,
            manifest_store=manifest_store if object_store is not None else None,
        )
        ctx_artifacts[message.tool_call_id] = entry
        if entry["inline"]:
            output.append(message)
            continue
        summary = f"工具结果已落盘：{entry['path']}\n摘要：{entry['summary']}"
        output.append(
            ToolMessage(
                content=summary,
                tool_call_id=message.tool_call_id,
                name=message.name,
                id=message.id,
                status=message.status,
            )
        )
    return output, ctx_artifacts


async def _append_memory_context(
    state: ReportState | dict[str, Any],
    config: RunnableConfig | dict[str, Any] | None,
    ctx_buffer: str,
) -> str:
    cfg = _lifecycle_runtime_config(state, config)["configurable"]
    tenant_id = str(state.get("tenant_id") or cfg.get("tenant_id") or "crypto_agent").strip()
    owner_user_id = str(state.get("owner_user_id") or cfg.get("user_id") or "").strip()
    thread_id = str(state.get("thread_id") or cfg.get("thread_id") or "").strip()
    if not owner_user_id or not thread_id:
        if state.get("report_session") is not None:
            raise ValueError("owner_user_id and thread_id are required for report memory")
        return ctx_buffer
    namespace = MemoryNamespace(
        tenant_id=tenant_id,
        owner_user_id=owner_user_id,
        thread_id=thread_id,
        report_id=state.get("active_report_id"),
        version_id=state.get("active_version_id"),
    )
    # Memory authority must share the lifecycle store's physical tenant/user scope.
    # Constructing FileSessionStore from lifecycle_root directly would read a
    # different, unscoped tree in production.
    session_store = _build_lifecycle_store(
        _lifecycle_runtime_config(state, config)
    ).session_store
    service = ReportMemoryService(session_store)
    records = await service.list_active(namespace, report_id=state.get("active_report_id"))
    task_text = str(
        state.get("current_task_prompt")
        or state.get("user_text")
        or state.get("question")
        or ""
    ).casefold()
    terms = set(tokenize_unicode(task_text)) if task_text else set()

    def relevance(record: Any) -> tuple[int, float, str]:
        record_terms = set(tokenize_unicode(
            f"{record.subject} {record.predicate} {record.content} {record.value}"
        ))
        return (len(terms.intersection(record_terms)), record.confidence, record.updated_at)

    records = sorted(records, key=relevance, reverse=True)[:32]
    input_budget = available_input_tokens(
        context_window_tokens=int(cfg.get("report_context_window_tokens", 8192)),
        output_reserve_tokens=int(cfg.get("report_output_reserve_tokens", 2048)),
    )
    remaining_budget = input_budget - estimate_tokens(ctx_buffer) - 1
    if remaining_budget <= 0 and records:
        LOGGER.warning("report memory omitted because the input token budget is exhausted")
        return f"{ctx_buffer}\n\n[MEMORY_OMITTED count={len(records)} reason=token_budget]"
    memory_context = build_memory_context(records, max_tokens=max(0, remaining_budget))
    if not memory_context:
        return ctx_buffer
    return f"{ctx_buffer}\n\n{memory_context}"


async def run_context_aware_agent(
    state: ReportState | dict[str, Any],
    config: RunnableConfig | dict[str, Any] | None = None,
    runtime_agent: Any = _BASE_AGENT,
) -> dict[str, Any]:
    """执行上下文感知 orchestrator，并只把新消息和 replace 字段写回父图。"""
    prepared = prepare_context_state(state, config)
    runtime_state = {**state, **prepared}
    cfg = _lifecycle_runtime_config(runtime_state, config)["configurable"]
    owner_user_id = str(runtime_state.get("owner_user_id") or cfg.get("user_id") or "")
    thread_id = str(runtime_state.get("thread_id") or cfg.get("thread_id") or "")
    if owner_user_id and thread_id:
        namespace = MemoryNamespace(
            tenant_id=str(runtime_state.get("tenant_id") or cfg.get("tenant_id") or "crypto_agent"),
            owner_user_id=owner_user_id,
            thread_id=thread_id,
            report_id=runtime_state.get("active_report_id"),
            version_id=runtime_state.get("active_version_id"),
        )
        event_store = _build_lifecycle_store(
            _lifecycle_runtime_config(runtime_state, config)
        ).session_store
        archive_service = MessageArchiveService(event_store)
        await archive_service.archive(
            namespace.namespace_id,
            list(runtime_state.get("messages") or []),
        )
        summary = await archive_service.latest_summary(namespace.namespace_id)
        if summary is not None:
            summary_context = summary.render_context()
            if summary_context:
                input_budget = available_input_tokens(
                    context_window_tokens=int(cfg.get("report_context_window_tokens", 8192)),
                    output_reserve_tokens=int(cfg.get("report_output_reserve_tokens", 2048)),
                )
                remaining = input_budget - estimate_tokens(prepared["ctx_buffer"]) - 1
                if estimate_tokens(summary_context) > remaining:
                    LOGGER.warning("structured conversation summary omitted because the token budget is exhausted")
                    prepared["ctx_buffer"] = (
                        f"{prepared['ctx_buffer']}\n\n[CONVERSATION_SUMMARY_OMITTED reason=token_budget]"
                    )
                else:
                    prepared["ctx_buffer"] = f"{prepared['ctx_buffer']}\n\n{summary_context}"
    prepared["ctx_buffer"] = await _append_memory_context(runtime_state, config, prepared["ctx_buffer"])
    runtime_state["ctx_buffer"] = prepared["ctx_buffer"]
    runtime_messages = _runtime_messages(runtime_state, prepared["ctx_buffer"])
    agent_input = {**runtime_state, "messages": runtime_messages}

    if hasattr(runtime_agent, "ainvoke"):
        result = await runtime_agent.ainvoke(agent_input, config=config)
    else:
        result = runtime_agent.invoke(agent_input, config=config)

    result_messages = list((result or {}).get("messages") or [])
    new_messages = result_messages[len(runtime_messages) :]
    sanitized_messages, ctx_artifacts = await _sanitize_tool_messages(new_messages, runtime_state, config)

    # Archive the complete model exchange, then compact only after the summary
    # watermark is durably committed. RemoveMessage updates are intentionally
    # emitted after the generated messages so LangGraph can apply both safely.
    compaction_updates: list[Any] = []
    if owner_user_id and thread_id:
        archive_events = await archive_service.archive(
            namespace.namespace_id,
            new_messages,
        )
        cfg_summary_model = cfg.get("conversation_summary_model") or qwen3_max
        if archive_events:
            trigger = int(cfg.get("conversation_summary_min_events", SUMMARY_TRIGGER_EVENTS))
            retain = int(cfg.get("conversation_summary_retain_messages", SUMMARY_RETAIN_MESSAGES))
            generator = CallableSummaryGenerator(
                lambda events, previous: _generate_structured_summary(
                    events, previous, cfg_summary_model
                )
            )
            summary_object_store = _build_memory_artifact_object_store(cfg)
            _, removed_ids = await archive_service.generate_and_commit_summary(
                namespace.namespace_id,
                generator,
                min_events=trigger,
                retain_events=retain,
                object_store=summary_object_store,
                artifact_namespace=namespace if summary_object_store is not None else None,
                artifact_manifest_store=event_store if summary_object_store is not None else None,
            )
            compaction_updates = [RemoveMessage(id=message_id) for message_id in removed_ids]

    return {
        **prepared,
        "ctx_artifacts": ctx_artifacts,
        # Reducer updates are ordered deliberately: add this turn's model output,
        # then remove messages covered by the durably committed summary.
        "messages": [*sanitized_messages, *compaction_updates],
    }


async def orchestrator_node(state: ReportState, config: RunnableConfig) -> dict[str, Any]:
    """LangGraph 节点入口：负责上下文准备、模型调用和工具结果瘦身。"""
    return await run_context_aware_agent(state, config)


def _session_from_state(state: ReportState | dict[str, Any]) -> ReportSession:
    session = state.get("report_session")
    if isinstance(session, ReportSession):
        return session
    if isinstance(session, dict):
        return ReportSession.model_validate(session)
    raise ValueError("report_session is required.")


def _intent_from_state(state: ReportState | dict[str, Any]) -> UserIntent:
    intent = state.get("user_intent")
    if isinstance(intent, UserIntent):
        return intent
    if isinstance(intent, dict):
        return UserIntent.model_validate(intent)
    raise ValueError("user_intent is required.")
