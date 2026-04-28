from __future__ import annotations

from typing import Annotated, Any, TypedDict

from langgraph.graph.message import add_messages


def replace(_old: Any, new: Any) -> Any:
    """LangGraph reducer：始终使用新值覆盖旧值，防止大字段跨 turn 累加。"""
    return new


class ReportState(TypedDict, total=False):
    """orchestrator 上下文工程状态。

    除 messages 外，跨 turn 大字段都使用 replace reducer，避免 LangGraph
    自动把快照、摘要和工具结果持续累加到状态里。
    """

    thread_id: str
    generated_data_path: str

    # 跨 turn 持久字段：每次返回新 dict，由 LangGraph 显式覆写。
    snapshot: Annotated[dict[str, Any], replace]
    summaries: Annotated[dict[str, str], replace]
    ctx_artifacts: Annotated[dict[str, dict[str, Any]], replace]

    # 每 turn 重建字段：只保留当前调用需要的紧凑上下文。
    ctx_buffer: Annotated[str, replace]
    current_turn: Annotated[int, replace]
    current_chapter_id: Annotated[str, replace]

    # 消息历史保留 LangGraph 原生追加行为，实际注入模型时由调用侧取窗口。
    messages: Annotated[list[Any], add_messages]
