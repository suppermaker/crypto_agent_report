from __future__ import annotations

from collections import defaultdict
from collections.abc import Iterable, Mapping, Sequence
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

from .types import ExtractionIssue, FieldDefinition, ResolvedClaim


FieldQualityStatus = Literal[
    "supported",
    "missing",
    "conflicted",
    "ambiguous",
    "rejected",
]


class FieldQualityResult(BaseModel):
    model_config = ConfigDict(extra="forbid")

    field_path: str = Field(min_length=1)
    status: FieldQualityStatus
    claim_count: int = Field(ge=0)
    evidence_anchor_count: int = Field(ge=0)
    issue_count: int = Field(ge=0)


class ExtractionQualityReport(BaseModel):
    """Descriptive extraction quality; it never acts as a generation gate."""

    model_config = ConfigDict(extra="forbid")

    schema_version: str = Field(min_length=1)
    total_field_count: int = Field(ge=0)
    supported_field_count: int = Field(ge=0)
    missing_field_count: int = Field(ge=0)
    conflicted_field_count: int = Field(ge=0)
    ambiguous_field_count: int = Field(ge=0)
    rejected_field_count: int = Field(ge=0)
    assessed_field_count: int = Field(ge=0)
    evidence_covered_field_count: int = Field(ge=0)
    evidence_coverage: float = Field(ge=0.0, le=1.0)
    generation_readiness: Literal["allowed_with_missing_fields"] = "allowed_with_missing_fields"
    fields: tuple[FieldQualityResult, ...]

    @model_validator(mode="after")
    def validate_counts(self) -> "ExtractionQualityReport":
        status_total = (
            self.supported_field_count
            + self.missing_field_count
            + self.conflicted_field_count
            + self.ambiguous_field_count
            + self.rejected_field_count
        )
        if status_total != self.total_field_count or len(self.fields) != self.total_field_count:
            raise ValueError("quality report status counts must partition all schema fields")
        if self.assessed_field_count != self.total_field_count - self.missing_field_count:
            raise ValueError("assessed_field_count must exclude only missing fields")
        if self.evidence_covered_field_count > self.assessed_field_count:
            raise ValueError("evidence coverage count cannot exceed assessed fields")
        expected_coverage = (
            self.evidence_covered_field_count / self.assessed_field_count
            if self.assessed_field_count
            else 0.0
        )
        if self.evidence_coverage != expected_coverage:
            raise ValueError("evidence_coverage does not match its counts")
        return self


def build_extraction_quality_report(
    *,
    schema_version: str,
    field_definitions: Mapping[str, FieldDefinition] | Iterable[FieldDefinition],
    claims: Sequence[ResolvedClaim],
    issues: Sequence[ExtractionIssue] = (),
    ambiguous_field_paths: Iterable[str] = (),
) -> ExtractionQualityReport:
    """Build an order-independent, field-level report from extraction outputs.

    Evidence coverage is the share of non-missing schema fields that have at
    least one validated evidence anchor. Ambiguity must be supplied explicitly;
    the extraction pipeline does not currently produce an ambiguity status.
    """

    definitions = _definitions_by_path(field_definitions)
    known_paths = set(definitions)
    claims_by_path: dict[str, list[ResolvedClaim]] = defaultdict(list)
    for claim in claims:
        _require_known_path(claim.field_path, known_paths, source="claim")
        claims_by_path[claim.field_path].append(claim)

    issues_by_path: dict[str, list[ExtractionIssue]] = defaultdict(list)
    for issue in issues:
        if issue.field_path is None:
            continue
        _require_known_path(issue.field_path, known_paths, source="issue")
        issues_by_path[issue.field_path].append(issue)

    ambiguous = set(ambiguous_field_paths)
    unknown_ambiguous = ambiguous - known_paths
    if unknown_ambiguous:
        raise ValueError(f"unknown ambiguous field paths: {sorted(unknown_ambiguous)}")
    claimed_ambiguous = ambiguous & set(claims_by_path)
    if claimed_ambiguous:
        raise ValueError(
            "ambiguous fields must not also contain resolved claims: "
            f"{sorted(claimed_ambiguous)}"
        )

    field_results: list[FieldQualityResult] = []
    for field_path in sorted(known_paths):
        field_claims = claims_by_path.get(field_path, [])
        field_issues = issues_by_path.get(field_path, [])
        status = _field_status(
            field_path=field_path,
            claims=field_claims,
            issues=field_issues,
            ambiguous=ambiguous,
        )
        field_results.append(
            FieldQualityResult(
                field_path=field_path,
                status=status,
                claim_count=len(field_claims),
                evidence_anchor_count=sum(len(claim.anchors) for claim in field_claims),
                issue_count=len(field_issues),
            )
        )

    counts = {
        status: sum(result.status == status for result in field_results)
        for status in ("supported", "missing", "conflicted", "ambiguous", "rejected")
    }
    assessed_count = len(field_results) - counts["missing"]
    evidence_covered_count = sum(
        result.status != "missing" and result.evidence_anchor_count > 0
        for result in field_results
    )
    return ExtractionQualityReport(
        schema_version=schema_version,
        total_field_count=len(field_results),
        supported_field_count=counts["supported"],
        missing_field_count=counts["missing"],
        conflicted_field_count=counts["conflicted"],
        ambiguous_field_count=counts["ambiguous"],
        rejected_field_count=counts["rejected"],
        assessed_field_count=assessed_count,
        evidence_covered_field_count=evidence_covered_count,
        evidence_coverage=(evidence_covered_count / assessed_count if assessed_count else 0.0),
        fields=tuple(field_results),
    )


def _definitions_by_path(
    definitions: Mapping[str, FieldDefinition] | Iterable[FieldDefinition],
) -> dict[str, FieldDefinition]:
    if isinstance(definitions, Mapping):
        result = dict(definitions)
        mismatches = sorted(path for path, definition in result.items() if path != definition.field_path)
        if mismatches:
            raise ValueError(f"field definition keys do not match field_path: {mismatches}")
        return result

    result: dict[str, FieldDefinition] = {}
    for definition in definitions:
        if definition.field_path in result:
            raise ValueError(f"duplicate field definition: {definition.field_path}")
        result[definition.field_path] = definition
    return result


def _require_known_path(field_path: str, known_paths: set[str], *, source: str) -> None:
    if field_path not in known_paths:
        raise ValueError(f"unknown {source} field path: {field_path}")


def _field_status(
    *,
    field_path: str,
    claims: Sequence[ResolvedClaim],
    issues: Sequence[ExtractionIssue],
    ambiguous: set[str],
) -> FieldQualityStatus:
    if field_path in ambiguous:
        return "ambiguous"
    if any(claim.status == "conflicted" for claim in claims):
        return "conflicted"
    if any(claim.status == "constraint_violated" for claim in claims) or issues:
        return "rejected"
    if claims and all(claim.status == "accepted" for claim in claims):
        return "supported"
    return "missing"
