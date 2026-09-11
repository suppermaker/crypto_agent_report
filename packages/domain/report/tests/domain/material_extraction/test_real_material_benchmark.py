from __future__ import annotations

import json
import sys
import zipfile
from pathlib import Path

import pytest
from pydantic import ValidationError

REPORT_PACKAGE_ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPORT_PACKAGE_ROOT))

from evals.real_material_benchmark import (
    AnnotationDataset,
    BenchmarkConfig,
    CaseAnnotations,
    CasePredictions,
    ConflictCandidate,
    EvidenceReference,
    FieldAnnotation,
    PILOT_FIELDS,
    PILOT_FIELDS_BY_KIND,
    PredictionDataset,
    PredictionField,
    SourceSpec,
    build_annotation_template,
    build_inventory,
    build_review_queue,
    evaluate_predictions,
    main,
)


def _config(tmp_path: Path) -> BenchmarkConfig:
    input_path = tmp_path / "input.docx"
    report_path = tmp_path / "report.docx"
    document_xml = (
        '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
        "<w:body><w:p/><w:tbl/><w:drawing/><w:object/></w:body></w:document>"
    )
    for path in (input_path, report_path):
        with zipfile.ZipFile(path, "w") as archive:
            archive.writestr("word/document.xml", document_xml)
    return BenchmarkConfig.model_validate(
        {
            "cases": [
                {
                    "case_id": "case_001",
                    "sources": [
                        {
                            "source_key": "raw",
                            "path": str(input_path),
                            "document_role": "original_record",
                            "usage": "extraction_input",
                        },
                        {
                            "source_key": "report",
                            "path": str(report_path),
                            "document_role": "final_report",
                            "usage": "gold_reference",
                        },
                    ],
                }
            ]
        }
    )


def _annotation(
    field_path: str,
    status: str,
    *,
    value: object | None = None,
    evidence: tuple[EvidenceReference, ...] = (),
    candidates: tuple[ConflictCandidate, ...] = (),
) -> FieldAnnotation:
    kind = next(kind for kind, paths in PILOT_FIELDS_BY_KIND.items() if field_path in paths)
    return FieldAnnotation(
        field_path=field_path,
        field_kind=kind,
        status=status,
        value=value,
        evidence=evidence,
        candidates=candidates,
    )


def test_final_report_can_never_be_extraction_input() -> None:
    with pytest.raises(ValidationError, match="final_report must be gold_reference"):
        SourceSpec(
            source_key="report",
            path="report.docx",
            document_role="final_report",
            usage="extraction_input",
        )


def test_inventory_hashes_files_without_exposing_paths_or_copying_documents(tmp_path: Path) -> None:
    config = _config(tmp_path)
    inventory = build_inventory(config, base_dir=tmp_path)
    dumped = inventory.model_dump()
    input_item = dumped["cases"][0]["sources"][0]
    assert "path" not in input_item
    assert input_item["sha256"]
    assert input_item["paragraph_count"] == 1
    assert input_item["table_count"] == 1
    assert input_item["drawing_count"] == 1
    assert input_item["embedded_object_count"] == 1
    assert sorted(path.name for path in tmp_path.iterdir()) == ["input.docx", "report.docx"]


def test_template_contains_fixed_typed_pilot_and_is_entirely_unreviewed(tmp_path: Path) -> None:
    template = build_annotation_template(_config(tmp_path))
    fields = template.cases[0].fields
    assert 20 <= len(fields) <= 30
    assert {field.field_path for field in fields} == set(PILOT_FIELDS)
    assert {field.field_kind for field in fields} == {"enum", "integer", "array", "free_text"}
    assert {field.status for field in fields} == {"unreviewed"}


