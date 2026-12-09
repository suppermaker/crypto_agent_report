from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from pydantic import BaseModel, Field

from ..lifecycle import (
    ArtifactStatus,
    AuditResult,
    EditAction,
    ErrorCode,
    FileReportLifecycleStore,
    IntentKind,
    OperationStatus,
    QualityGateResult,
    ReportArtifact,
    ReportOperation,
    ReportSession,
    SectionState,
    ServiceResult,
    UserIntent,
    compute_content_hash,
    generate_operation_id,
    generate_report_id,
    generate_version_id,
)
from ..lifecycle.errors import sanitize_error_details


class ReportPublishingInput(BaseModel):
    report_id: str | None = None
    parent_version_id: str | None = None
    writer_artifact_ref: str | None = None
    generated_data_path: str | None = None
    writer_run_id: str | None = None
    generated_data: dict[str, Any] | None = None
    report_draft_path: str | None = None
    report_draft_roots: list[str] = Field(default_factory=list)
    final_report_path: str
    final_report_roots: list[str] = Field(default_factory=list)
    download_ref: str | None = None
    audit_result: AuditResult | dict[str, Any] | None = None
    user_intent: UserIntent | dict[str, Any] | None = None
    operation_id: str | None = None
    section_titles: dict[str, str] = Field(default_factory=dict)
    generated_data_roots: list[str] = Field(default_factory=list)
    material_corpus_id: str | None = None
    section_evidence_map: dict[str, list[str]] = Field(default_factory=dict)
    section_dependency_map: dict[str, list[str]] = Field(default_factory=dict)
    retrieval_manifest_path: str | None = None


