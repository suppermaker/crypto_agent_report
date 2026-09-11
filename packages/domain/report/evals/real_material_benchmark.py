from __future__ import annotations

import argparse
import hashlib
import json
import re
import zipfile
from pathlib import Path
from typing import Any, Literal
from xml.etree import ElementTree

from pydantic import BaseModel, ConfigDict, Field, model_validator

from crypto_agent_domain.report.domain.material_extraction.schema import (
    FIELD_DEFINITIONS,
    SCHEMA_VERSION,
)


BENCHMARK_SCHEMA_VERSION = "real-material-benchmark/v1"
ANNOTATION_SCHEMA_VERSION = "real-material-annotation/v1"
PILOT_SELECTION_VERSION = "material-extraction-pilot/v1"

# This set is deliberately versioned and fixed so benchmark runs remain comparable.
PILOT_FIELDS_BY_KIND: dict[str, tuple[str, ...]] = {
    "enum": (
        "核心信息表-bIsCloudDepend",
        "核心信息表-bLevelFilingStatus",
        "核心信息表-bPwdSchemeStatus",
        "核心信息表-bPwdProductStatus",
        "核心信息表-bIsRunning",
        "核心信息表-bCyberEvaluateStatus",
    ),
    "integer": (
        "核心信息表-bLevelGrade",
        "核心信息表-bServiceUserNum",
        "核心信息表-bPwdProductTotal",
        "核心信息表-bPwdProductCert",
    ),
    "array": (
        "被测系统核心信息-dSystemAssetPasswordProducts",
        "被测系统核心信息-dSystemAssetServers",
        "被测系统核心信息-dSystemAssetDatabaseManagementSystem",
        "被测系统核心信息-dSystemAssetCriticalBusinessApplications",
        "被测系统核心信息-dSystemAssetNetworkChannels",
        "被测系统核心信息-dSystemAssetSystemImportantData",
        "被测系统核心信息-dSystemAssetSecurityManagementDocuments",
    ),
    "free_text": (
        "系统名称",
        "部署环境",
        "主要功能",
        "核心信息表-aUnitName",
        "核心信息表-bSystemName",
        "核心信息表-bCloudPlatformName",
        "被测系统核心信息-aBusinessSituation",
        "被测系统核心信息-bNetworkTopology",
    ),
}
PILOT_FIELDS = tuple(
    field_path for field_kind in PILOT_FIELDS_BY_KIND.values() for field_path in field_kind
)

_missing_pilot_fields = set(PILOT_FIELDS) - set(FIELD_DEFINITIONS)
if _missing_pilot_fields:
    raise RuntimeError(f"pilot selection contains unknown schema fields: {sorted(_missing_pilot_fields)}")
if not 20 <= len(PILOT_FIELDS) <= 30 or len(PILOT_FIELDS) != len(set(PILOT_FIELDS)):
    raise RuntimeError("pilot selection must contain 20-30 unique canonical fields")


class SourceSpec(BaseModel):
    model_config = ConfigDict(extra="forbid")

    source_key: str = Field(pattern=r"^[A-Za-z0-9][A-Za-z0-9_.-]*$")
    path: str = Field(min_length=1)
    document_role: Literal[
        "original_record",
        "assessment_plan",
        "assessment_scheme",
        "entry_material",
        "user_message_export",
        "other_input",
        "final_report",
    ]
    usage: Literal["extraction_input", "gold_reference"]
    revision: str | None = None
    supersedes_source_key: str | None = None

    @model_validator(mode="after")
    def protect_final_report_boundary(self) -> "SourceSpec":
        if self.document_role == "final_report" and self.usage != "gold_reference":
            raise ValueError("final_report must be gold_reference and can never be extraction_input")
        if self.usage == "gold_reference" and self.document_role != "final_report":
            raise ValueError("only final_report may be configured as gold_reference")
        return self


