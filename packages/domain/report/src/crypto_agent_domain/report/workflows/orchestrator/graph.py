from __future__ import annotations

from pathlib import Path
from typing import Any

from langchain.agents import create_agent
from langchain_core.messages import AnyMessage, HumanMessage, SystemMessage, ToolMessage
from langchain_core.runnables import RunnableConfig
from langgraph.graph import END, START, StateGraph

from crypto_agent_infra.llm.completion.qwen import qwen3_max
from crypto_agent_domain.report.tools.sessions import FileSessionStore

from .context import (
    DirWatchConfig,
    ReportState,
    build_ctx_buffer,
    build_snapshot,
    clamp_summaries,
    refresh_snapshot,
    store_tool_result,
)
from .prompts import build_system_prompt
from .tools import finish, read_local_file, run_image_agent_tool

WINDOW_SIZE = 6
DEFAULT_CHAPTER_ID = "orchestrator"


_BASE_AGENT = create_agent(
    model=qwen3_max,
    tools=[read_local_file, run_image_agent_tool, finish],
    system_prompt=build_system_prompt(phase="orchestrator"),
    state_schema=ReportState,
)


def _configurable(config: RunnableConfig | dict[str, Any] | None) -> dict[str, Any]:
    """统一读取 RunnableConfig.configurable，便于测试和运行时共用。"""
    if not isinstance(config, dict):
        return {}
    value = config.get("configurable", {})
    return value if isinstance(value, dict) else {}


def _last_user_text(messages: list[AnyMessage] | None) -> str:
    """提取最近一条用户文本，作为缺省当前任务描述。"""
    for message in reversed(messages or []):
        role = getattr(message, "type", None) or getattr(message, "role", None)
        if role not in {"human", "user"}:
            continue
        content = getattr(message, "content", "")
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


builder = StateGraph(ReportState)
builder.add_node("orchestrator", orchestrator_node)
builder.add_edge(START, "orchestrator")
builder.add_edge("orchestrator", END)

orchestrator = builder.compile(name="report_orchestrator")
agent = orchestrator
