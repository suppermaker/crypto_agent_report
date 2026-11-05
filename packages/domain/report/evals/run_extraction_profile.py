from __future__ import annotations

import argparse
import asyncio
import json
import time
from pathlib import Path

from evals.real_material_benchmark import (
    PILOT_FIELDS, CasePredictions, EvidenceReference, PredictionDataset, PredictionField, load_config,
)
from evals.run_real_material_pilot import _pilot_groups
from crypto_agent_domain.report.capabilities.structured_info_extract_tool import (
    StructuredInfoExtractInput, StructuredInfoExtractToolClass,
)
from crypto_agent_domain.report.capabilities.structured_info_extract_tool.types import ExtractionRuntimeConfig
from crypto_agent_domain.report.domain.document_elements import locate_projected_range, parse_docx_elements, project_document_text
from crypto_agent_domain.report.domain.material_extraction import TextSource, content_hash
from crypto_agent_domain.report.integrations import build_default_report_client_provider
from crypto_agent_domain.report.tools import ToolExecutionContext


def profile_config(profile: str) -> ExtractionRuntimeConfig:
    if profile == "production":
        return ExtractionRuntimeConfig()
    if profile == "top1":
        return ExtractionRuntimeConfig(
            dense_top_k=1,
            sparse_top_k=1,
            field_fused_top_k=1,
            group_context_token_budget=16_000,
        )
    raise ValueError(f"unknown profile: {profile}")


async def run(
    config_path: Path, output_root: Path, *, profile: str, case_ids: set[str] | None = None
) -> tuple[PredictionDataset, dict[str, object]]:
    benchmark = load_config(config_path)
    provider = build_default_report_client_provider()
    extraction_config = profile_config(profile)
    cases = []
    summaries = []
    started_all = time.perf_counter()
    for case in benchmark.cases:
        if case_ids is not None and case.case_id not in case_ids:
            continue
        case_started = time.perf_counter()
        projections = {}
        sources = []
        for source in case.sources:
            if source.usage != "extraction_input":
                continue
            manifest = parse_docx_elements(source.path, source_id=f"{case.case_id}:{source.source_key}")
            projection = project_document_text(manifest)
            projections[source.source_key] = projection
            sources.append(TextSource(
                source_id=manifest.source_id,
                source_type="uploaded_file",
                source_ref=source.source_key,
                source_name=source.source_key,
                content_hash=content_hash(projection.text),
                content=projection.text,
                revision=source.revision,
                supersedes_source_id=(
                    f"{case.case_id}:{source.supersedes_source_key}" if source.supersedes_source_key else None
                ),
            ))
        result = await StructuredInfoExtractToolClass().execute(
            StructuredInfoExtractInput.model_validate({
                "sources": [source.model_dump(mode="json") for source in sources],
                "data_dir": str(output_root / "indexes" / case.case_id),
                "groups": [group.model_dump(mode="json") for group in _pilot_groups()],
                "config": extraction_config.model_dump(mode="json"),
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
                fields.append(PredictionField(
                    field_path=field_path,
                    status="rejected" if field_path in rejected_paths else "absent_in_bundle",
                ))
                continue
            evidence = []
            for anchor in claim.anchors:
                source_key = anchor.source_name
                projection = projections.get(source_key)
                element_id = None
                if projection is not None:
                    spans = locate_projected_range(projection, anchor.source_char_start, anchor.source_char_end)
                    element_id = spans[0].element_id if len(spans) == 1 else None
                evidence.append(EvidenceReference(
                    source_key=source_key, quote=anchor.quote, element_id=element_id,
                ))
            status = {
                "accepted": "supported",
                "conflicted": "conflicted",
                "constraint_violated": "ambiguous",
            }[claim.status]
            fields.append(PredictionField(
                field_path=field_path,
                status=status,
                value=claim.value if claim.status == "accepted" else None,
                evidence=tuple(evidence),
            ))
        case_output = output_root / f"{case.case_id}.extraction.json"
        case_output.parent.mkdir(parents=True, exist_ok=True)
        case_output.write_text(payload.model_dump_json(indent=2), encoding="utf-8")
        cases.append(CasePredictions(case_id=case.case_id, fields=tuple(fields)))
        summaries.append({
            "case_id": case.case_id,
            "duration_seconds": time.perf_counter() - case_started,
            "source_count": payload.source_count,
            "segment_count": payload.segment_count,
            "model_call_count": payload.model_call_count,
            "candidate_claim_count": payload.candidate_claim_count,
            "validated_claim_count": payload.validated_claim_count,
            "accepted_mapped_claim_count": payload.accepted_mapped_claim_count,
            "conflicted_claim_count": payload.conflicted_claim_count,
            "failed_group_count": payload.failed_group_count,
            "issue_count": len(payload.issues),
        })
    total_duration = time.perf_counter() - started_all
    summary: dict[str, object] = {
        "profile": profile,
        "case_count": len(cases),
        "duration_seconds": total_duration,
        "average_case_duration_seconds": total_duration / len(cases),
        "model_call_count": sum(int(item["model_call_count"]) for item in summaries),
        "failed_group_count": sum(int(item["failed_group_count"]) for item in summaries),
        "issues": sum(int(item["issue_count"]) for item in summaries),
        "cases": summaries,
        "runtime_config": extraction_config.model_dump(mode="json"),
    }
    return PredictionDataset(cases=tuple(cases)), summary


def main() -> int:
    parser = argparse.ArgumentParser(description="Run extraction benchmark with a named retrieval profile")
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--output-root", type=Path, required=True)
    parser.add_argument("--profile", choices=("top1", "production"), required=True)
    parser.add_argument("--case-id", action="append")
    args = parser.parse_args()
    predictions, summary = asyncio.run(run(
        args.config,
        args.output_root,
        profile=args.profile,
        case_ids=set(args.case_id) if args.case_id else None,
    ))
    args.output_root.mkdir(parents=True, exist_ok=True)
    (args.output_root / "predictions.json").write_text(predictions.model_dump_json(indent=2), encoding="utf-8")
    (args.output_root / "run_summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    print(json.dumps({
        "profile": args.profile,
        "case_count": len(predictions.cases),
        "duration_seconds": summary["duration_seconds"],
        "model_call_count": summary["model_call_count"],
        "output_root": str(args.output_root),
    }, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
