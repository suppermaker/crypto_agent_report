from __future__ import annotations

from typing import Any

from crypto_agent_domain.report.workflows.orchestrator.services import (
    has_completed_material_snapshot,
    has_report_material_source,
)


def has_generated_report(state: dict[str, Any]) -> bool:
    """Return whether the current conversation already has a generated report artifact."""
    return bool(
        state.get("report_generated")
        or state.get("final_report_path")
        or state.get("active_report_id")
        or state.get("active_version_id")
    )


def has_pending_report_material_source(state: dict[str, Any]) -> bool:
    """Return whether new material should be ingested before report generation/interaction."""
    runtime_state = dict(state)
    return (
        has_report_material_source(runtime_state)
        and not has_completed_material_snapshot(runtime_state)
        and not has_generated_report(runtime_state)
    )


def material_snapshot_ready(state: dict[str, Any]) -> bool:
    return has_completed_material_snapshot(dict(state))
