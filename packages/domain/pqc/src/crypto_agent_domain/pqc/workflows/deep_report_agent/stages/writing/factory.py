from __future__ import annotations

from langchain_core.messages import AIMessage

from ...core.search import SearchClient
from ...core.states import ReportState
from ...utils.ui_events import emit_status
from .graph import run_writing_subgraph


def make_write_sections_node(search_client: SearchClient):
    """Create a writing stage node bound to a specific SearchClient."""

    def write_sections_node(state: ReportState) -> ReportState:
        start_msg = "✍️ [写作] 开始\n正在生成报告正文（可能需要数十分钟，请耐心等待）…"
        emit_status(start_msg)
        state.messages.append(AIMessage(content=start_msg))

        out = run_writing_subgraph(state, search_client=search_client)

        end_msg = "✅ [写作] 完成\n正文生成完成，准备进入全文审校…"
        emit_status(end_msg)
        out.messages.append(AIMessage(content=end_msg))
        return out

    return write_sections_node
