from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

ReportRoute = Literal[
    "manage_materials",
    "generate_report",
    "report_interaction",
    "edit_report",
    "image",
    "qa_problem",
    "orchestrator",
]


class JevRouteState(BaseModel):
    last_user_text: str = Field(max_length=1600)
    has_uploaded_file: bool
    has_image: bool
    material_snapshot_ready: bool
    report_generated: bool


class JevRouteDecision(BaseModel):
    route: ReportRoute
    confidence: float = Field(ge=0.0, le=1.0)
    probabilities: dict[str, float] = Field(default_factory=dict)
    requires_confirmation: bool
    risk_score: float = Field(ge=0.0, le=3.0)
    model: str
    request_id: str | None = None
    latency_ms: int


class JevRouteObservation(BaseModel):
    provider: Literal["jev"] = "jev"
    status: Literal["ok", "disabled", "skipped", "failed"]
    decision: JevRouteDecision | None = None
    error_class: str | None = None
    error_message: str | None = None
    latency_ms: int | None = None
    skip_reason: str | None = None