def test_review_queue_keeps_predictions_as_non_gold_suggestions(tmp_path: Path) -> None:
    config = _config(tmp_path)
    predictions = PredictionDataset(
        cases=(CasePredictions(case_id="case_001", fields=(PredictionField(field_path=PILOT_FIELDS[0], status="supported", value="是"),)),)
    )
    queue = build_review_queue(config, predictions)
    field = queue.cases[0].fields[0]
    assert field.status == "unreviewed"
    assert field.value is None
    assert field.model_suggestion == predictions.cases[0].fields[0].model_dump(mode="json")


def test_annotation_status_contracts_require_evidence_and_distinct_conflicts() -> None:
    evidence = (EvidenceReference(source_key="raw", quote="依赖云平台：是"),)
    with pytest.raises(ValidationError, match="supported fields require"):
        _annotation(PILOT_FIELDS[0], "supported", value="是")
    with pytest.raises(ValidationError, match="at least two distinct"):
        _annotation(
            PILOT_FIELDS[0],
            "conflicted",
            candidates=(
                ConflictCandidate(value="是", evidence=evidence),
                ConflictCandidate(value="是", evidence=evidence),
            ),
        )


def test_metrics_cover_value_grounding_missing_hallucination_and_conflict(tmp_path: Path) -> None:
    config = _config(tmp_path)
    fields = list(build_annotation_template(config).cases[0].fields)
    input_evidence = (EvidenceReference(source_key="raw", quote="系统依赖云平台：是"),)
    fields[0] = _annotation(fields[0].field_path, "supported", value="是", evidence=input_evidence)
    fields[1] = _annotation(fields[1].field_path, "absent_in_bundle")
    fields[2] = _annotation(
        fields[2].field_path,
        "conflicted",
        candidates=(
            ConflictCandidate(value="有且通过评审", evidence=input_evidence),
            ConflictCandidate(value="无", evidence=input_evidence),
        ),
    )
    gold = AnnotationDataset(cases=(CaseAnnotations(case_id="case_001", fields=tuple(fields)),))
    predictions = PredictionDataset(
        cases=(
            CasePredictions(
                case_id="case_001",
                fields=(
                    PredictionField(
                        field_path=fields[0].field_path,
                        status="supported",
                        value="是",
                        evidence=input_evidence,
                    ),
                    PredictionField(
                        field_path=fields[1].field_path,
                        status="supported",
                        value="编造值",
                    ),
                    PredictionField(field_path=fields[2].field_path, status="conflicted"),
                ),
            ),
        )
    )
    metrics = evaluate_predictions(config, gold, predictions)
    assert metrics.reviewed_field_count == 3
    assert metrics.value_exact_accuracy == 1.0
    assert metrics.grounding_exact_accuracy == 1.0
    assert metrics.missing_hallucination_rate == 1.0
    assert metrics.conflict_precision == 1.0
    assert metrics.conflict_recall == 1.0


def test_gold_and_predictions_cannot_cite_final_report(tmp_path: Path) -> None:
    config = _config(tmp_path)
    fields = list(build_annotation_template(config).cases[0].fields)
    fields[0] = _annotation(
        fields[0].field_path,
        "supported",
        value="是",
        evidence=(EvidenceReference(source_key="report", quote="答案泄漏"),),
    )
    gold = AnnotationDataset(cases=(CaseAnnotations(case_id="case_001", fields=tuple(fields)),))
    with pytest.raises(ValueError, match="references non-input sources"):
        evaluate_predictions(config, gold, PredictionDataset(cases=()))


def test_cli_consumes_config_json_and_writes_template(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    config = _config(tmp_path)
    config_path = tmp_path / "benchmark.json"
    output_path = tmp_path / "annotations.json"
    config_path.write_text(config.model_dump_json(indent=2), encoding="utf-8")
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "real-material-benchmark",
            "template",
            "--config",
            str(config_path),
            "--output",
            str(output_path),
        ],
    )

    main()

    payload = json.loads(output_path.read_text(encoding="utf-8"))
    assert payload["schema_version"] == "real-material-annotation/v1"
    assert payload["cases"][0]["case_id"] == "case_001"
    assert len(payload["cases"][0]["fields"]) == len(PILOT_FIELDS)
