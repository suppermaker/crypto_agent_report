from __future__ import annotations

import logging
import os
import re
import time
from pathlib import Path
from types import SimpleNamespace
from typing import Any
from urllib.parse import quote

from langchain.agents import create_agent
from langchain_core.callbacks.manager import adispatch_custom_event
from langchain_core.messages import AIMessage, AnyMessage, HumanMessage, SystemMessage, ToolMessage
from langchain_core.runnables import RunnableConfig
from langchain_core.runnables.config import ensure_config, get_async_callback_manager_for_config
from langgraph.graph import END, START, StateGraph

from crypto_agent_infra.llm.completion.qwen import qwen3_max
from crypto_agent_domain.report.tools import build_default_report_client_provider
from crypto_agent_domain.report.tools.sessions import FileSessionStore
from crypto_agent_domain.report.tools.report_tools.report_preprocessor import schema as structured_info_schema
from crypto_agent_domain.report.tools.report_tools.report_preprocessor import generate_prompts, split_text_to_chunks
from crypto_agent_domain.report.tools.report_tools.report_prompt_loader import load_prompt

from .context import (
    DirWatchConfig,
    ReportState,
    build_ctx_buffer,
    build_snapshot,
    clamp_summaries,
    refresh_snapshot,
    store_tool_result,
)
from .lifecycle import (
    AuditResult,
    ErrorCode,
    FileReportLifecycleStore,
    IntentKind,
    QualityGateResult,
    ReportSession,
    ServiceResult,
    UserIntent,
)
from .prompts import build_system_prompt
from .services import (
    ChapterWritingInput,
    ChapterWritingService,
    DataCollectionInput,
    DataCollectionService,
    MaterialIngestionInput,
    MaterialIngestionService,
    ReportAuditingInput,
    ReportAuditingService,
    ReportPlanningInput,
    ReportPlanningService,
    ReportPublishingInput,
    ReportPublishingService,
    ReportRenderingInput,
    ReportRenderingService,
    UploadedFileResolutionInput,
    UploadedFileResolutionService,
    collect_report_material_sources,
    has_completed_material_snapshot,
    has_report_material_source,
    has_values,
    normalized_file_descriptors_from_sources,
    resolved_files_from_sources,
)
from .tools import read_local_file, run_image_agent_tool

WINDOW_SIZE = 6
DEFAULT_CHAPTER_ID = "orchestrator"
DEFAULT_RUNTIME_ROOT = Path(__file__).resolve().parent / "output"
DEFAULT_REPORT_DOWNLOAD_BASE_URL = "/v1/report/download"
REPORT_DOWNLOAD_BASE_URL_ENV = "REPORT_DOWNLOAD_BASE_URL"
REPORT_DOWNLOAD_URL_BASE_URL_ENV = "REPORT_DOWNLOAD_URL_BASE_URL"
REPORT_BACKEND_BASE_API_ENV = "REPORT_BACKEND_BASE_API"
REPORT_S3_DOWNLOAD_ENV = "REPORT_USE_S3_DOWNLOAD"
REPORT_S3_BUCKET_ENV = "REPORT_S3_BUCKET"
DEFAULT_REPORT_S3_BUCKET = "generated-files"
DEFAULT_TEMPLATE_ROOT = Path(__file__).resolve().parents[2] / "tools" / "report_tools" / "report_rendering" / "templates"
STRUCTURED_INFO_CHUNK_SIZE = 20_000
DOCX_PATH_PATTERN = re.compile(r"(?P<path>(?:[~./]|[A-Za-z0-9_\-\u4e00-\u9fff])[^\s，,；;。\n\r]*?\.docx)")
LOGGER = logging.getLogger("crypto_agent.report.orchestrator")
LOGGER.setLevel(logging.INFO)


_BASE_AGENT = create_agent(
    model=qwen3_max,
    tools=[read_local_file, run_image_agent_tool],
    system_prompt=build_system_prompt(phase="orchestrator"),
    state_schema=ReportState,
)


def _configurable(config: RunnableConfig | dict[str, Any] | None) -> dict[str, Any]:
    """统一读取 RunnableConfig.configurable，便于测试和运行时共用。"""
    if not isinstance(config, dict):
        return {}
    value = config.get("configurable", {})
    return value if isinstance(value, dict) else {}


def _lifecycle_runtime_config(
    state: ReportState | dict[str, Any],
    config: RunnableConfig | dict[str, Any] | None,
) -> dict[str, Any]:
    cfg = dict(_configurable(config))
    runtime_root = Path(
        cfg.get("report_runtime_root")
        or state.get("report_runtime_root")
        or DEFAULT_RUNTIME_ROOT
    ).expanduser().resolve()
    writer_output_dir = Path(cfg.get("writer_output_dir") or state.get("writer_output_dir") or runtime_root / "writer").expanduser().resolve()
    render_output_dir = Path(cfg.get("render_output_dir") or state.get("render_output_dir") or runtime_root / "render").expanduser().resolve()
    lifecycle_root = Path(cfg.get("lifecycle_root") or state.get("lifecycle_root") or runtime_root / "lifecycle").expanduser().resolve()

    cfg.setdefault("thread_id", state.get("thread_id"))
    cfg.setdefault("user_id", state.get("owner_user_id"))
    cfg.setdefault("lifecycle_root", str(lifecycle_root))
    cfg.setdefault("lifecycle_root_roots", [str(runtime_root)])
    cfg.setdefault("writer_output_dir", str(writer_output_dir))
    cfg.setdefault("generated_data_roots", [str(writer_output_dir)])
    cfg.setdefault("template_roots", [str(DEFAULT_TEMPLATE_ROOT)])
    cfg.setdefault("render_output_dir", str(render_output_dir))
    cfg.setdefault("render_output_root", str(runtime_root))
    cfg.setdefault("report_draft_roots", [str(render_output_dir)])
    cfg.setdefault("final_report_roots", [str(render_output_dir)])
    return {"configurable": cfg}


