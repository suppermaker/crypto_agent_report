from __future__ import annotations

import pytest

from crypto_agent_domain.report.domain.material_extraction.quality import (
    ExtractionQualityReport,
    build_extraction_quality_report,
)
from crypto_agent_domain.report.domain.material_extraction.types import (
    ExtractionIssue,
    FieldDefinition,
    ResolvedClaim,
    TextEvidenceAnchor,
)


def _definition(field_path: str) -> FieldDefinition:
    return FieldDefinition(
        field_path=field_path,
        legacy_section="section",
        legacy_key=field_path,
        group_id="group",
        description=field_path,
        value_schema={"type": "string"},
        cardinality="one",
        retrieval_queries=(field_path,),
    )


def _anchor(field_path: str) -> TextEvidenceAnchor:
    return TextEvidenceAnchor(
        source_id="source-1",
        source_name="material.docx",
        segment_id="segment-1",
        quote=field_path,
        segment_char_start=0,
        segment_char_end=len(field_path),
        source_char_start=0,
        source_char_end=len(field_path),
    )


def _claim(field_path: str, status: str, *, with_evidence: bool = True) -> ResolvedClaim:
    return ResolvedClaim(
        field_path=field_path,
        status=status,
        value="value" if status == "accepted" else None,
        candidate_claim_ids=(f"claim-{field_path}",),
        anchors=(_anchor(field_path),) if with_evidence else (),
        resolution_reason="test",
    )


def test_quality_report_partitions_schema_without_blocking_missing_fields() -> None:
    definitions = [_definition(path) for path in ("supported", "missing", "conflict", "ambiguous", "rejected")]

    report = build_extraction_quality_report(
        schema_version="schema/v1",
        field_definitions=definitions,
        claims=(
            _claim("supported", "accepted"),
            _claim("conflict", "conflicted"),
            _claim("rejected", "constraint_violated", with_evidence=False),
        ),
        ambiguous_field_paths=("ambiguous",),
    )

    assert report.total_field_count == 5
    assert report.supported_field_count == 1
    assert report.missing_field_count == 1
    assert report.conflicted_field_count == 1
    assert report.ambiguous_field_count == 1
    assert report.rejected_field_count == 1
    assert report.assessed_field_count == 4
    assert report.evidence_covered_field_count == 2
    assert report.evidence_coverage == 0.5
    assert report.generation_readiness == "allowed_with_missing_fields"
    assert [field.field_path for field in report.fields] == sorted(
        [definition.field_path for definition in definitions]
    )


def test_field_issue_marks_unresolved_field_rejected() -> None:
    report = build_extraction_quality_report(
        schema_version="schema/v1",
        field_definitions=[_definition("field")],
        claims=(),
        issues=(ExtractionIssue(code="invalid_claim", message="invalid", field_path="field"),),
    )

    assert report.rejected_field_count == 1
    assert report.fields[0].status == "rejected"
    assert report.fields[0].issue_count == 1
    assert report.evidence_coverage == 0.0


def test_quality_report_is_independent_of_claim_and_definition_order() -> None:
    definitions = [_definition("a"), _definition("b"), _definition("c")]
    claims = [_claim("a", "accepted"), _claim("b", "conflicted")]

    left = build_extraction_quality_report(
        schema_version="schema/v1",
        field_definitions=definitions,
        claims=claims,
    )
    right = build_extraction_quality_report(
        schema_version="schema/v1",
        field_definitions=reversed(definitions),
        claims=tuple(reversed(claims)),
    )

    assert left == right


def test_builder_rejects_unknown_or_contradictory_field_paths() -> None:
    definitions = [_definition("known")]

    with pytest.raises(ValueError, match="unknown claim field path"):
        build_extraction_quality_report(
            schema_version="schema/v1",
            field_definitions=definitions,
            claims=(_claim("unknown", "accepted"),),
        )

    with pytest.raises(ValueError, match="ambiguous fields must not also contain resolved claims"):
        build_extraction_quality_report(
            schema_version="schema/v1",
            field_definitions=definitions,
            claims=(_claim("known", "accepted"),),
            ambiguous_field_paths=("known",),
        )


def test_quality_report_model_rejects_inconsistent_counts() -> None:
    with pytest.raises(ValueError, match="status counts must partition"):
        ExtractionQualityReport(
            schema_version="schema/v1",
            total_field_count=1,
            supported_field_count=0,
            missing_field_count=0,
            conflicted_field_count=0,
            ambiguous_field_count=0,
            rejected_field_count=0,
            assessed_field_count=1,
            evidence_covered_field_count=0,
            evidence_coverage=0.0,
            fields=(),
        )
