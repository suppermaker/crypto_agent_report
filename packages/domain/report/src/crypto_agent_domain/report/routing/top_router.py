from __future__ import annotations

# The top-level router is still defined in report.agent for compatibility with
# existing monkeypatch-based tests. New status helpers live in report_status.py.
from .report_status import has_generated_report, has_pending_report_material_source, material_snapshot_ready

__all__ = ["has_generated_report", "has_pending_report_material_source", "material_snapshot_ready"]
