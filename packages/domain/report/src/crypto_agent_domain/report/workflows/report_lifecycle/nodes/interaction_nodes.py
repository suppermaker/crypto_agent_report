from __future__ import annotations

from typing import Any

from langchain_core.runnables import RunnableConfig

from ..context import ReportState
from ..runtime_config import _build_lifecycle_store
from .base import _intent_from_state, _session_from_state

async def retrieve_report_context_node(state: ReportState, config: RunnableConfig) -> dict[str, Any]:
    session = _session_from_state(state)
    if not session.active_report_id or not session.active_version_id:
        return {"report_context": {}, "final_message": "missing active report"}
    artifact = await _build_lifecycle_store(config).load_artifact_index(
        session.thread_id,
        session.owner_user_id,
        session.active_report_id,
        session.active_version_id,
    )
    return {"report_context": artifact.model_dump(mode="json")}


async def build_edit_plan_node(state: ReportState, config: RunnableConfig) -> dict[str, Any]:
    _ = config
    intent = _intent_from_state(state)
    return {"edit_plan": {"target_sections": list(intent.target_sections), "edit_action": intent.edit_action.value}}


async def apply_section_patch_node(state: ReportState, config: RunnableConfig) -> dict[str, Any]:
    _ = config
    return {"section_patch_result": {"status": "planned", "edit_plan": state.get("edit_plan", {})}}