def _build_download_ref(final_report_path: str, cfg: dict[str, Any]) -> str:
    s3_download_ref = _build_s3_download_ref(final_report_path, cfg)
    if s3_download_ref:
        return s3_download_ref
    base_url = str(
        cfg.get("report_download_base_url")
        or os.environ.get(REPORT_DOWNLOAD_BASE_URL_ENV)
        or DEFAULT_REPORT_DOWNLOAD_BASE_URL
    ).strip()
    separator = "&" if "?" in base_url else "?"
    return f"{base_url}{separator}path={quote(final_report_path, safe='')}"


def _build_frontend_download_ref(download_ref: str, cfg: dict[str, Any]) -> str:
    if not str(download_ref).lower().startswith(("http://", "https://")):
        return download_ref
    base_url = _download_url_proxy_base(cfg)
    separator = "&" if "?" in base_url else "?"
    return f"{base_url}{separator}url={quote(download_ref, safe='')}"


def _download_url_proxy_base(cfg: dict[str, Any]) -> str:
    explicit = cfg.get("report_download_url_base_url") or os.environ.get(REPORT_DOWNLOAD_URL_BASE_URL_ENV)
    if explicit:
        return str(explicit).strip()
    backend_base = str(cfg.get("report_backend_base_api") or os.environ.get(REPORT_BACKEND_BASE_API_ENV) or "").strip()
    if backend_base:
        return f"{backend_base.rstrip('/')}/v1/report/download-url"
    return "/v1/report/download-url"


def _build_s3_download_ref(final_report_path: str, cfg: dict[str, Any]) -> str | None:
    if not _s3_download_enabled(cfg):
        return None
    try:
        from crypto_agent_infra.storage.oss.minio_store import MinioStore

        path = Path(final_report_path).expanduser().resolve()
        if not path.is_file():
            return None
        endpoint = cfg.get("s3_endpoint") or os.environ.get("S3_ENDPOINT")
        access_key = cfg.get("s3_access_key") or os.environ.get("S3_ACCESS_KEY")
        secret_key = cfg.get("s3_secret_key") or os.environ.get("S3_SECRET_KEY")
        if not endpoint or not access_key or not secret_key:
            LOGGER.warning("[report_orchestrator] S3 download requested but S3 env is incomplete.")
            return None
        bucket = str(cfg.get("s3_bucket") or os.environ.get(REPORT_S3_BUCKET_ENV) or DEFAULT_REPORT_S3_BUCKET)
        store = MinioStore(
            endpoint=str(endpoint),
            access_key=str(access_key),
            secret_key=str(secret_key),
            bucket_name=bucket,
            secure=_env_bool("S3_SECURE", True, cfg.get("s3_secure")),
        )
        object_name = _s3_report_object_name(path, cfg)
        store.put_file(object_name, str(path))
        return store.get_presigned_url(
            object_name,
            download_filename=path.name,
            expiry=int(cfg.get("s3_url_expiry_seconds") or os.environ.get("REPORT_S3_URL_EXPIRY_SECONDS") or 36000),
        )
    except Exception:
        LOGGER.exception("[report_orchestrator] failed to upload report to S3 for download link")
        return None


def _s3_download_enabled(cfg: dict[str, Any]) -> bool:
    if "use_s3_download" in cfg:
        return bool(cfg.get("use_s3_download"))
    raw = os.environ.get(REPORT_S3_DOWNLOAD_ENV)
    if raw is not None:
        return raw.strip().lower() in {"1", "true", "yes", "on"}
    return bool(os.environ.get("S3_ENDPOINT") and os.environ.get("S3_ACCESS_KEY") and os.environ.get("S3_SECRET_KEY"))


def _s3_report_object_name(final_report_path: Path, cfg: dict[str, Any]) -> str:
    thread_id = str(cfg.get("thread_id") or "unknown_thread").strip().strip("/")
    user_id = str(cfg.get("user_id") or "unknown_user").strip().strip("/")
    safe_name = final_report_path.name.replace("/", "_")
    return f"reports/{user_id}/{thread_id}/{int(time.time())}_{safe_name}"


def _env_bool(env_name: str, default: bool, explicit: Any = None) -> bool:
    raw = explicit if explicit is not None else os.environ.get(env_name)
    if raw is None:
        return default
    return str(raw).strip().lower() in {"1", "true", "yes", "on"}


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


async def _fail_lifecycle_stage(
    *,
    stage_label: str,
    result: ServiceResult,
    config: RunnableConfig | dict[str, Any] | None,
) -> dict[str, Any]:
    message = _format_lifecycle_failure_message(stage_label, result)
    LOGGER.error(
        "[report_orchestrator] %s failed error_code=%s details=%s",
        stage_label,
        result.error_code,
        result.error_details,
    )
    await _emit_content(f"{message}\n", config)
    return {"service_result": result, "lifecycle_status": "failed", "messages": [AIMessage(content=message)]}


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
    missing_variable = data.get("missing_variable")
    if missing_variable:
        message += f"。缺失模板变量：{missing_variable}"
    return message


def _require_config_value(config: RunnableConfig | dict[str, Any] | None, key: str) -> str:
    value = _configurable(config).get(key)
    if value is None or not str(value).strip():
        raise ValueError(f"configurable.{key} is required.")
    return str(value)


def _resolve_config_path_under_roots(
    config: RunnableConfig | dict[str, Any] | None,
    path_key: str,
    roots_key: str,
) -> Path:
    raw_target = Path(_require_config_value(config, path_key)).expanduser()
    if _has_symlink_component(raw_target):
        raise ValueError(f"configurable.{path_key} must not contain symlink components.")
    target = raw_target.resolve()
    roots = _configurable(config).get(roots_key)
    if not roots:
        raise ValueError(f"configurable.{roots_key} is required.")
    raw_roots = [Path(root).expanduser() for root in roots]
    if any(_has_symlink_component(root) for root in raw_roots):
        raise ValueError(f"configurable.{roots_key} must not contain symlink components.")
    resolved_roots = [root.resolve() for root in raw_roots]
    if not any(_is_relative_to(target, root) for root in resolved_roots):
        raise ValueError(f"configurable.{path_key} is outside allowed roots.")
    return target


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


