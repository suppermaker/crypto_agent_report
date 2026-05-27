from __future__ import annotations

from typing import Any

from .context import ReportState
from .lifecycle import IntentKind
from .services import has_completed_material_snapshot, has_report_material_source, has_values
from .nodes.base import _intent_from_state, _last_user_text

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
