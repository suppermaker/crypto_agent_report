from __future__ import annotations

from pathlib import Path
from typing import Any

from pydantic import BaseModel, Field

from crypto_agent_domain.report.domain import report_audit as auditor_tools

from ..lifecycle import AuditIssue, AuditResult, ErrorCode, QualityGateResult, ServiceResult
from ..lifecycle.errors import sanitize_error_details


class ReportAuditingInput(BaseModel):
    report_draft_path: str
    report_draft_roots: list[str] = Field(default_factory=list)
    key_info: dict[str, Any] = Field(default_factory=dict)
    evidence_quality_reports: dict[str, dict[str, Any]] = Field(default_factory=dict)
    required_evidence_chapter_ids: list[str] = Field(default_factory=list)


class ReportAuditingService:
    def audit(self, payload: ReportAuditingInput) -> ServiceResult:
        try:
            report_path = _resolve_existing_file(payload.report_draft_path, payload.report_draft_roots)

            integrity = auditor_tools.integrity_check(str(report_path))
            consistency = auditor_tools.consistency_check(str(report_path), payload.key_info)
            audit_result = _build_audit_result(
                str(report_path),
                integrity,
                consistency,
                payload.evidence_quality_reports,
                payload.required_evidence_chapter_ids,
            )
            return ServiceResult(
                status="succeeded",
                gate_results=[
                    QualityGateResult(
                        gate="audit",
                        passed=audit_result.passed,
                        message="report audit passed" if audit_result.passed else "report audit found issues",
                    )
                ],
                data={"audit_result": audit_result.model_dump(mode="json")},
            )
        except Exception as exc:
            details = sanitize_error_details({"error_class": type(exc).__name__, "gate": "audit"})
            return ServiceResult(
                status="failed",
                gate_results=[
                    QualityGateResult(
                        gate="audit",
                        passed=False,
                        message="report auditing failed",
                        error_code=ErrorCode.TOOL_EXECUTION_FAILED,
                        error_details=details,
                    )
                ],
                error_code=ErrorCode.TOOL_EXECUTION_FAILED,
                error_details=details,
                message="report auditing failed",
            )


def _build_audit_result(
    audit_ref: str,
    integrity: dict[str, Any],
    consistency: dict[str, Any],
    evidence_quality_reports: dict[str, dict[str, Any]],
    required_evidence_chapter_ids: list[str],
) -> AuditResult:
    issues: list[AuditIssue] = []
    for message in integrity.get("issues", []):
        issues.append(AuditIssue(code="integrity", message=str(message), evidence_ref=audit_ref))
    for message in consistency.get("issues", []):
        issues.append(AuditIssue(code="consistency", message=str(message), evidence_ref=audit_ref))

    evidence_passed = True
    missing_reports = sorted(set(required_evidence_chapter_ids).difference(evidence_quality_reports))
    for chapter_id in missing_reports:
        evidence_passed = False
        issues.append(
            AuditIssue(
                code="evidence_report_missing",
                message=f"chapter {chapter_id} has no evidence quality report",
                section_id=chapter_id,
            )
        )
    for chapter_id, report in sorted(evidence_quality_reports.items()):
        missing_count = int(report.get("missing_required_count") or 0)
        status = str(report.get("status") or "")
        if missing_count <= 0 and status in {"", "complete"}:
            continue
        evidence_passed = False
        issues.append(
            AuditIssue(
                code="evidence_coverage",
                message=(
                    f"chapter {chapter_id} has insufficient required evidence: "
                    f"missing_required_count={missing_count}, status={status or 'unknown'}"
                ),
                section_id=chapter_id,
            )
        )

    integrity_passed = bool(integrity.get("passed"))
    consistency_passed = bool(consistency.get("passed"))
    return AuditResult(
        passed=integrity_passed and consistency_passed and evidence_passed,
        integrity_passed=integrity_passed,
        consistency_passed=consistency_passed,
        evidence_passed=evidence_passed,
        issues=issues,
        audit_ref=audit_ref,
    )


def _resolve_existing_file(path: str, roots: list[str]) -> Path:
    if not roots:
        raise ValueError("report_draft_roots is required.")
    target = Path(path).expanduser().resolve()
    resolved_roots = [Path(root).expanduser().resolve() for root in roots]
    if not any(_is_relative_to(target, root) for root in resolved_roots):
        raise ValueError("report_draft_path is outside allowed roots.")
    if not target.is_file():
        raise FileNotFoundError("report_draft_path does not exist.")
    return target


def _is_relative_to(path: Path, root: Path) -> bool:
    try:
        path.relative_to(root)
        return True
    except ValueError:
        return False
