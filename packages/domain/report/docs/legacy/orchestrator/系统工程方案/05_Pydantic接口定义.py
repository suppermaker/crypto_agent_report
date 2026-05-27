"""System engineering interface draft for Report Orchestrator v3.

This file is documentation, not imported runtime code. Runtime code must define
the implementation source of truth under workflows/orchestrator/lifecycle, and
Phase 1 contract tests must keep those runtime models aligned with this draft.
"""

from __future__ import annotations

if __name__ != "__main__":
    raise ImportError(
        "05_Pydantic接口定义.py is a documentation-only contract draft. "
        "Runtime code must import workflows/orchestrator/lifecycle/types.py."
    )

from enum import Enum
from typing import Any, Literal, Mapping

from pydantic import BaseModel, Field


class IntentKind(str, Enum):
    GENERATE_REPORT = "generate_report"
    EDIT_REPORT = "edit_report"
    ASK_REPORT = "ask_report"
    MANAGE_MATERIALS = "manage_materials"
    IMAGE_ANALYSIS = "image_analysis"
    QA_PROBLEM = "qa_problem"
    UNKNOWN = "unknown"


class EditAction(str, Enum):
    ADD = "add"
    REWRITE = "rewrite"
    DELETE = "delete"
    REPLACE = "replace"
    NONE = "none"


class EvidenceSourceType(str, Enum):
    USER_TEXT = "user_text"
    UPLOADED_FILE = "uploaded_file"
    IMAGE = "image"
    ONLINE_FORM = "online_form"
    STRUCTURED_EXTRACT = "structured_extract"
    GENERATED_SECTION = "generated_section"


class ArtifactStatus(str, Enum):
    DRAFT = "draft"
    RENDERED = "rendered"
    REVIEWED = "reviewed"
    PUBLISHED = "published"
    FAILED = "failed"


class AuditStatus(str, Enum):
    PENDING = "pending"
    PASSED = "passed"
    FAILED = "failed"


class OperationStatus(str, Enum):
    PLANNED = "planned"
    RUNNING = "running"
    SUCCEEDED = "succeeded"
    FAILED = "failed"


class ErrorCode(str, Enum):
    UNAUTHENTICATED = "unauthenticated"
    INVALID_THREAD = "invalid_thread"
    INTENT_SCHEMA_INVALID = "intent_schema_invalid"
    LOW_CONFIDENCE_INTENT = "low_confidence_intent"
    MISSING_ACTIVE_REPORT = "missing_active_report"
    MISSING_ACTIVE_VERSION = "missing_active_version"
    EVIDENCE_NOT_FOUND = "evidence_not_found"
    DUPLICATE_EVIDENCE = "duplicate_evidence"
    SECTION_NOT_FOUND = "section_not_found"
    SECTION_SCHEMA_INVALID = "section_schema_invalid"
    SCHEMA_MISMATCH = "schema_mismatch"
    VERSION_CHAIN_INVALID = "version_chain_invalid"
    PUBLISH_CONFLICT = "publish_conflict"
    PERMISSION_DENIED = "permission_denied"
    RETENTION_LIMIT_EXCEEDED = "retention_limit_exceeded"
    TOOL_EXECUTION_FAILED = "tool_execution_failed"
    EXTERNAL_SERVICE_FAILED = "external_service_failed"


class Permission(str, Enum):
    READ_SESSION = "read_session"
    WRITE_SESSION = "write_session"
    INGEST_EVIDENCE = "ingest_evidence"
    READ_ARTIFACT = "read_artifact"
    WRITE_ARTIFACT = "write_artifact"
    PUBLISH_VERSION = "publish_version"


class UserIntent(BaseModel):
    intent: IntentKind
    target_report_id: str | None = None
    target_version_id: str | None = None
    target_sections: list[str] = Field(default_factory=list)
    edit_action: EditAction = EditAction.NONE
    material_refs: list[str] = Field(default_factory=list)
    question: str | None = None
    confidence_score: float = Field(ge=0.0, le=1.0)
    confidence_reason: str


class QualityGateResult(BaseModel):
    gate: Literal[
        "thread",
        "identity",
        "permission",
        "intent",
        "active_version",
        "evidence",
        "plan",
        "writing",
        "render",
        "audit",
        "publish",
        "context",
    ]
    passed: bool
    message: str
    error_code: ErrorCode | None = None
    error_details: dict[str, Any] = Field(default_factory=dict)
    evidence_ref: str | None = None