class ReportPublishingService:
    def __init__(self, *, lifecycle_store: FileReportLifecycleStore) -> None:
        self.lifecycle_store = lifecycle_store

    async def publish(
        self,
        session: ReportSession,
        payload: ReportPublishingInput,
    ) -> ServiceResult:
        try:
            artifact = self._build_artifact(session, payload)
            operation = ReportOperation(
                operation_id=payload.operation_id or generate_operation_id("publish"),
                intent=self._build_intent(payload),
                status=OperationStatus.RUNNING,
                target_report_id=artifact.report_id,
                target_version_id=artifact.version_id,
                target_sections=list(artifact.section_index),
                evidence_ids=sorted(
                    {
                        evidence_id
                        for section in artifact.section_index.values()
                        for evidence_id in section.evidence_ids
                    }
                ),
            )
            return await self.lifecycle_store.atomic_publish(
                session,
                artifact,
                operation,
                expected_sequence=session.sequence_number,
            )
        except Exception as exc:
            details = sanitize_error_details({"error_class": type(exc).__name__, "gate": "publish"})
            return ServiceResult(
                status="failed",
                gate_results=[
                    QualityGateResult(
                        gate="publish",
                        passed=False,
                        message="report publishing failed",
                        error_code=ErrorCode.TOOL_EXECUTION_FAILED,
                        error_details=details,
                    )
                ],
                error_code=ErrorCode.TOOL_EXECUTION_FAILED,
                error_details=details,
                message="report publishing failed",
            )

    def _build_artifact(self, session: ReportSession, payload: ReportPublishingInput) -> ReportArtifact:
        if payload.audit_result is None:
            raise ValueError("a passed audit result is required before publication")
        audit_result = self._coerce_audit_result(payload.audit_result)
        if not audit_result.passed:
            raise ValueError("report audit must pass before publication")
        referenced_evidence_ids = {
            evidence_id for evidence_ids in payload.section_evidence_map.values() for evidence_id in evidence_ids
        }
        unknown_evidence_ids = sorted(referenced_evidence_ids.difference(session.evidence_index))
        if unknown_evidence_ids:
            raise ValueError("section evidence is not present in the active report session")
        final_report_path = _resolve_existing_file(payload.final_report_path, payload.final_report_roots, "final_report_roots")
        if not final_report_path.is_file():
            raise FileNotFoundError(f"final_report_path does not exist: {final_report_path}")

        generated_data = payload.generated_data
        if payload.writer_run_id:
            if generated_data is None or payload.generated_data_path is not None:
                raise ValueError("Report publication requires the completed database writer snapshot")
        elif generated_data is not None:
            raise ValueError("Inline report publication data requires a database writer run")
        else:
            generated_data = self._load_generated_data(payload.generated_data_path, payload.generated_data_roots)
        content_hash = compute_content_hash(
            {
                "final_report_sha256": compute_content_hash(final_report_path.read_bytes()),
                "generated_data": generated_data,
                "audit_result": audit_result.model_dump(mode="json"),
                "material_corpus_id": payload.material_corpus_id,
                "section_evidence_map": payload.section_evidence_map,
                "section_dependency_map": payload.section_dependency_map,
            }
        )
        report_id = payload.report_id or session.active_report_id or generate_report_id("report")
        version_id = generate_version_id(report_id, session.sequence_number + 1, content_hash)
        parent_version_id = payload.parent_version_id
        if parent_version_id is None and session.active_report_id == report_id:
            parent_version_id = session.active_version_id

        return ReportArtifact(
            report_id=report_id,
            version_id=version_id,
            writer_run_id=payload.writer_run_id,
            parent_version_id=parent_version_id,
            status=ArtifactStatus.REVIEWED,
            writer_artifact_ref=payload.writer_artifact_ref,
            generated_data_path=str(_resolve_existing_file(payload.generated_data_path, payload.generated_data_roots, "generated_data_roots"))
            if payload.generated_data_path
            else None,
            report_draft_path=str(_resolve_existing_file(payload.report_draft_path, payload.report_draft_roots, "report_draft_roots"))
            if payload.report_draft_path
            else None,
            final_report_path=str(final_report_path),
            download_ref=payload.download_ref,
            section_index=self._build_section_index(
                generated_data,
                payload.section_titles,
                payload.section_evidence_map,
                payload.section_dependency_map,
            ),
            audit_result=audit_result,
            material_corpus_id=payload.material_corpus_id,
            retrieval_manifest_ref=str(
                _resolve_existing_file(
                    payload.retrieval_manifest_path,
                    payload.generated_data_roots,
                    "generated_data_roots",
                )
            )
            if payload.retrieval_manifest_path
            else None,
        )

    @staticmethod
    def _build_intent(payload: ReportPublishingInput) -> UserIntent:
        if isinstance(payload.user_intent, UserIntent):
            return payload.user_intent
        if isinstance(payload.user_intent, dict):
            return UserIntent.model_validate(payload.user_intent)
        return UserIntent(
            intent=IntentKind.GENERATE_REPORT,
            edit_action=EditAction.NONE,
            confidence_score=1.0,
            confidence_reason="publishing service",
        )

    @staticmethod
    def _coerce_audit_result(value: AuditResult | dict[str, Any]) -> AuditResult:
        if isinstance(value, AuditResult):
            return value
        return AuditResult.model_validate(value)

    @staticmethod
    def _load_generated_data(path: str | None, generated_data_roots: list[str]) -> dict[str, Any]:
        if path is None:
            return {}
        target = _resolve_existing_file(path, generated_data_roots, "generated_data_roots")
        data = json.loads(target.read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            raise ValueError("generated_data_path must contain a JSON object.")
        return data

    @staticmethod
    def _build_section_index(
        generated_data: dict[str, Any],
        section_titles: dict[str, str],
        section_evidence_map: dict[str, list[str]],
        section_dependency_map: dict[str, list[str]],
    ) -> dict[str, SectionState]:
        section_index: dict[str, SectionState] = {}
        for section_id, section_payload in generated_data.items():
            section_index[str(section_id)] = SectionState(
                section_id=str(section_id),
                title=section_titles.get(str(section_id), str(section_id)),
                content_ref=f"writer_artifact/{section_id}",
                content_hash=compute_content_hash({"payload": section_payload}),
                evidence_ids=list(section_evidence_map.get(str(section_id), [])),
                dependency_section_ids=list(section_dependency_map.get(str(section_id), [])),
            )
        return section_index


def _resolve_existing_file(path: str | None, roots: list[str], roots_field: str) -> Path:
    if not path:
        raise FileNotFoundError("file path is required.")
    if not roots:
        raise ValueError(f"{roots_field} is required.")
    target = Path(path).expanduser().resolve()
    resolved_roots = [Path(root).expanduser().resolve() for root in roots]
    if not any(_is_relative_to(target, root) for root in resolved_roots):
        raise ValueError("file path is outside allowed roots.")
    if not target.is_file():
        raise FileNotFoundError("file path does not exist.")
    return target


def _is_relative_to(path: Path, root: Path) -> bool:
    try:
        path.relative_to(root)
        return True
    except ValueError:
        return False