class CaseSpec(BaseModel):
    model_config = ConfigDict(extra="forbid")

    case_id: str = Field(pattern=r"^[A-Za-z0-9][A-Za-z0-9_.-]*$")
    sources: tuple[SourceSpec, ...] = Field(min_length=1)

    @model_validator(mode="after")
    def validate_sources(self) -> "CaseSpec":
        source_keys = [source.source_key for source in self.sources]
        if len(source_keys) != len(set(source_keys)):
            raise ValueError("source_key must be unique within a case")
        available_keys = set(source_keys)
        for source in self.sources:
            if source.supersedes_source_key is not None:
                if source.supersedes_source_key == source.source_key:
                    raise ValueError("a source cannot supersede itself")
                if source.supersedes_source_key not in available_keys:
                    raise ValueError(
                        f"unknown supersedes_source_key: {source.supersedes_source_key}"
                    )
        if not any(source.usage == "extraction_input" for source in self.sources):
            raise ValueError("each case requires at least one extraction_input")
        return self


class BenchmarkConfig(BaseModel):
    model_config = ConfigDict(extra="forbid")

    schema_version: Literal["real-material-benchmark/v1"] = BENCHMARK_SCHEMA_VERSION
    cases: tuple[CaseSpec, ...] = Field(min_length=1)

    @model_validator(mode="after")
    def validate_cases(self) -> "BenchmarkConfig":
        case_ids = [case.case_id for case in self.cases]
        if len(case_ids) != len(set(case_ids)):
            raise ValueError("case_id must be unique")
        return self


class SourceInventory(BaseModel):
    model_config = ConfigDict(extra="forbid")

    source_key: str
    document_role: str
    usage: Literal["extraction_input", "gold_reference"]
    revision: str | None
    supersedes_source_key: str | None
    suffix: str
    sha256: str
    byte_size: int = Field(ge=0)
    paragraph_count: int | None = Field(default=None, ge=0)
    table_count: int | None = Field(default=None, ge=0)
    drawing_count: int | None = Field(default=None, ge=0)
    embedded_object_count: int | None = Field(default=None, ge=0)


class CaseInventory(BaseModel):
    model_config = ConfigDict(extra="forbid")

    case_id: str
    sources: tuple[SourceInventory, ...]


class BenchmarkInventory(BaseModel):
    model_config = ConfigDict(extra="forbid")

    schema_version: Literal["real-material-benchmark/v1"] = BENCHMARK_SCHEMA_VERSION
    material_schema_version: str = SCHEMA_VERSION
    pilot_selection_version: str = PILOT_SELECTION_VERSION
    pilot_fields: tuple[str, ...] = PILOT_FIELDS
    cases: tuple[CaseInventory, ...]


class EvidenceReference(BaseModel):
    model_config = ConfigDict(extra="forbid")

    source_key: str = Field(min_length=1)
    quote: str = Field(min_length=1)
    element_id: str | None = None


class ConflictCandidate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    value: Any
    evidence: tuple[EvidenceReference, ...] = Field(min_length=1)


AnnotationStatus = Literal[
    "unreviewed",
    "supported",
    "absent_in_bundle",
    "conflicted",
    "ambiguous",
    "not_applicable",
]


class FieldAnnotation(BaseModel):
    model_config = ConfigDict(extra="forbid")

    field_path: str
    field_kind: Literal["enum", "integer", "array", "free_text"]
    status: AnnotationStatus = "unreviewed"
    value: Any | None = None
    evidence: tuple[EvidenceReference, ...] = ()
    candidates: tuple[ConflictCandidate, ...] = ()
    annotator_note: str | None = None
    model_suggestion: dict[str, Any] | None = None

    @model_validator(mode="after")
    def validate_status_payload(self) -> "FieldAnnotation":
        if self.field_path not in PILOT_FIELDS:
            raise ValueError(f"field is outside fixed pilot selection: {self.field_path}")
        expected_kind = _pilot_kind(self.field_path)
        if self.field_kind != expected_kind:
            raise ValueError(
                f"field_kind for {self.field_path} must be {expected_kind}, got {self.field_kind}"
            )
        if self.status == "unreviewed":
            if self.value is not None or self.evidence or self.candidates:
                raise ValueError("unreviewed fields cannot contain a judgment")
        elif self.status == "supported":
            if self.value is None or not self.evidence or self.candidates:
                raise ValueError("supported fields require value and evidence, without candidates")
        elif self.status in {"absent_in_bundle", "not_applicable"}:
            if self.value is not None or self.evidence or self.candidates:
                raise ValueError(f"{self.status} fields cannot contain value, evidence, or candidates")
        elif self.status == "conflicted":
            distinct = {_stable_value(candidate.value) for candidate in self.candidates}
            if self.value is not None or self.evidence or len(distinct) < 2:
                raise ValueError("conflicted fields require at least two distinct evidenced candidates")
        elif self.status == "ambiguous":
            if self.value is not None or not (self.evidence or self.candidates):
                raise ValueError("ambiguous fields require evidence or evidenced candidates")
        return self


