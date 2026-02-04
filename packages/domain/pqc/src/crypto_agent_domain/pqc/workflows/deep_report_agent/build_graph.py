from __future__ import annotations

from typing import Any, Dict, Optional

from langgraph.graph import END, StateGraph

from .core.config import DEFAULT_CONFIG
from .core.search import SearchClient
from .core.states import ReportState
from .stages.copyedit.api import copyedit_apply, copyedit_review
from .stages.scoping.api import draft_outline, init_config
from .stages.writing.factory import make_write_sections_node
from .utils.pipeline_nodes import render


def _merged_cfg(overrides: Optional[Dict[str, Any]]) -> Dict[str, Any]:
    return {**DEFAULT_CONFIG.__dict__, **(overrides or {})}


def build_report_graph(
    *,
    search_client: SearchClient,
    config_overrides: Optional[Dict[str, Any]] = None,
):
    """Build a report workflow graph with an injected search client.

    - search_client: domain-specific implementation (uniform interface).
    - config_overrides: dict overrides applied on top of DEFAULT_CONFIG.
    """

    builder = StateGraph(ReportState)

    # Inject initial config overrides into state early.
    def init_config_with_overrides(state: ReportState) -> ReportState:
        if config_overrides:
            state.config = {**dict(state.config or {}), **dict(config_overrides)}
        return init_config(state)

    builder.add_node("init_config", init_config_with_overrides)
    builder.add_node("draft_outline", draft_outline)

    # Research stage node depends on search_client.
    from .stages.research.factory import make_research_node

    builder.add_node("research", make_research_node(search_client))
    builder.add_node("write_sections", make_write_sections_node(search_client))
    builder.add_node("copyedit_review", copyedit_review)
    builder.add_node("copyedit_apply", copyedit_apply)
    builder.add_node("render", render)

    builder.set_entry_point("init_config")
    builder.add_edge("init_config", "draft_outline")

    def route_after_outline(state: ReportState) -> str:
        cfg = _merged_cfg(state.config)
        if cfg.get("skip_research", False):
            state.issues_log.append(
                {
                    "type": "research_skipped",
                    "message": "Research stage skipped due to skip_research=True. state.sources will be empty unless pre-populated.",
                }
            )
            return "write_sections"
        return "research"

    builder.add_conditional_edges(
        "draft_outline",
        route_after_outline,
        {"research": "research", "write_sections": "write_sections"},
    )
    builder.add_edge("research", "write_sections")
    builder.add_edge("write_sections", "copyedit_review")
    builder.add_edge("copyedit_review", "copyedit_apply")

    def route_after_copyedit_apply(state: ReportState) -> str:
        cfg = _merged_cfg(state.config)
        max_rounds = int(cfg.get("max_copyedit_rounds", 3))
        if state.counters.copyedit_rounds >= max_rounds:
            return "render"
        if state.copyedit_new_issues == 0:
            return "render"
        return "copyedit_review"

    builder.add_conditional_edges(
        "copyedit_apply",
        route_after_copyedit_apply,
        {"copyedit_review": "copyedit_review", "render": "render"},
    )
    builder.add_edge("render", END)

    return builder.compile()


def build_default_report_graph(*, config_overrides: Optional[Dict[str, Any]] = None):
    from .domain.default_domain import DefaultSearchClient

    return build_report_graph(
        search_client=DefaultSearchClient(),
        config_overrides=config_overrides,
    )


def build_pqc_report_graph(*, config_overrides: Optional[Dict[str, Any]] = None):
    from .domain.pqc.pqc_domain import PQCSearchClient

    return build_report_graph(
        search_client=PQCSearchClient(),
        config_overrides=config_overrides,
    )
