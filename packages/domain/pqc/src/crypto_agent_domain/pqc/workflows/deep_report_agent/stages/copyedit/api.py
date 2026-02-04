from __future__ import annotations

from ...core.config import DEFAULT_CONFIG
from ...core.states import ReportState
from .apply_graph import run_copyedit_apply_subgraph
from .review_graph import run_copyedit_subgraph

from langchain_core.messages import AIMessage

from ...utils.ui_events import emit_status


def _emit_copyedit_start_once(state: ReportState) -> None:
    if bool(getattr(state, "copyedit_started", False)):
        return
    state.copyedit_started = True
    msg = "🧹 [审校] 开始\n正在进行全文一致性与格式检查…"
    emit_status(msg)
    state.messages.append(AIMessage(content=msg))


def _emit_copyedit_end_once(state: ReportState) -> None:
    if bool(getattr(state, "copyedit_finished", False)):
        return
    state.copyedit_finished = True
    msg = "✅ [审校] 完成\n审校完成，准备渲染输出文档…"
    emit_status(msg)
    state.messages.append(AIMessage(content=msg))


def copyedit_review(state: ReportState) -> ReportState:
    _emit_copyedit_start_once(state)
    return run_copyedit_subgraph(state)


def copyedit_apply(state: ReportState) -> ReportState:
    cfg = {**DEFAULT_CONFIG.__dict__, **(state.config or {})}
    max_rounds = int(cfg.get("max_copyedit_rounds", 3))
    if state.counters.copyedit_rounds >= max_rounds:
        _emit_copyedit_end_once(state)
        return state
    out = run_copyedit_apply_subgraph(state)

    # If the loop will exit (no new issues), emit end.
    if int(getattr(out, "copyedit_new_issues", 0) or 0) == 0:
        _emit_copyedit_end_once(out)
    else:
        # If we have exhausted the copyedit budget after this apply round.
        cfg2 = {**DEFAULT_CONFIG.__dict__, **(out.config or {})}
        max_rounds2 = int(cfg2.get("max_copyedit_rounds", 3))
        if (
            int(getattr(getattr(out, "counters", None), "copyedit_rounds", 0) or 0)
            >= max_rounds2
        ):
            _emit_copyedit_end_once(out)
    return out