def _extract_docx_path_from_text(text: str) -> str | None:
    """从用户消息中提取显式 docx 模板路径。"""
    for match in DOCX_PATH_PATTERN.finditer(str(text or "")):
        path = match.group("path").strip().strip("`'\"")
        marker_indexes = [
            index
            for marker in ("packages/", "/home/", "/tmp/", "./", "../", "~/")
            if (index := path.find(marker)) >= 0
        ]
        if marker_indexes:
            path = path[min(marker_indexes) :]
        if path:
            return path
    return None


def _template_path_from_state_or_config(state: ReportState | dict[str, Any], cfg: dict[str, Any]) -> str | None:
    explicit = cfg.get("template_path") or state.get("template_file")
    if explicit:
        return str(explicit)
    return _extract_docx_path_from_text(_last_user_text(state.get("messages")))


def _message_text_chunks(user_text: str, state: ReportState | dict[str, Any], cfg: dict[str, Any]) -> list[str]:
    explicit_chunks = state.get("text_chunks") or cfg.get("text_chunks")
    if explicit_chunks:
        return list(explicit_chunks)
    text_parts = [_extract_resolved_file_text(file_info) for file_info in state.get("resolved_files") or cfg.get("resolved_files") or []]
    if user_text.strip():
        text_parts.append(user_text)
    combined_text = "\n\n".join(part for part in text_parts if part.strip())
    if not combined_text.strip():
        return []
    return split_text_to_chunks(combined_text, STRUCTURED_INFO_CHUNK_SIZE)


def _extract_resolved_file_text(file_info: Any) -> str:
    if not isinstance(file_info, dict):
        return ""
    data = file_info.get("data")
    if isinstance(data, dict) and data.get("content") is not None:
        return str(data.get("content"))
    if file_info.get("content") is not None:
        return str(file_info.get("content"))
    return ""


def _structured_prompts(state: ReportState | dict[str, Any], cfg: dict[str, Any]) -> list[Any]:
    if cfg.get("structured_extract_enabled") is False:
        return []
    explicit_prompts = state.get("structured_prompts") or cfg.get("structured_prompts")
    if explicit_prompts:
        return [_normalize_structured_prompt(prompt, index) for index, prompt in enumerate(explicit_prompts)]
    target_depth = int(cfg.get("structured_prompt_depth") or state.get("structured_prompt_depth") or 3)
    prompts = generate_prompts(
        structured_info_schema,
        target_depth=target_depth,
        prompt_template=load_prompt("parse_user_info_prompt"),
    )
    return [_normalize_structured_prompt(prompt, index) for index, prompt in enumerate(prompts)]


def _normalize_structured_prompt(prompt: Any, index: int) -> dict[str, Any]:
    item = dict(prompt)
    if not str(item.get("path") or "").strip():
        item["path"] = f"root_{index}"
    return item


def _chapter_generation_mode(state: ReportState | dict[str, Any], cfg: dict[str, Any]) -> str:
    explicit_mode = cfg.get("generation_mode") or state.get("generation_mode")
    if explicit_mode:
        return str(explicit_mode)
    if cfg.get("chapter_ids") or state.get("chapter_ids"):
        return "deterministic_only"
    return "with_llm"


def _writer_max_concurrency(state: ReportState | dict[str, Any], cfg: dict[str, Any]) -> int:
    raw_value = cfg.get("writer_max_concurrency") or state.get("writer_max_concurrency")
    if raw_value is None:
        raw_value = os.environ.get("REPORT_WRITER_MAX_CONCURRENCY", "2")
    try:
        value = int(raw_value)
    except (TypeError, ValueError) as exc:
        raise ValueError("writer_max_concurrency must be an integer.") from exc
    if value < 1:
        raise ValueError("writer_max_concurrency must be greater than or equal to 1.")
    return value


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


async def _sanitize_tool_messages(
    messages: list[AnyMessage],
    state: ReportState | dict[str, Any],
    config: RunnableConfig | dict[str, Any] | None,
) -> tuple[list[AnyMessage], dict[str, dict[str, Any]]]:
    """将返回状态中的大 ToolMessage 落盘并替换为摘要，避免后续 turn 堆积原文。"""
    ctx_artifacts: dict[str, dict[str, Any]] = dict(state.get("ctx_artifacts") or {})
    if not messages:
        return messages, ctx_artifacts

    store = _ctx_artifact_store(state, config)
    thread_id = str(state.get("thread_id") or _configurable(config).get("thread_id") or "unknown_thread")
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
            thread_id=thread_id,
            session_store=store,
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


async def run_context_aware_agent(
    state: ReportState | dict[str, Any],
    config: RunnableConfig | dict[str, Any] | None = None,
    runtime_agent: Any = _BASE_AGENT,
) -> dict[str, Any]:
    """执行上下文感知 orchestrator，并只把新消息和 replace 字段写回父图。"""
    prepared = prepare_context_state(state, config)
    runtime_state = {**state, **prepared}
    runtime_messages = _runtime_messages(runtime_state, prepared["ctx_buffer"])
    agent_input = {**runtime_state, "messages": runtime_messages}

    if hasattr(runtime_agent, "ainvoke"):
        result = await runtime_agent.ainvoke(agent_input, config=config)
    else:
        result = runtime_agent.invoke(agent_input, config=config)

    result_messages = list((result or {}).get("messages") or [])
    new_messages = result_messages[len(runtime_messages) :]
    sanitized_messages, ctx_artifacts = await _sanitize_tool_messages(new_messages, runtime_state, config)

    return {
        **prepared,
        "ctx_artifacts": ctx_artifacts,
        "messages": sanitized_messages,
    }


