from __future__ import annotations

import json
import re
from dataclasses import dataclass

from crypto_agent_domain.report.domain.material_extraction import (
    BM25Index,
    EvidenceQuote,
    ExtractedClaim,
    FIELD_DEFINITIONS,
    TextSource,
    build_field_groups,
    content_hash,
    exact_field_metrics,
    fuse_dense_and_sparse,
    grouped_model_call_reduction,
    legacy_model_call_count,
    merge_claims,
    project_legacy,
    retrieval_recall_at_k,
    segment_sources,
    validate_extracted_claim,
)


@dataclass(frozen=True, slots=True)
class SyntheticCase:
    case_id: str
    certificate_number: str
    sources: tuple[TextSource, ...]
    relevant_source_id: str


def _source(case_id: str, ordinal: int, content: str) -> TextSource:
    digest = content_hash(content)
    return TextSource(
        source_id=f"synthetic:{case_id}:{ordinal}:{digest[:12]}",
        source_type="uploaded_file",
        source_ref=f"{case_id}-{ordinal}",
        source_name=f"{case_id}-{ordinal}.txt",
        content_hash=digest,
        content=content,
    )


def generate_cases(count: int = 30) -> list[SyntheticCase]:
    if count < 1:
        raise ValueError("synthetic case count must be positive")
    cases: list[SyntheticCase] = []
    for index in range(count):
        case_id = f"case-{index:03d}"
        certificate = f"GM2026-{index:05d}"
        relevant_ordinal = (index * 7 + 3) % 16
        relevant = _source(
            case_id,
            relevant_ordinal,
            f"密码产品已经取得商用密码产品认证证书，备案证明编号为{certificate}。",
        )
        distractors = tuple(
            _source(
                case_id,
                ordinal,
                f"无关材料{ordinal}：系统运行记录编号为NOISE-{index:03d}-{ordinal:02d}。",
            )
            for ordinal in range(16)
            if ordinal != relevant_ordinal
        )
        sources = tuple(sorted((relevant, *distractors), key=lambda source: source.content_hash))
        cases.append(SyntheticCase(case_id, certificate, sources, relevant.source_id))
    return cases


def evaluate(count: int = 30) -> dict[str, object]:
    field_path = "核心信息表-bFilingCertNo"
    query = "\n".join(FIELD_DEFINITIONS[field_path].retrieval_queries)
    rankings: dict[str, list[str]] = {}
    relevant: dict[str, set[str]] = {}
    expected_fields: dict[str, object] = {}
    actual_fields: dict[str, object] = {}
    total_segments = 0

    for case in generate_cases(count):
        segments = segment_sources(case.sources)
        total_segments += len(segments)
        sparse = BM25Index([(segment.segment_id, segment.text) for segment in segments]).search(
            query, limit=10
        )
        dense_ranking = [
            segment.segment_id
            for segment in sorted(segments, key=lambda item: content_hash(item.text))
        ]
        fused = fuse_dense_and_sparse(
            dense_ranking=dense_ranking,
            sparse_ranking=[item.document_id for item in sparse],
            limit=10,
        )
        rankings[case.case_id] = [item.segment_id for item in fused]
        relevant[case.case_id] = {
            segment.segment_id for segment in segments if segment.source_id == case.relevant_source_id
        }
        metric_key = f"{case.case_id}:{field_path}"
        expected_fields[metric_key] = case.certificate_number
        segments_by_id = {segment.segment_id: segment for segment in segments}
        predicted_claims = []
        for candidate in fused:
            segment = segments_by_id[candidate.segment_id]
            for match in re.finditer(r"GM\d{4}-\d{5}", segment.text):
                predicted_claims.append(
                    validate_extracted_claim(
                        ExtractedClaim(
                            field_path=field_path,
                            value=match.group(0),
                            evidence=(
                                EvidenceQuote(segment_id=segment.segment_id, quote=match.group(0)),
                            ),
                        ),
                        segments=segments_by_id,
                        extractor_run_id=f"synthetic:{case.case_id}",
                    )
                )
        projected = project_legacy(merge_claims(predicted_claims))
        if field_path in projected.merged_info:
            actual_fields[metric_key] = projected.merged_info[field_path]

    metrics = exact_field_metrics(expected_fields, actual_fields)
    group_calls = len(build_field_groups())
    legacy_calls = legacy_model_call_count(chunk_count=1)
    return {
        "case_count": count,
        "segment_count": total_segments,
        "schema_query_rrf_recall_at_10": retrieval_recall_at_k(rankings, relevant, k=10),
        "validated_projection_precision": metrics.precision,
        "validated_projection_recall": metrics.recall,
        "validated_projection_f1": metrics.f1,
        "legacy_model_calls_one_chunk": legacy_calls,
        "configured_group_model_calls": group_calls,
        "model_call_reduction": grouped_model_call_reduction(
            legacy_calls=legacy_calls,
            group_calls=group_calls,
        ),
    }


def main() -> None:
    print(json.dumps(evaluate(), ensure_ascii=False, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
