from __future__ import annotations

from typing import Any, Dict, List

from langgraph.graph import END, StateGraph
from langgraph.types import Send

from ...core.config import DEFAULT_CONFIG
from ...core.models import default_model
from ...core.prompts import COPYEDIT_APPLY_SECTION_TEXT_PROMPT
from ...core.states import ReportState
from .states import CopyeditApplyState
from ...utils.markdown_sections import (
    ensure_wrapped_section_heading,
    find_node_by_id,
    heading_level_for_outline,
    join_report_markdown,
    section_id_from_markdown,
)
from ...utils.markdown_normalize import normalize_markdown_for_pandoc


def plan_apply(state: CopyeditApplyState) -> CopyeditApplyState:
    report_state: ReportState = state["report_state"]

    issues = [
        i
        for i in report_state.issues_log
        if isinstance(i, dict) and i.get("type") == "copyedit"
    ]
    if report_state.copyedit_new_issues > 0:
        issues = issues[-report_state.copyedit_new_issues :]

    allowed_section_ids = set((report_state.section_markdown or {}).keys())
    issues_by_section: Dict[str, List[Dict[str, Any]]] = {}
    for it in issues:
        sid = str(it.get("section_id") or "").strip()
        if not sid or sid not in allowed_section_ids:
            continue
        issues_by_section.setdefault(sid, []).append(it)

    ordered = list(report_state.section_order or [])
    if not ordered:
        ordered = list((report_state.section_markdown or {}).keys())
    target_section_ids = [sid for sid in ordered if sid in issues_by_section]

    state["issues_by_section"] = issues_by_section
    state["target_section_ids"] = target_section_ids
    state["updated_sections"] = {}
    state["apply_failures"] = []
    return state


def route_to_apply_workers(state: CopyeditApplyState) -> List[Send]:
    report_state: ReportState = state["report_state"]
    cfg = {**DEFAULT_CONFIG.__dict__, **(report_state.config or {})}
    language = report_state.requirements.language

    target = list(state.get("target_section_ids") or [])
    if not target:
        return [
            Send(
                "merge",
                {
                    "report_state": report_state,
                    "target_section_ids": [],
                    "issues_by_section": {},
                    "updated_sections": {},
                    "apply_failures": [],
                },
            )
        ]

    sends: List[Send] = []
    base = {
        "report_state": report_state,
        "target_section_ids": [],
        "issues_by_section": {},
        "updated_sections": {},
        "apply_failures": [],
    }

    for sid in target:
        md = (report_state.section_markdown or {}).get(sid, "")
        if not str(md).strip():
            continue
        sends.append(
            Send(
                "apply_section",
                {
                    **base,
                    "section_id": sid,
                    "section_markdown": md,
                    "issues": (state.get("issues_by_section") or {}).get(sid, []),
                    "language": language,
                    "cfg": cfg,
                },
            )
        )
    return sends


def apply_section(state: CopyeditApplyState) -> Dict[str, Any]:
    section_id = str(state.get("section_id") or "").strip()
    section_md = str(state.get("section_markdown") or "")
    issues = state.get("issues") or []

    try:
        if not section_id:
            raise ValueError("missing section_id")
        if not section_md.strip():
            raise ValueError("missing section_markdown")

        payload = {
            "section_id": section_id,
            "section_markdown": section_md,
            "issues": issues,
        }
        msg = default_model.invoke(
            COPYEDIT_APPLY_SECTION_TEXT_PROMPT
            + "\n\n"
            + f"Language: {state.get('language') or 'zh'}\n\n"
            + str(payload)
        )
        revised_raw = str(getattr(msg, "content", msg) or "").strip() + "\n"
        revised = normalize_markdown_for_pandoc(revised_raw)

        # Strict validation: marker must be the first non-empty line.
        first_nonempty = ""
        for ln in revised.splitlines():
            if ln.strip():
                first_nonempty = ln.strip()
                break
        if not first_nonempty.startswith("<!--") or "section_id" not in first_nonempty:
            raise ValueError("section_id marker missing or not first line")

        sid2 = section_id_from_markdown(revised)
        if not sid2:
            raise ValueError("section_id marker missing")
        if sid2 != section_id:
            raise ValueError("section_id marker modified")

        return {"updated_sections": {section_id: revised}}
    except Exception as e:
        return {"apply_failures": [{"section_id": section_id, "error": repr(e)}]}


def merge_apply(state: CopyeditApplyState) -> CopyeditApplyState:
    report_state: ReportState = state["report_state"]

    updated = dict(state.get("updated_sections") or {})
    if updated:
        # Enforce correct heading level/title after LLM edits.
        normalized: Dict[str, str] = {}
        for sid, md in updated.items():
            node = find_node_by_id(list(report_state.outline_tree or []), str(sid))
            if node is None:
                normalized[str(sid)] = md
                continue
            lvl = heading_level_for_outline(
                outline_level=int(getattr(node, "level", 1) or 1),
                report_title=report_state.requirements.title,
            )
            normalized[str(sid)] = ensure_wrapped_section_heading(
                section_markdown=md,
                heading=str(getattr(node, "title", "") or ""),
                level=lvl,
            )

        report_state.section_markdown = {
            **(report_state.section_markdown or {}),
            **normalized,
        }
        ordered = list(report_state.section_order or [])
        if not ordered:
            ordered = list((report_state.section_markdown or {}).keys())
        report_state.report_markdown = join_report_markdown(
            title=report_state.requirements.title,
            sections=[
                (report_state.section_markdown.get(sid, "") or "")
                for sid in ordered
                if (report_state.section_markdown.get(sid, "") or "").strip()
            ],
        )

    report_state.counters.copyedit_rounds += 1

    for it in state.get("apply_failures") or []:
        if not isinstance(it, dict):
            continue
        report_state.issues_log.append(
            {
                "type": "copyedit_apply_failed",
                "section_id": it.get("section_id"),
                "error": it.get("error"),
            }
        )

    return state


_apply_builder = StateGraph(CopyeditApplyState)
_apply_builder.add_node("plan", plan_apply)
_apply_builder.add_node("apply_section", apply_section)
_apply_builder.add_node("merge", merge_apply)

_apply_builder.set_entry_point("plan")
_apply_builder.add_conditional_edges("plan", route_to_apply_workers)
_apply_builder.add_edge("apply_section", "merge")
_apply_builder.add_edge("merge", END)

_apply_app = _apply_builder.compile()


def run_copyedit_apply_subgraph(state: ReportState) -> ReportState:
    init_state: CopyeditApplyState = {
        "report_state": state,
        "target_section_ids": [],
        "issues_by_section": {},
        "updated_sections": {},
        "apply_failures": [],
    }
    final_state = _apply_app.invoke(init_state)
    if isinstance(final_state, dict) and "report_state" in final_state:
        return final_state["report_state"]
    return state
