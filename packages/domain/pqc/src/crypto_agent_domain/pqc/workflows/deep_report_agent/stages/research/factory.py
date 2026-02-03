from __future__ import annotations


from ...core.search import SearchClient
from ...core.states import ReportState
from .graph import run_research_subgraph

from langchain_core.messages import AIMessage
from ...utils.ui_events import emit_status


def make_research_node(search_client: SearchClient):
    """Create a research stage node bound to a specific SearchClient."""

    def research_node(state: ReportState) -> ReportState:
        start_msg = "🔎 [研究] 开始\n正在检索与筛选参考资料…"
        emit_status(start_msg)
        state.messages.append(AIMessage(content=start_msg))

        out = run_research_subgraph(state, search_client=search_client)

        end_msg = "✅ [研究] 完成\n参考资料检索完成，准备进入写作…"
        emit_status(end_msg)
        out.messages.append(AIMessage(content=end_msg))
        return out

    return research_node