class CaseAnnotations(BaseModel):
    model_config = ConfigDict(extra="forbid")

    case_id: str
    fields: tuple[FieldAnnotation, ...]

    @model_validator(mode="after")
    def validate_field_set(self) -> "CaseAnnotations":
        paths = [field.field_path for field in self.fields]
        if len(paths) != len(set(paths)):
            raise ValueError("field_path must be unique within a case annotation")
        if set(paths) != set(PILOT_FIELDS):
            raise ValueError("each case annotation must contain the complete fixed pilot selection")
        return self


class AnnotationDataset(BaseModel):
    model_config = ConfigDict(extra="forbid")

    schema_version: Literal["real-material-annotation/v1"] = ANNOTATION_SCHEMA_VERSION
    material_schema_version: str = SCHEMA_VERSION
    pilot_selection_version: str = PILOT_SELECTION_VERSION
    cases: tuple[CaseAnnotations, ...]


class PredictionField(BaseModel):
    model_config = ConfigDict(extra="forbid")

    field_path: str
    status: Literal[
        "supported", "absent_in_bundle", "conflicted", "ambiguous", "not_applicable", "rejected"
    ]
    value: Any | None = None
    evidence: tuple[EvidenceReference, ...] = ()


class CasePredictions(BaseModel):
    model_config = ConfigDict(extra="forbid")

    case_id: str
    fields: tuple[PredictionField, ...]

    @model_validator(mode="after")
    def validate_fields(self) -> "CasePredictions":
        paths = [field.field_path for field in self.fields]
        if len(paths) != len(set(paths)):
            raise ValueError("prediction field_path must be unique within a case")
        unknown = set(paths) - set(PILOT_FIELDS)
        if unknown:
            raise ValueError(f"predictions contain fields outside pilot selection: {sorted(unknown)}")
        return self


class PredictionDataset(BaseModel):
    model_config = ConfigDict(extra="forbid")

    schema_version: Literal["real-material-predictions/v1"] = "real-material-predictions/v1"
    cases: tuple[CasePredictions, ...]


class EvaluationMetrics(BaseModel):
    model_config = ConfigDict(extra="forbid")

    reviewed_field_count: int
    supported_gold_count: int
    value_exact_count: int
    value_exact_accuracy: float
    grounding_exact_count: int
    grounding_exact_accuracy: float
    missing_gold_count: int
    missing_hallucination_count: int
    missing_hallucination_rate: float
    conflict_gold_count: int
    conflict_predicted_count: int
    conflict_true_positive: int
    conflict_precision: float
    conflict_recall: float
    conflict_f1: float


def load_config(path: Path) -> BenchmarkConfig:
    return BenchmarkConfig.model_validate_json(path.read_text(encoding="utf-8"))


def build_inventory(config: BenchmarkConfig, *, base_dir: Path) -> BenchmarkInventory:
    cases: list[CaseInventory] = []
    for case in config.cases:
        sources: list[SourceInventory] = []
        for source in case.sources:
            source_path = _resolve_source_path(source.path, base_dir)
            if not source_path.is_file():
                raise FileNotFoundError(f"configured source is not a file: {source.source_key}")
            structure = _docx_structure(source_path) if source_path.suffix.lower() == ".docx" else {}
            sources.append(
                SourceInventory(
                    source_key=source.source_key,
                    document_role=source.document_role,
                    usage=source.usage,
                    revision=source.revision,
                    supersedes_source_key=source.supersedes_source_key,
                    suffix=source_path.suffix.lower(),
                    sha256=_sha256_file(source_path),
                    byte_size=source_path.stat().st_size,
                    **structure,
                )
            )
        cases.append(CaseInventory(case_id=case.case_id, sources=tuple(sources)))
    return BenchmarkInventory(cases=tuple(cases))


