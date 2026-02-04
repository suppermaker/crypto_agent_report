from __future__ import annotations

from typing import Any, Dict, List

from langgraph.graph import END, StateGraph
from langgraph.types import Send

from ...core.config import DEFAULT_CONFIG
from ...core.states import ReportState
from .copyedit import (
    build_copyedit_chunks,
    copyedit_single_chunk,
)
from .states import CopyeditChunk, CopyeditMapState


def plan_copyedit_chunks(state: CopyeditMapState) -> CopyeditMapState:
    report_state: ReportState = state["report_state"]
    cfg = {**DEFAULT_CONFIG.__dict__, **(report_state.config or {})}
    chunks = build_copyedit_chunks(
        report_state.report_markdown,
        report_title=report_state.requirements.title,
        language=report_state.requirements.language,
        cfg_overrides=cfg,
    )
    state["chunks"] = chunks
    state["issues"] = []
    return state


def route_to_chunk_workers(state: CopyeditMapState) -> List[Send]:
    report_state: ReportState = state["report_state"]
    cfg = {**DEFAULT_CONFIG.__dict__, **(report_state.config or {})}
    language = report_state.requirements.language
    chunks = list(state.get("chunks") or [])
    if not chunks:
        return [
            Send("merge", {"report_state": report_state, "chunks": [], "issues": []})
        ]

    base = {"report_state": report_state, "chunks": [], "issues": []}
    return [
        Send(
            "copyedit_review_chunk",
            {
                **base,
                "chunk": c,
                "report_title": report_state.requirements.title,
                "language": language,
                "cfg": cfg,
            },
        )
        for c in chunks
    ]


def copyedit_review_chunk(state: CopyeditMapState) -> Dict[str, Any]:
    chunk: CopyeditChunk = state.get("chunk")  # type: ignore[assignment]
    if not chunk:
        return {"issues": []}
    issues = copyedit_single_chunk(
        report_title=str(state.get("report_title") or ""),
        chunk_text=chunk["text"],
        language=str(state.get("language") or "zh"),
        cfg_overrides=dict(state.get("cfg") or {}),
    )
    return {"issues": issues}


def merge_copyedit_issues(state: CopyeditMapState) -> CopyeditMapState:
    report_state: ReportState = state["report_state"]

    def _issue_key(issue: dict) -> tuple:
        return (
            issue.get("type"),
            issue.get("section_id"),
            issue.get("severity"),
            issue.get("detail"),
            issue.get("location_hint"),
        )

    before_keys = {
        _issue_key(i) for i in report_state.issues_log if isinstance(i, dict)
    }
    allowed_section_ids = set((report_state.section_markdown or {}).keys())
    if not allowed_section_ids:
        allowed_section_ids = set(report_state.section_order or [])

    new_issues = []
    for i in state.get("issues") or []:
        if not isinstance(i, dict):
            continue
        sid = str(i.get("section_id") or "").strip()
        if not sid or sid not in allowed_section_ids:
            continue
        new_issues.append(i)

    appended = 0
    for it in new_issues:
        k = _issue_key(it)
        if k in before_keys:
            continue
        report_state.issues_log.append(it)
        before_keys.add(k)
        appended += 1

    report_state.copyedit_new_issues = appended
    report_state.phase = "copyedit"
    return state


_copyedit_builder = StateGraph(CopyeditMapState)
_copyedit_builder.add_node("plan", plan_copyedit_chunks)
_copyedit_builder.add_node("copyedit_review_chunk", copyedit_review_chunk)
_copyedit_builder.add_node("merge", merge_copyedit_issues)

_copyedit_builder.set_entry_point("plan")
_copyedit_builder.add_conditional_edges("plan", route_to_chunk_workers)
_copyedit_builder.add_edge("copyedit_review_chunk", "merge")
_copyedit_builder.add_edge("merge", END)

_copyedit_app = _copyedit_builder.compile()


def run_copyedit_subgraph(state: ReportState) -> ReportState:
    init_state: CopyeditMapState = {
        "report_state": state,
        "chunks": [],
        "issues": [],
    }
    final_state = _copyedit_app.invoke(init_state)
    if isinstance(final_state, dict) and "report_state" in final_state:
        return final_state["report_state"]
    return state