async def orchestrator_node(state: ReportState, config: RunnableConfig) -> dict[str, Any]:
    """LangGraph 节点入口：负责上下文准备、模型调用和工具结果瘦身。"""
    return await run_context_aware_agent(state, config)


def _normalize_route_command(text: str) -> str:
    return "".join(str(text or "").split()).lower()


def _is_generation_protocol_command(normalized: str) -> bool:
    return normalized in {"生成报告", "确认生成报告", "确认生成密测报告正文", "确认生成密评报告正文"}


def _plain_orchestrator_lifecycle_intent(state: ReportState | dict[str, Any]) -> str | None:
    """普通编排入口的协议级防线：只接受明确协议命令，不做宽泛关键词猜测。"""
    normalized = _normalize_route_command(_last_user_text(state.get("messages")))
    if has_report_material_source(dict(state)) and not has_completed_material_snapshot(dict(state)):
        return "manage_materials"
    if _is_generation_protocol_command(normalized):
        return "generate_report"
    return None


def _route_start(state: ReportState | dict[str, Any]) -> str:
    if bool(state.get("orchestrator_lifecycle")):
        return "load_session"
    if _plain_orchestrator_lifecycle_intent(state) is not None:
        return "load_session"
    return "orchestrator"


def _build_lifecycle_store(config: RunnableConfig | dict[str, Any] | None) -> FileReportLifecycleStore:
    return FileReportLifecycleStore.from_root(
        _resolve_config_path_under_roots(config, "lifecycle_root", "lifecycle_root_roots")
    )


def _is_relative_to(path: Path, root: Path) -> bool:
    try:
        path.relative_to(root)
        return True
    except ValueError:
        return False


def _has_symlink_component(path: Path) -> bool:
    current = path
    candidates = [current, *current.parents]
    for candidate in candidates:
        if candidate.exists() and candidate.is_symlink():
            return True
    return False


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


async def load_session_node(state: ReportState, config: RunnableConfig) -> dict[str, Any]:
    runtime_config = _lifecycle_runtime_config(state, config)
    try:
        store = _build_lifecycle_store(runtime_config)
        thread_id = _require_config_value(runtime_config, "thread_id")
        user_id = _require_config_value(runtime_config, "user_id")
        session = await store.load_session(thread_id, user_id)
        return {
            "thread_id": thread_id,
            "owner_user_id": user_id,
            "report_session": session,
            "active_report_id": session.active_report_id or "",
            "active_version_id": session.active_version_id or "",
            "report_generated": bool(session.active_report_id and session.active_version_id),
        }
    except Exception as exc:
        message = "报告生成未完成：会话初始化失败，请确认请求 metadata 中包含有效的 chat_id 和 user_id。"
        await _emit_content(message, config)
        return {
            "lifecycle_status": "failed",
            "lifecycle_error": {"error_class": type(exc).__name__, "gate": "load_session"},
            "messages": [AIMessage(content=message)],
        }


async def parse_intent_node(state: ReportState, config: RunnableConfig) -> dict[str, Any]:
    runtime_config = _lifecycle_runtime_config(state, config)
    try:
        raw_intent = (
            _configurable(runtime_config).get("intent_kind")
            or state.get("intent_kind")
            or _plain_orchestrator_lifecycle_intent(state)
        )
        if raw_intent is None:
            raise ValueError("intent_kind is required for lifecycle orchestrator.")
        intent = UserIntent(
            intent=IntentKind(str(raw_intent)),
            confidence_score=1.0,
            confidence_reason="explicit lifecycle intent",
            question=state.get("question"),
            target_sections=list(state.get("target_sections") or []),
        )
        return {"user_intent": intent}
    except Exception as exc:
        message = "报告生成未完成：没有获得明确的报告生命周期意图。"
        await _emit_content(message, config)
        return {
            "lifecycle_status": "failed",
            "lifecycle_error": {"error_class": type(exc).__name__, "gate": "intent"},
            "messages": [AIMessage(content=message)],
        }


def _has_generation_ready_context(state: ReportState | dict[str, Any]) -> bool:
    if has_completed_material_snapshot(dict(state)):
        return True
    if has_values(state.get("initial_generated_data")):
        return True
    return False


def _route_intent(state: ReportState | dict[str, Any]) -> str:
    if state.get("lifecycle_status") == "failed":
        return "end"
    intent = _intent_from_state(state)
    if intent.intent == IntentKind.MANAGE_MATERIALS:
        return "ingest_materials"
    if intent.intent == IntentKind.GENERATE_REPORT:
        if _has_generation_ready_context(state):
            return "prepare_generation_context"
        if has_report_material_source(dict(state)):
            return "ingest_materials"
        return "missing_generation_context"
    if intent.intent == IntentKind.ASK_REPORT:
        return "retrieve_report_context"
    if intent.intent == IntentKind.EDIT_REPORT:
        return "build_edit_plan"
    return "orchestrator"


def _route_lifecycle_gate(state: ReportState | dict[str, Any]) -> str:
    if state.get("lifecycle_status") == "failed":
        return "end"
    return "continue"


def _route_after_ingest(state: ReportState | dict[str, Any]) -> str:
    if state.get("lifecycle_status") == "failed":
        return "end"
    intent = _intent_from_state(state)
    if intent.intent == IntentKind.MANAGE_MATERIALS:
        return "sync_collected_info"
    return "continue"