def build_annotation_template(config: BenchmarkConfig) -> AnnotationDataset:
    fields = tuple(
        FieldAnnotation(field_path=field_path, field_kind=_pilot_kind(field_path))
        for field_path in PILOT_FIELDS
    )
    return AnnotationDataset(
        cases=tuple(CaseAnnotations(case_id=case.case_id, fields=fields) for case in config.cases)
    )


def build_review_queue(config: BenchmarkConfig, predictions: PredictionDataset) -> AnnotationDataset:
    by_case = _unique_cases(predictions.cases, "predictions")
    unknown_cases = set(by_case) - {case.case_id for case in config.cases}
    if unknown_cases:
        raise ValueError(f"predictions contain case IDs outside benchmark config: {sorted(unknown_cases)}")
    cases = []
    for case in config.cases:
        predicted = {
            item.field_path: item
            for item in (by_case[case.case_id].fields if case.case_id in by_case else ())
        }
        fields = []
        for field_path in PILOT_FIELDS:
            suggestion = predicted.get(field_path)
            fields.append(
                FieldAnnotation(
                    field_path=field_path,
                    field_kind=_pilot_kind(field_path),
                    model_suggestion=(suggestion.model_dump(mode="json") if suggestion else None),
                )
            )
        cases.append(CaseAnnotations(case_id=case.case_id, fields=tuple(fields)))
    return AnnotationDataset(cases=tuple(cases))


def evaluate_predictions(
    config: BenchmarkConfig,
    gold: AnnotationDataset,
    predictions: PredictionDataset,
) -> EvaluationMetrics:
    case_specs = {case.case_id: case for case in config.cases}
    gold_cases = _unique_cases(gold.cases, "gold")
    prediction_cases = _unique_cases(predictions.cases, "predictions")
    if set(gold_cases) != set(case_specs):
        raise ValueError("gold case IDs must exactly match benchmark config")
    if set(prediction_cases) - set(case_specs):
        raise ValueError("predictions contain case IDs outside benchmark config")

    reviewed = supported = value_exact = grounding_exact = 0
    missing_gold = missing_hallucination = 0
    conflict_gold = conflict_predicted = conflict_true_positive = 0

    for case_id, gold_case in gold_cases.items():
        prediction_by_path = {
            field.field_path: field for field in prediction_cases.get(case_id, ()).fields
        } if case_id in prediction_cases else {}
        input_keys = {
            source.source_key
            for source in case_specs[case_id].sources
            if source.usage == "extraction_input"
        }
        for field in gold_case.fields:
            _validate_evidence_sources(field, input_keys, case_id)
            if field.status == "unreviewed":
                continue
            reviewed += 1
            predicted = prediction_by_path.get(field.field_path)
            if predicted is not None:
                _validate_evidence_sources(predicted, input_keys, case_id)

            if field.status == "supported":
                supported += 1
                exact = (
                    predicted is not None
                    and predicted.status == "supported"
                    and _stable_value(predicted.value) == _stable_value(field.value)
                )
                if exact:
                    value_exact += 1
                    gold_evidence = {_evidence_identity(item) for item in field.evidence}
                    predicted_evidence = {_evidence_identity(item) for item in predicted.evidence}
                    if gold_evidence & predicted_evidence:
                        grounding_exact += 1

            if field.status in {"absent_in_bundle", "not_applicable"}:
                missing_gold += 1
                if predicted is not None and predicted.status in {"supported", "conflicted"}:
                    missing_hallucination += 1

            gold_is_conflict = field.status == "conflicted"
            predicted_is_conflict = predicted is not None and predicted.status == "conflicted"
            conflict_gold += int(gold_is_conflict)
            conflict_predicted += int(predicted_is_conflict)
            conflict_true_positive += int(gold_is_conflict and predicted_is_conflict)

    conflict_precision = _ratio(conflict_true_positive, conflict_predicted)
    conflict_recall = _ratio(conflict_true_positive, conflict_gold)
    return EvaluationMetrics(
        reviewed_field_count=reviewed,
        supported_gold_count=supported,
        value_exact_count=value_exact,
        value_exact_accuracy=_ratio(value_exact, supported),
        grounding_exact_count=grounding_exact,
        grounding_exact_accuracy=_ratio(grounding_exact, supported),
        missing_gold_count=missing_gold,
        missing_hallucination_count=missing_hallucination,
        missing_hallucination_rate=_ratio(missing_hallucination, missing_gold),
        conflict_gold_count=conflict_gold,
        conflict_predicted_count=conflict_predicted,
        conflict_true_positive=conflict_true_positive,
        conflict_precision=conflict_precision,
        conflict_recall=conflict_recall,
        conflict_f1=_ratio(2 * conflict_precision * conflict_recall, conflict_precision + conflict_recall),
    )


