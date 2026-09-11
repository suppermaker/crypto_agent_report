from __future__ import annotations

import argparse
import asyncio
import json
from pathlib import Path

from evals.real_material_benchmark import (
    PILOT_FIELDS,
    CasePredictions,
    EvidenceReference,
    PredictionDataset,
    PredictionField,
    load_config,
)
from crypto_agent_domain.report.capabilities.structured_info_extract_tool import (
    StructuredInfoExtractInput,
    StructuredInfoExtractToolClass,
)
from crypto_agent_domain.report.domain.document_elements import (
    locate_projected_range,
    parse_docx_elements,
    project_document_text,
)
from crypto_agent_domain.report.domain.material_extraction import FIELD_GROUPS, FieldGroup, TextSource, content_hash
from crypto_agent_domain.report.integrations import build_default_report_client_provider
from crypto_agent_domain.report.tools import ToolExecutionContext


def _pilot_groups() -> tuple[FieldGroup, ...]:
    selected = set(PILOT_FIELDS)
    return tuple(
        group.model_copy(update={"fields": tuple(field for field in group.fields if field.field_path in selected)})
        for group in FIELD_GROUPS
        if any(field.field_path in selected for field in group.fields)
    )


async def run_pilot(
    config_path: Path, output_root: Path, *, case_ids: set[str] | None = None
) -> PredictionDataset:
    config = load_config(config_path)
    provider = build_default_report_client_provider()
    cases: list[CasePredictions] = []
    for case in config.cases:
        if case_ids is not None and case.case_id not in case_ids:
            continue
        projections = {}
        sources = []
        for source in case.sources:
            if source.usage != "extraction_input":
                continue
            manifest = parse_docx_elements(source.path, source_id=f"{case.case_id}:{source.source_key}")
            projection = project_document_text(manifest)
            projections[source.source_key] = projection
            sources.append(
                TextSource(
                    source_id=manifest.source_id,
                    source_type="uploaded_file",
                    source_ref=source.source_key,
                    source_name=source.source_key,
                    content_hash=content_hash(projection.text),
                    content=projection.text,
                    revision=source.revision,
                    supersedes_source_id=(
                        f"{case.case_id}:{source.supersedes_source_key}"
                        if source.supersedes_source_key else None
                    ),
                )
            )
        result = await StructuredInfoExtractToolClass().execute(
            StructuredInfoExtractInput.model_validate({
                "sources": [source.model_dump(mode="json") for source in sources],
                "data_dir": str(output_root / "indexes" / case.case_id),
                "groups": [group.model_dump(mode="json") for group in _pilot_groups()],
            }),
            ToolExecutionContext(runtime=provider),
        )
        payload = result.data
        by_path = {claim.field_path: claim for claim in payload.claims}
        rejected_paths = {
            issue.field_path for issue in payload.issues
            if issue.field_path in PILOT_FIELDS and issue.stage in {"validation", "constraint"}
        }
        fields = []
        for field_path in PILOT_FIELDS:
            claim = by_path.get(field_path)
            if claim is None:
                fields.append(
                    PredictionField(
                        field_path=field_path,
                        status="rejected" if field_path in rejected_paths else "absent_in_bundle",
                    )
                )
                continue
            evidence = []
            for anchor in claim.anchors:
                source_key = anchor.source_name
                projection = projections.get(source_key)
                element_id = None
                if projection is not None:
                    spans = locate_projected_range(
                        projection, anchor.source_char_start, anchor.source_char_end
                    )
                    element_id = spans[0].element_id if len(spans) == 1 else None
                evidence.append(
                    EvidenceReference(source_key=source_key, quote=anchor.quote, element_id=element_id)
                )
            status = {
                "accepted": "supported",
                "conflicted": "conflicted",
                "constraint_violated": "ambiguous",
            }[claim.status]
            fields.append(
                PredictionField(
                    field_path=field_path,
                    status=status,
                    value=claim.value if claim.status == "accepted" else None,
                    evidence=tuple(evidence),
                )
            )
        case_output = output_root / f"{case.case_id}.extraction.json"
        case_output.parent.mkdir(parents=True, exist_ok=True)
        case_output.write_text(payload.model_dump_json(indent=2), encoding="utf-8")
        cases.append(CasePredictions(case_id=case.case_id, fields=tuple(fields)))
    return PredictionDataset(cases=tuple(cases))


def main() -> int:
    parser = argparse.ArgumentParser(description="Run the versioned real-material extraction pilot.")
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--output-root", type=Path, required=True)
    parser.add_argument("--case-id", action="append")
    args = parser.parse_args()
    predictions = asyncio.run(
        run_pilot(args.config, args.output_root, case_ids=set(args.case_id) if args.case_id else None)
    )
    output = args.output_root / "predictions.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(predictions.model_dump_json(indent=2), encoding="utf-8")
    print(json.dumps({"case_count": len(predictions.cases), "output": str(output)}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