def _data_collection_input(state: ReportState | dict[str, Any], cfg: dict[str, Any]) -> DataCollectionInput:
    online_edit_base_api = (
        cfg["online_edit_base_api"] if "online_edit_base_api" in cfg else os.environ.get("ONLINE_EDIT_BASE_API")
    )
    user_jump_url = cfg["user_jump_url"] if "user_jump_url" in cfg else os.environ.get("USER_JUMP_URL")
    return DataCollectionInput(
        key_info=dict(state.get("key_info") or cfg.get("key_info") or {}),
        core_info=dict(state.get("core_info") or cfg.get("core_info") or {}),
        system_key_info_chapter2=dict(
            state.get("system_key_info_chapter2") or cfg.get("system_key_info_chapter2") or {}
        ),
        key_info_chapter=dict(state.get("key_info_chapter") or cfg.get("key_info_chapter") or {}),
        online_edit_base_api=online_edit_base_api,
        user_jump_url=user_jump_url,
        project_id=str(cfg.get("project_id") or "3"),
        file_id=str(cfg.get("file_id") or "1"),
        version_id=str(cfg.get("version_id") or "1"),
    )


def _collection_snapshot_from_data(data: dict[str, Any]) -> dict[str, Any]:
    return {
        "collection_source": data.get("collection_source") or "session_snapshot",
        "key_info_chapter": dict(data.get("key_info_chapter") or {}),
        "key_info": dict(data.get("key_info") or {}),
        "core_info": dict(data.get("core_info") or {}),
        "system_key_info_chapter2": dict(data.get("system_key_info_chapter2") or {}),
        "collection_url": data.get("collection_url"),
    }


async def _persist_collection_snapshot(
    store: FileReportLifecycleStore,
    session: ReportSession,
    data: dict[str, Any],
) -> ReportSession:
    current_session = await store.load_session(session.thread_id, session.owner_user_id)
    current_session.collection_snapshot = _collection_snapshot_from_data(data)
    await store.save_session(current_session, expected_sequence=current_session.sequence_number)
    return current_session


async def ingest_materials_node(state: ReportState, config: RunnableConfig) -> dict[str, Any]:
    runtime_config = _lifecycle_runtime_config(state, config)
    session = _session_from_state(state)
    store = _build_lifecycle_store(runtime_config)
    cfg = _configurable(runtime_config)
    user_text = str(state.get("user_text") or cfg.get("user_text") or _last_user_text(state.get("messages")) or "")
    material_sources = collect_report_material_sources(dict(state))
    source_file_descriptors = normalized_file_descriptors_from_sources(material_sources)
    source_resolved_files = resolved_files_from_sources(material_sources)
    explicit_file_list = source_file_descriptors or list(state.get("file_list") or cfg.get("file_list") or [])
    explicit_current_files = source_file_descriptors or list(state.get("current_files") or cfg.get("current_files") or [])
    explicit_resolved_files = source_resolved_files or list(state.get("resolved_files") or cfg.get("resolved_files") or [])
    file_resolution = await UploadedFileResolutionService().resolve(
        UploadedFileResolutionInput(
            messages=list(state.get("messages") or []),
            file_list=explicit_file_list,
            current_files=explicit_current_files,
            existing_files=explicit_file_list or list(state.get("file_list") or cfg.get("existing_files") or cfg.get("file_list") or []),
            existing_resolved_files=explicit_resolved_files,
            openwebui_base_api=cfg.get("openwebui_base_api") or os.environ.get("OPENWEBUI_BASE_API"),
            agent_secret=cfg.get("crypto_agent_secret") or os.environ.get("CRYPTO_AGENT_SECRET"),
            http_client=cfg.get("report_http_client"),
        )
    )
    runtime_state = {
        **state,
        "file_list": file_resolution.file_list,
        "current_files": file_resolution.current_files,
        "resolved_files": file_resolution.resolved_files,
    }
    text_chunks = _message_text_chunks(user_text, runtime_state, cfg)
    prompts = _structured_prompts(state, cfg) if text_chunks else []
    require_structured_extraction = _intent_from_state(state).intent == IntentKind.MANAGE_MATERIALS
    if require_structured_extraction and file_resolution.current_files and not any(
        _extract_resolved_file_text(file_info).strip() for file_info in file_resolution.resolved_files
    ):
        message = "附件正文读取失败，无法进行结构化信息提取。请确认上传文件已完成文本解析，且文件接口返回 data.content。"
        await _emit_content(message, config)
        return {
            "service_result": ServiceResult(
                status="failed",
                gate_results=[
                    QualityGateResult(
                        gate="evidence",
                        passed=False,
                        message="uploaded file content is empty",
                        error_code=ErrorCode.TOOL_EXECUTION_FAILED,
                        error_details={"stage": "file_resolution"},
                    )
                ],
                error_code=ErrorCode.TOOL_EXECUTION_FAILED,
                message="uploaded file content is empty",
                data={"tool_issues": file_resolution.issues},
            ),
            "lifecycle_status": "failed",
            "messages": [AIMessage(content=message)],
        }
    if require_structured_extraction and not text_chunks:
        message = "结构化信息提取未启动，未进入数据收集系统：没有收到可用于提取的材料正文。"
        await _emit_content(message, config)
        return {
            "service_result": ServiceResult(
                status="failed",
                gate_results=[
                    QualityGateResult(
                        gate="evidence",
                        passed=False,
                        message="structured extraction input is empty",
                        error_code=ErrorCode.TOOL_EXECUTION_FAILED,
                        error_details={"stage": "structured_extract"},
                    )
                ],
                error_code=ErrorCode.TOOL_EXECUTION_FAILED,
                message="structured extraction input is empty",
            ),
            "lifecycle_status": "failed",
            "messages": [AIMessage(content=message)],
        }
    if require_structured_extraction and not prompts:
        message = "结构化信息提取未启动，未进入数据收集系统：结构化抽取提示未启用。"
        await _emit_content(message, config)
        return {
            "service_result": ServiceResult(
                status="failed",
                gate_results=[
                    QualityGateResult(
                        gate="evidence",
                        passed=False,
                        message="structured extraction prompts are disabled",
                        error_code=ErrorCode.TOOL_EXECUTION_FAILED,
                        error_details={"stage": "structured_extract"},
                    )
                ],
                error_code=ErrorCode.TOOL_EXECUTION_FAILED,
                message="structured extraction prompts are disabled",
            ),
            "lifecycle_status": "failed",
            "messages": [AIMessage(content=message)],
        }
    if text_chunks and prompts:
        await _emit_content("正在提取并合并结构化信息...\n", config)

    async def progress(message: str) -> None:
        await _emit_content(f"{message}\n", config)

    payload = MaterialIngestionInput(
        messages=list(state.get("messages") or []),
        existing_files=file_resolution.file_list,
        current_files=file_resolution.current_files,
        attachment_parse_errors=[str(issue.get("message") or issue) for issue in file_resolution.issues],
        resolved_files=file_resolution.resolved_files,
        existing_vector_uris=list(state.get("file_vector_uri") or cfg.get("existing_vector_uris") or []),
        data_dir=cfg.get("data_dir") or state.get("data_dir"),
        user_text=user_text,
        text_chunks=text_chunks,
        prompts=prompts,
        conflict_resolution=bool(cfg.get("conflict_resolution", state.get("conflict_resolution", True))),
        structured_max_prompts_per_call=int(cfg.get("structured_max_prompts_per_call") or 1),
        require_structured_extraction=require_structured_extraction,
        context_state=dict(runtime_state),
        progress_callback=progress,
    )
    result = await MaterialIngestionService(lifecycle_store=store).ingest(session, payload)
    if result.status != "succeeded":
        reason = str(result.message or "").strip()
        if reason:
            if "结构化信息提取失败" in reason:
                message = reason
            else:
                message = f"结构化信息提取失败，未进入数据收集系统：{reason}"
        else:
            message = "结构化信息提取失败，未进入数据收集系统。请检查输入材料或抽取模型输出。"
        await _emit_content(message, config)
        return {
            "service_result": result,
            "lifecycle_status": "failed",
            "messages": [AIMessage(content=message)],
        }
    data = dict(result.data)
    updates = {
        "service_result": result,
        "material_ingestion_result": data,
        "file_list": data.get("file_list", []),
        "current_files": data.get("current_files", []),
        "file_vector_uri": data.get("file_vector_uri", []),
        "key_info": data.get("key_info", {}),
        "core_info": data.get("core_info", {}),
        "system_key_info_chapter2": data.get("system_key_info_chapter2", {}),
    }
    return updates


