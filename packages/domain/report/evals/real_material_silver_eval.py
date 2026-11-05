from __future__ import annotations

import argparse
import asyncio
import json
import time
from collections import defaultdict
from pathlib import Path
from typing import Any

from evals.real_material_benchmark import PILOT_FIELDS, PILOT_FIELDS_BY_KIND, PredictionDataset, load_config
from evals.run_extraction_profile import profile_config
from evals.run_real_material_pilot import _pilot_groups
from crypto_agent_domain.report.capabilities.structured_info_extract_tool import StructuredInfoExtractInput, StructuredInfoExtractToolClass
from crypto_agent_domain.report.capabilities.structured_info_extract_tool import tool as extraction_tool_module
from crypto_agent_domain.report.domain.document_elements import parse_docx_elements, project_document_text
from crypto_agent_domain.report.domain.material_extraction import TextSource, content_hash, segment_sources as canonical_segment_sources
from crypto_agent_domain.report.integrations import build_default_report_client_provider
from crypto_agent_domain.report.tools import ToolExecutionContext


def stable(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))

def deduplicating_segment_sources(sources: Any, config: Any = None) -> list[Any]:
    segments = canonical_segment_sources(sources, config)
    unique: dict[str, Any] = {}
    for segment in segments:
        unique.setdefault(segment.segment_id, segment)
    return list(unique.values())


async def extract_references(config_path: Path, output_root: Path) -> dict[str, object]:
    benchmark = load_config(config_path)
    extraction_tool_module.segment_sources = deduplicating_segment_sources
    provider = build_default_report_client_provider()
    cases = []
    started_all = time.perf_counter()
    for case in benchmark.cases:
        reference_sources = [source for source in case.sources if source.usage == "gold_reference"]
        if len(reference_sources) != 1:
            raise ValueError(f"case {case.case_id} must have exactly one gold_reference")
        source = reference_sources[0]
        started = time.perf_counter()
        manifest = parse_docx_elements(source.path, source_id=f"{case.case_id}:final_report_reference")
        projection = project_document_text(manifest)
        text_source = TextSource(
            source_id=manifest.source_id,
            source_type="uploaded_file",
            source_ref="final_report_reference",
            source_name="final_report_reference",
            content_hash=content_hash(projection.text),
            content=projection.text,
        )
        raw_segment_count = len(canonical_segment_sources((text_source,)))
        deduplicated_segment_count = len(deduplicating_segment_sources((text_source,)))
        result = await StructuredInfoExtractToolClass().execute(
            StructuredInfoExtractInput.model_validate({
                "sources": [text_source.model_dump(mode="json")],
                "data_dir": str(output_root / "indexes" / case.case_id),
                "groups": [group.model_dump(mode="json") for group in _pilot_groups()],
                "config": profile_config("production").model_dump(mode="json"),
            }),
            ToolExecutionContext(runtime=provider),
        )
        payload = result.data
        fields = []
        for claim in payload.claims:
            if claim.field_path not in PILOT_FIELDS:
                continue
            fields.append({
                "field_path": claim.field_path,
                "status": claim.status,
                "value": claim.value if claim.status == "accepted" else None,
                "evidence_quotes": [anchor.quote for anchor in claim.anchors],
            })
        cases.append({
            "case_id": case.case_id,
            "duration_seconds": time.perf_counter() - started,
            "segment_count": payload.segment_count,
            "raw_segment_count": raw_segment_count,
            "deduplicated_segment_count": deduplicated_segment_count,
            "duplicate_segment_instances_removed": raw_segment_count - deduplicated_segment_count,
            "model_call_count": payload.model_call_count,
            "failed_group_count": payload.failed_group_count,
            "issue_count": len(payload.issues),
            "fields": fields,
        })
    return {
        "schema_version": "real-material-silver-reference/v1",
        "description": "Values extracted from final reports in an isolated reference-only run; not manual gold.",
        "case_count": len(cases),
        "duration_seconds": time.perf_counter() - started_all,
        "cases": cases,
    }


def compare(references: dict[str, object], predictions_path: Path) -> dict[str, object]:
    predictions = PredictionDataset.model_validate_json(predictions_path.read_text(encoding="utf-8"))
    prediction_cases = {case.case_id: case for case in predictions.cases}
    totals = defaultdict(int)
    by_kind: dict[str, dict[str, int]] = defaultdict(lambda: defaultdict(int))
    rows = []
    kind_by_field = {field: kind for kind, fields in PILOT_FIELDS_BY_KIND.items() for field in fields}
    for reference_case in references["cases"]:
        case_id = str(reference_case["case_id"])
        predicted = {field.field_path: field for field in prediction_cases.get(case_id, ()).fields} if case_id in prediction_cases else {}
        case_counts = defaultdict(int)
        for reference in reference_case["fields"]:
            if reference["status"] != "accepted":
                continue
            field_path = str(reference["field_path"])
            kind = kind_by_field[field_path]
            totals["reference_supported"] += 1
            by_kind[kind]["reference_supported"] += 1
            case_counts["reference_supported"] += 1
            item = predicted.get(field_path)
            if item is None or item.status != "supported":
                continue
            totals["prediction_supported"] += 1
            by_kind[kind]["prediction_supported"] += 1
            case_counts["prediction_supported"] += 1
            if item.evidence:
                totals["prediction_with_validated_evidence"] += 1
                by_kind[kind]["prediction_with_validated_evidence"] += 1
            if stable(item.value) == stable(reference["value"]):
                totals["exact_agreement"] += 1
                by_kind[kind]["exact_agreement"] += 1
                case_counts["exact_agreement"] += 1
        rows.append({"case_id": case_id, **case_counts})
    reference_count = totals["reference_supported"]
    supported_count = totals["prediction_supported"]
    return {
        "schema_version": "real-material-silver-agreement/v1",
        "warning": "Reference values are model-extracted from final reports and are silver labels, not manual gold.",
        "prediction_file": str(predictions_path),
        "reference_supported_count": reference_count,
        "prediction_supported_count": supported_count,
        "coverage_against_reference": supported_count / reference_count if reference_count else 0.0,
        "exact_agreement_count": totals["exact_agreement"],
        "exact_agreement_against_reference": totals["exact_agreement"] / reference_count if reference_count else 0.0,
        "exact_agreement_given_predicted": totals["exact_agreement"] / supported_count if supported_count else 0.0,
        "prediction_with_validated_evidence_count": totals["prediction_with_validated_evidence"],
        "by_kind": {kind: dict(values) for kind, values in sorted(by_kind.items())},
        "cases": rows,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Extract isolated final-report silver references and compare predictions")
    sub = parser.add_subparsers(dest="command", required=True)
    extract = sub.add_parser("extract")
    extract.add_argument("--config", type=Path, required=True)
    extract.add_argument("--output-root", type=Path, required=True)
    compare_parser = sub.add_parser("compare")
    compare_parser.add_argument("--references", type=Path, required=True)
    compare_parser.add_argument("--predictions", type=Path, required=True)
    compare_parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.command == "extract":
        result = asyncio.run(extract_references(args.config, args.output_root))
        args.output_root.mkdir(parents=True, exist_ok=True)
        output = args.output_root / "silver_references.json"
    else:
        references = json.loads(args.references.read_text(encoding="utf-8"))
        result = compare(references, args.predictions)
        output = args.output
        output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"output": str(output), "command": args.command}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