def _pilot_kind(field_path: str) -> Literal["enum", "integer", "array", "free_text"]:
    for kind, paths in PILOT_FIELDS_BY_KIND.items():
        if field_path in paths:
            return kind  # type: ignore[return-value]
    raise ValueError(f"unknown pilot field: {field_path}")


def _resolve_source_path(configured_path: str, base_dir: Path) -> Path:
    path = Path(configured_path).expanduser()
    return path if path.is_absolute() else (base_dir / path).resolve()


def _sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _docx_structure(path: Path) -> dict[str, int]:
    with zipfile.ZipFile(path) as archive:
        root = ElementTree.fromstring(archive.read("word/document.xml"))
        return {
            "paragraph_count": len(root.findall(".//{*}p")),
            "table_count": len(root.findall(".//{*}tbl")),
            "drawing_count": len(root.findall(".//{*}drawing")),
            "embedded_object_count": len(root.findall(".//{*}object")),
        }


def _stable_value(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def _normalize_quote(value: str) -> str:
    return re.sub(r"\s+", " ", value).strip()


def _evidence_identity(item: EvidenceReference) -> tuple[str, str]:
    return item.source_key, _normalize_quote(item.quote)


def _validate_evidence_sources(
    field: FieldAnnotation | PredictionField,
    input_keys: set[str],
    case_id: str,
) -> None:
    evidence = list(field.evidence)
    if isinstance(field, FieldAnnotation):
        evidence.extend(item for candidate in field.candidates for item in candidate.evidence)
    invalid = sorted({item.source_key for item in evidence if item.source_key not in input_keys})
    if invalid:
        raise ValueError(
            f"case {case_id} field {field.field_path} references non-input sources: {invalid}"
        )


def _unique_cases(cases: tuple[Any, ...], label: str) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for case in cases:
        if case.case_id in result:
            raise ValueError(f"duplicate {label} case_id: {case.case_id}")
        result[case.case_id] = case
    return result


def _ratio(numerator: int | float, denominator: int | float) -> float:
    return numerator / denominator if denominator else 0.0


def _write_model(path: Path, model: BaseModel) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(model.model_dump_json(indent=2), encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="Offline real-material extraction benchmark tooling")
    subparsers = parser.add_subparsers(dest="command", required=True)
    for command in ("inventory", "template"):
        command_parser = subparsers.add_parser(command)
        command_parser.add_argument("--config", type=Path, required=True)
        command_parser.add_argument("--output", type=Path, required=True)
    evaluate_parser = subparsers.add_parser("evaluate")
    evaluate_parser.add_argument("--config", type=Path, required=True)
    evaluate_parser.add_argument("--gold", type=Path, required=True)
    evaluate_parser.add_argument("--predictions", type=Path, required=True)
    evaluate_parser.add_argument("--output", type=Path, required=True)
    review_parser = subparsers.add_parser("review-queue")
    review_parser.add_argument("--config", type=Path, required=True)
    review_parser.add_argument("--predictions", type=Path, required=True)
    review_parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    config = load_config(args.config)
    if args.command == "inventory":
        result: BaseModel = build_inventory(config, base_dir=args.config.parent)
    elif args.command == "template":
        result = build_annotation_template(config)
    elif args.command == "review-queue":
        predictions = PredictionDataset.model_validate_json(args.predictions.read_text(encoding="utf-8"))
        result = build_review_queue(config, predictions)
    else:
        gold = AnnotationDataset.model_validate_json(args.gold.read_text(encoding="utf-8"))
        predictions = PredictionDataset.model_validate_json(
            args.predictions.read_text(encoding="utf-8")
        )
        result = evaluate_predictions(config, gold, predictions)
    _write_model(args.output, result)


if __name__ == "__main__":
    main()