async def sync_collected_info_node(state: ReportState, config: RunnableConfig) -> dict[str, Any]:
    session = _session_from_state(state)
    runtime_config = _lifecycle_runtime_config(state, config)
    cfg = _configurable(runtime_config)
    store = _build_lifecycle_store(runtime_config)
    result = await DataCollectionService().save_extracted(session, _data_collection_input(state, cfg))
    if result.status != "succeeded":
        message = "报告材料已提取，但同步数据收集系统失败，请检查在线数据收集系统配置。"
        await _emit_content(message, config)
        return {"service_result": result, "lifecycle_status": "failed", "messages": [AIMessage(content=message)]}
    data = dict(result.data)
    persisted_session = await _persist_collection_snapshot(store, session, data)
    collection_url = data.get("collection_url")
    if collection_url:
        extraction_count = int((state.get("material_ingestion_result") or {}).get("extracted_field_count") or 0)
        message = (
            f"已完成结构化信息提取，共提取 {extraction_count} 个字段，并已写入数据收集系统。\n"
            f"🔗 请[点击此处]({collection_url})查看和补充系统信息。\n"
            "✅ 信息确认无误后，回复“确认生成密测报告正文”。"
        )
    else:
        extraction_count = int((state.get("material_ingestion_result") or {}).get("extracted_field_count") or 0)
        message = (
            f"已完成结构化信息提取，共提取 {extraction_count} 个字段。"
            "被测系统信息已经准备好为您生成报告。信息确认无误后，回复“确认生成密测报告正文”。"
        )
    await _emit_content(message, config)
    return {
        "service_result": result,
        "report_session": persisted_session,
        "key_info_chapter": data.get("key_info_chapter", {}),
        "key_info": data.get("key_info", {}),
        "core_info": data.get("core_info", {}),
        "system_key_info_chapter2": data.get("system_key_info_chapter2", {}),
        "collection_url": collection_url,
        "final_message": message,
        "messages": [AIMessage(content=message)],
        "lifecycle_status": "passed",
        "report_generated": False,
    }


async def missing_generation_context_node(state: ReportState, config: RunnableConfig) -> dict[str, Any]:
    _ = state
    message = "报告生成未开始：尚未找到已提取或已确认的报告数据。请先上传材料并完成信息提取。"
    await _emit_content(message, config)
    return {"lifecycle_status": "failed", "messages": [AIMessage(content=message)]}


async def prepare_generation_context_node(state: ReportState, config: RunnableConfig) -> dict[str, Any]:
    session = _session_from_state(state)
    cfg = _configurable(_lifecycle_runtime_config(state, config))
    await _emit_content("正在读取已确认的报告数据...\n", config)
    result = await DataCollectionService().load_for_generation(session, _data_collection_input(state, cfg))
    if result.status != "succeeded":
        initial_generated_data = dict(state.get("initial_generated_data") or cfg.get("initial_generated_data") or {})
        if initial_generated_data:
            return {
                "service_result": result,
                "key_info_chapter": dict(state.get("key_info_chapter") or cfg.get("key_info_chapter") or {}),
                "key_info": dict(state.get("key_info") or cfg.get("key_info") or {}),
                "core_info": dict(state.get("core_info") or cfg.get("core_info") or {}),
                "system_key_info_chapter2": dict(
                    state.get("system_key_info_chapter2") or cfg.get("system_key_info_chapter2") or {}
                ),
                "collection_source": "initial_generated_data",
            }
        message = "报告生成未开始：尚未找到已提取或已确认的报告数据。请先提供材料完成信息提取。"
        await _emit_content(message, config)
        return {"service_result": result, "lifecycle_status": "failed", "messages": [AIMessage(content=message)]}
    data = dict(result.data)
    source = data.get("collection_source") or "unknown"
    await _emit_content(f"已读取报告数据，来源：{source}。\n", config)
    return {
        "service_result": result,
        "key_info_chapter": data.get("key_info_chapter", {}),
        "key_info": data.get("key_info", {}),
        "core_info": data.get("core_info", {}),
        "system_key_info_chapter2": data.get("system_key_info_chapter2", {}),
        "collection_source": data.get("collection_source"),
        "collection_url": data.get("collection_url"),
    }


