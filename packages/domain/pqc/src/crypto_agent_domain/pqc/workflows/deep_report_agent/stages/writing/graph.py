from __future__ import annotations

from langgraph.graph import END, StateGraph

from ...core.search import SearchClient
from ...core.states import ReportState
from .nodes import (
    build_global_summary_node,
    merge_review,
    plan_sections,
    review_consistency_node,
    review_math_node,
    review_prepare,
    review_search_verification_node,
    review_source_alignment_node,
    revise_section_node,
    route_after_review,
    route_after_revise,
    route_next_section,
    select_next_section,
    summarize_section_node,
    write_single_section,
)
from .states import WritingSectionState


_writing_builder = StateGraph(WritingSectionState)

_writing_builder.add_node("plan", plan_sections)
_writing_builder.add_node("select", select_next_section)
_writing_builder.add_node("write", write_single_section)
_writing_builder.add_node("review_prepare", review_prepare)
_writing_builder.add_node("review_math", review_math_node)
_writing_builder.add_node("review_consistency", review_consistency_node)
_writing_builder.add_node("review_search_verification", review_search_verification_node)
_writing_builder.add_node("review_source_alignment", review_source_alignment_node)
_writing_builder.add_node("review_merge", merge_review)
_writing_builder.add_node("revise", revise_section_node)
_writing_builder.add_node("summarize", summarize_section_node)
_writing_builder.add_node("finalize", build_global_summary_node)

_writing_builder.set_entry_point("plan")

_writing_builder.add_edge("plan", "select")
_writing_builder.add_edge("select", "write")
_writing_builder.add_edge("write", "review_prepare")

_writing_builder.add_edge("review_prepare", "review_math")
_writing_builder.add_edge("review_prepare", "review_consistency")
_writing_builder.add_edge("review_prepare", "review_search_verification")
_writing_builder.add_edge("review_prepare", "review_source_alignment")

_writing_builder.add_edge("review_math", "review_merge")
_writing_builder.add_edge("review_consistency", "review_merge")
_writing_builder.add_edge("review_search_verification", "review_merge")
_writing_builder.add_edge("review_source_alignment", "review_merge")

_writing_builder.add_conditional_edges(
    "review_merge",
    route_after_review,
    {
        "revise": "revise",
        "summarize": "summarize",
    },
)

_writing_builder.add_conditional_edges(
    "revise",
    route_after_revise,
    {
        "review": "review_prepare",
        "summarize": "summarize",
    },
)

_writing_builder.add_conditional_edges(
    "summarize",
    route_next_section,
    {
        "next": "select",
        "done": "finalize",
    },
)

_writing_builder.add_edge("finalize", END)

_writing_app = _writing_builder.compile()


def run_writing_subgraph(
    state: ReportState, *, search_client: SearchClient | None = None
) -> ReportState:
    init_state: WritingSectionState = {
        "report_state": state,
        "search_client": search_client,
        "section_order": [],
        "current_section_idx": 0,
        "current_section_id": "",
        "current_section_md": "",
        "current_review_round": 0,
        "current_issues": [],
        "completed_sections": [],
        "max_review_rounds": 3,
        "review_allowed_sources": [],
        "review_tool_remaining": 0,
        "review_outputs": {},
        # Agent 写作相关字段
        "agent_search_count": 0,
        "agent_new_source_ids": [],
    }

    final_state = _writing_app.invoke(init_state, config={"recursion_limit": 500})
    if isinstance(final_state, dict) and "report_state" in final_state:
        return final_state["report_state"]
    return state