class EvidenceItem(BaseModel):
    evidence_id: str
    source_type: EvidenceSourceType
    source_ref: str
    content_hash: str
    extracted_text_ref: str | None = None
    structured_ref: str | None = None
    vector_ref: str | None = None
    summary: str
    created_at: str


class StructuredInfoSnapshot(BaseModel):
    snapshot_id: str
    evidence_ids: list[str] = Field(default_factory=list)
    core_info: dict[str, Any] = Field(default_factory=dict)
    key_info: dict[str, Any] = Field(default_factory=dict)
    system_key_info_chapter2: dict[str, Any] = Field(default_factory=dict)
    content_hash: str
    created_at: str


class SectionState(BaseModel):
    section_id: str
    title: str
    content_ref: str | None = None
    content_hash: str | None = None
    evidence_ids: list[str] = Field(default_factory=list)
    dependency_section_ids: list[str] = Field(default_factory=list)
    audit_status: AuditStatus = AuditStatus.PENDING
    last_operation_id: str | None = None


class AuditIssue(BaseModel):
    code: str
    message: str
    section_id: str | None = None
    evidence_ref: str | None = None


class AuditResult(BaseModel):
    passed: bool
    integrity_passed: bool
    consistency_passed: bool
    issues: list[AuditIssue] = Field(default_factory=list)
    audit_ref: str | None = None


class ReportArtifact(BaseModel):
    report_id: str
    version_id: str
    parent_version_id: str | None = None
    schema_version: str = "orchestrator_report_artifact_v1"
    status: ArtifactStatus
    writer_artifact_ref: str | None = None
    generated_data_path: str | None = None
    report_draft_path: str | None = None
    final_report_path: str | None = None
    download_ref: str | None = None
    section_index: dict[str, SectionState] = Field(default_factory=dict)
    audit_result: AuditResult | None = None
    created_at: str


class ReportOperation(BaseModel):
    operation_id: str
    intent: UserIntent
    status: OperationStatus
    target_report_id: str | None = None
    target_version_id: str | None = None
    target_sections: list[str] = Field(default_factory=list)
    evidence_ids: list[str] = Field(default_factory=list)
    gate_results: list[QualityGateResult] = Field(default_factory=list)
    result_ref: str | None = None
    error_code: ErrorCode | None = None
    session_sequence: int | None = None
    duration_ms: int | None = None
    created_at: str
    finished_at: str | None = None


class ReportSession(BaseModel):
    thread_id: str
    owner_user_id: str
    active_report_id: str | None = None
    active_version_id: str | None = None
    evidence_index: dict[str, EvidenceItem] = Field(default_factory=dict)
    report_index: dict[str, ReportArtifact] = Field(default_factory=dict)
    operation_log_tail: list[ReportOperation] = Field(default_factory=list)
    operation_count: int = 0
    sequence_number: int = 0
    updated_at: str


class ReportPlanItem(BaseModel):
    section_id: str
    title: str
    prompt_names: list[str] = Field(default_factory=list)
    dependency_section_ids: list[str] = Field(default_factory=list)
    picture_var_ids: list[str] = Field(default_factory=list)
    deterministic_tool: str | None = None


class ReportPlan(BaseModel):
    plan_id: str
    schema_version: str
    items: list[ReportPlanItem]
    dependency_batches: list[list[str]] = Field(default_factory=list)


class EditPlan(BaseModel):
    base_report_id: str
    base_version_id: str
    target_sections: list[str]
    affected_sections: list[str]
    action: EditAction
    evidence_ids: list[str] = Field(default_factory=list)
    constraints: list[str] = Field(default_factory=list)


class ReportQuestionContext(BaseModel):
    report_id: str
    version_id: str
    sections: list[SectionState]
    evidence: list[EvidenceItem] = Field(default_factory=list)
    question: str


class ServiceResult(BaseModel):
    status: Literal["succeeded", "failed"]
    gate_results: list[QualityGateResult] = Field(default_factory=list)
    data: dict[str, Any] = Field(default_factory=dict)
    error_code: ErrorCode | None = None
    error_details: dict[str, Any] = Field(default_factory=dict)
    message: str = ""


def sanitize_error_details(raw: Mapping[str, Any]) -> dict[str, str | int | float | bool | None]:
    """Documentation signature for the runtime sanitizer required in Phase 1."""

    raise NotImplementedError("Documentation-only signature; implement in lifecycle/errors.py.")