async def plan_report_node(state: ReportState, config: RunnableConfig) -> dict[str, Any]:
    cfg = _configurable(_lifecycle_runtime_config(state, config))
    chapter_ids = cfg.get("chapter_ids") or state.get("chapter_ids")
    await _emit_content("正在生成报告章节计划...\n", config)
    result = ReportPlanningService().load_plan(
        ReportPlanningInput(chapter_ids=list(chapter_ids) if chapter_ids else None)
    )
    if result.status != "succeeded":
        return await _fail_lifecycle_stage(stage_label="报告章节计划生成", result=result, config=config)
    await _emit_content(f"已生成报告章节计划，共 {len(result.data['report_plan'])} 个章节。\n", config)
    return {
        "service_result": result,
        "report_plan": result.data["report_plan"],
        "chapter_specs": result.data["chapter_specs"],
        "dependency_map": result.data["dependency_map"],
    }


async def write_chapters_node(state: ReportState, config: RunnableConfig) -> dict[str, Any]:
    session = _session_from_state(state)
    cfg = _configurable(_lifecycle_runtime_config(state, config))
    generation_mode = _chapter_generation_mode(state, cfg)
    await _emit_content("开始生成报告正文...\n", config)

    async def progress(message: str) -> None:
        await _emit_content(f"{message}\n", config)

    writer_llm = cfg.get("writer_llm")
    if generation_mode == "with_llm" and writer_llm is None:
        writer_llm = build_default_report_client_provider().build_writer_llm()
    result = await ChapterWritingService().write(
        session,
        ChapterWritingInput(
            report_plan=list(state.get("report_plan") or []),
            dependency_map=dict(state.get("dependency_map") or {}),
            context_state=dict(state),
            initial_generated_data=dict(state.get("initial_generated_data") or cfg.get("initial_generated_data") or {}),
            writer_output_dir=cfg.get("writer_output_dir") or state.get("writer_output_dir"),
            generation_mode=generation_mode,
            max_concurrency=_writer_max_concurrency(state, cfg),
            writer_llm=writer_llm,
            session_store=cfg.get("image_session_store"),
            progress_callback=progress,
        ),
    )
    if result.status != "succeeded":
        return await _fail_lifecycle_stage(stage_label="报告正文生成", result=result, config=config)
    await _emit_content(
        f"报告正文生成完成，已写入 {len(result.data['written_chapter_ids'])} 个章节。\n",
        config,
    )
    return {
        "service_result": result,
        "generated_data_path": result.data["generated_data_path"],
        "generated_content": result.data["generated_data"],
        "writer_batches": result.data["writer_batches"],
    }


async def render_report_node(state: ReportState, config: RunnableConfig) -> dict[str, Any]:
    cfg = _configurable(_lifecycle_runtime_config(state, config))
    await _emit_content("\n内部处理逻辑已完成，准备渲染报告...\n", config)
    result = ReportRenderingService().render(
        ReportRenderingInput(
            generated_data_path=str(state.get("generated_data_path")),
            generated_data_roots=list(cfg.get("generated_data_roots") or []),
            template_path=_template_path_from_state_or_config(state, cfg),
            template_roots=list(cfg.get("template_roots") or []),
            output_dir=cfg.get("render_output_dir") or state.get("render_output_dir"),
            output_root=cfg.get("render_output_root") or state.get("render_output_root"),
            render_context=dict(cfg.get("render_context") or state.get("render_context") or {}),
        )
    )
    if result.status != "succeeded":
        return await _fail_lifecycle_stage(stage_label="报告模板渲染", result=result, config=config)
    await _emit_content("报告模板渲染完成。\n", config)
    return {
        "service_result": result,
        "report_draft_path": result.data["report_draft_path"],
    }


async def audit_report_node(state: ReportState, config: RunnableConfig) -> dict[str, Any]:
    cfg = _configurable(_lifecycle_runtime_config(state, config))
    await _emit_content("正在审核报告完整性与一致性...\n", config)
    result = ReportAuditingService().audit(
        ReportAuditingInput(
            report_draft_path=str(state.get("report_draft_path")),
            report_draft_roots=list(cfg.get("report_draft_roots") or cfg.get("render_output_roots") or []),
            key_info=dict(state.get("key_info") or cfg.get("key_info") or {}),
        )
    )
    if result.status != "succeeded":
        return await _fail_lifecycle_stage(stage_label="报告审核", result=result, config=config)
    await _emit_content("报告审核完成。\n", config)
    return {
        "service_result": result,
        "audit_result": result.data["audit_result"],
        "final_report_path": state.get("report_draft_path"),
    }


async def publish_report_node(state: ReportState, config: RunnableConfig) -> dict[str, Any]:
    session = _session_from_state(state)
    runtime_config = _lifecycle_runtime_config(state, config)
    store = _build_lifecycle_store(runtime_config)
    cfg = _configurable(runtime_config)
    await _emit_content("正在发布报告版本...\n", config)
    final_report_path = str(state.get("final_report_path") or state.get("report_draft_path"))
    download_ref = str(cfg.get("download_ref") or state.get("download_ref") or _build_download_ref(final_report_path, cfg))
    result = await ReportPublishingService(lifecycle_store=store).publish(
        session,
        ReportPublishingInput(
            report_id=cfg.get("report_id") or state.get("report_id"),
            parent_version_id=cfg.get("parent_version_id") or state.get("parent_version_id"),
            writer_artifact_ref=state.get("generated_data_path"),
            generated_data_path=state.get("generated_data_path"),
            generated_data_roots=list(cfg.get("generated_data_roots") or []),
            report_draft_path=state.get("report_draft_path"),
            report_draft_roots=list(cfg.get("report_draft_roots") or cfg.get("render_output_roots") or []),
            final_report_path=final_report_path,
            final_report_roots=list(cfg.get("final_report_roots") or cfg.get("report_draft_roots") or []),
            download_ref=download_ref,
            audit_result=state.get("audit_result"),
            user_intent=_intent_from_state(state),
            section_titles=dict(cfg.get("section_titles") or {}),
        ),
    )
    if result.status != "succeeded":
        return await _fail_lifecycle_stage(stage_label="报告发布", result=result, config=config)

    loaded = await store.load_session(session.thread_id, session.owner_user_id)
    artifact = await store.load_artifact_index(
        loaded.thread_id,
        loaded.active_report_id or "",
        loaded.active_version_id or "",
    )
    final_download_ref = artifact.download_ref or download_ref
    final_message = (
        "🎉 **报告生成与审核通过**\n"
        f"✅ **报告版本**: {loaded.active_version_id}\n"
        f"📄 **报告文件路径**: {final_report_path}\n"
        f"📥 **下载链接**: {final_download_ref}"
    )
    await _emit_content(final_message, config)
    return {
        "service_result": result,
        "report_session": loaded,
        "active_report_id": loaded.active_report_id,
        "active_version_id": loaded.active_version_id,
        "artifact_status": artifact.status.value,
        "section_count": len(artifact.section_index),
        "evidence_count": len(loaded.evidence_index),
        "final_report_path": artifact.final_report_path,
        "download_ref": artifact.download_ref or download_ref,
        "final_message": final_message,
        "messages": [AIMessage(content=final_message)],
        "lifecycle_status": "passed",
        "report_generated": True,
    }


async def retrieve_report_context_node(state: ReportState, config: RunnableConfig) -> dict[str, Any]:
    session = _session_from_state(state)
    if not session.active_report_id or not session.active_version_id:
        return {"report_context": {}, "final_message": "missing active report"}
    artifact = await _build_lifecycle_store(config).load_artifact_index(
        session.thread_id,
        session.active_report_id,
        session.active_version_id,
    )
    return {"report_context": artifact.model_dump(mode="json")}


async def build_edit_plan_node(state: ReportState, config: RunnableConfig) -> dict[str, Any]:
    _ = config
    intent = _intent_from_state(state)
    return {"edit_plan": {"target_sections": list(intent.target_sections), "edit_action": intent.edit_action.value}}


async def apply_section_patch_node(state: ReportState, config: RunnableConfig) -> dict[str, Any]:
    _ = config
    return {"section_patch_result": {"status": "planned", "edit_plan": state.get("edit_plan", {})}}


builder = StateGraph(ReportState)
builder.add_node("orchestrator", orchestrator_node)
builder.add_node("load_session", load_session_node)
builder.add_node("parse_intent", parse_intent_node)
builder.add_node("ingest_materials", ingest_materials_node)
builder.add_node("sync_collected_info", sync_collected_info_node)
builder.add_node("prepare_generation_context", prepare_generation_context_node)
builder.add_node("missing_generation_context", missing_generation_context_node)
builder.add_node("plan_report", plan_report_node)
builder.add_node("write_chapters", write_chapters_node)
builder.add_node("render_report", render_report_node)
builder.add_node("audit_report", audit_report_node)
builder.add_node("publish_report", publish_report_node)
builder.add_node("retrieve_report_context", retrieve_report_context_node)
builder.add_node("build_edit_plan", build_edit_plan_node)
builder.add_node("apply_section_patch", apply_section_patch_node)
builder.add_conditional_edges(START, _route_start, {"load_session": "load_session", "orchestrator": "orchestrator"})
builder.add_edge("orchestrator", END)
builder.add_conditional_edges("load_session", _route_lifecycle_gate, {"continue": "parse_intent", "end": END})
builder.add_conditional_edges(
    "parse_intent",
    _route_intent,
    {
        "ingest_materials": "ingest_materials",
        "prepare_generation_context": "prepare_generation_context",
        "missing_generation_context": "missing_generation_context",
        "retrieve_report_context": "retrieve_report_context",
        "build_edit_plan": "build_edit_plan",
        "orchestrator": "orchestrator",
        "end": END,
    },
)
builder.add_conditional_edges(
    "ingest_materials",
    _route_after_ingest,
    {"continue": "plan_report", "sync_collected_info": "sync_collected_info", "end": END},
)
builder.add_edge("sync_collected_info", END)
builder.add_conditional_edges("prepare_generation_context", _route_lifecycle_gate, {"continue": "plan_report", "end": END})
builder.add_conditional_edges("plan_report", _route_lifecycle_gate, {"continue": "write_chapters", "end": END})
builder.add_conditional_edges("write_chapters", _route_lifecycle_gate, {"continue": "render_report", "end": END})
builder.add_conditional_edges("render_report", _route_lifecycle_gate, {"continue": "audit_report", "end": END})
builder.add_conditional_edges("audit_report", _route_lifecycle_gate, {"continue": "publish_report", "end": END})
builder.add_edge("publish_report", END)
builder.add_edge("retrieve_report_context", END)
builder.add_edge("build_edit_plan", "apply_section_patch")
builder.add_edge("apply_section_patch", END)

orchestrator = builder.compile(name="report_orchestrator")
agent = orchestrator
