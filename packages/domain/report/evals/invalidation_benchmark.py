from __future__ import annotations

import argparse
import itertools
import json
import math
from pathlib import Path
from types import SimpleNamespace

from crypto_agent_domain.report.domain.report_schema import CHAPTER_SCHEMAS, REPORT_STRUCTURE
from crypto_agent_domain.report.workflows.report_lifecycle.services.invalidation import compute_impacted_chapters


def percentile(values: list[int], probability: float) -> int:
    ordered = sorted(values)
    return ordered[max(0, math.ceil(len(ordered) * probability) - 1)]


def summarize(values: list[int], total: int) -> dict[str, float | int]:
    return {
        "scenario_count": len(values),
        "average_impacted_chapters": sum(values) / len(values),
        "median_impacted_chapters": percentile(values, 0.5),
        "p95_impacted_chapters": percentile(values, 0.95),
        "minimum_impacted_chapters": min(values),
        "maximum_impacted_chapters": max(values),
        "average_chapter_rewrite_reduction": 1.0 - (sum(values) / len(values) / total),
    }


def evaluate() -> dict[str, object]:
    chapter_ids = [str(item["id"]) for item in REPORT_STRUCTURE]
    dependency_map = {
        chapter_id: list(CHAPTER_SCHEMAS[chapter_id].dep_chapters or []) for chapter_id in chapter_ids
    }
    section_index = {
        chapter_id: SimpleNamespace(evidence_ids=[f"evidence:{chapter_id}"]) for chapter_id in chapter_ids
    }
    evidence_chapters = [
        chapter_id for chapter_id in chapter_ids if CHAPTER_SCHEMAS[chapter_id].evidence_requirements
    ]

    def impacted(direct: tuple[str, ...]) -> int:
        records = [SimpleNamespace(
            memory_id=f"memory:{chapter_id}", chapter_ids=[chapter_id], evidence_ids=[]
        ) for chapter_id in direct]
        return len(compute_impacted_chapters(
            stale_records=records,
            section_index=section_index,
            dependency_map=dependency_map,
        ))

    singles = [impacted((chapter_id,)) for chapter_id in evidence_chapters]
    pairs = [impacted(pair) for pair in itertools.combinations(evidence_chapters, 2)]
    triples = [impacted(triple) for triple in itertools.combinations(evidence_chapters, 3)]
    single_details = sorted(
        ({"chapter_id": chapter_id, "impacted_chapters": impacted((chapter_id,))}
         for chapter_id in evidence_chapters),
        key=lambda item: (-item["impacted_chapters"], item["chapter_id"]),
    )
    return {
        "dataset": "production-report-dependency-graph/v1",
        "method": "Exact reverse-dependency closure using compute_impacted_chapters",
        "warning": "Savings use chapter count as a proxy; they are not measured token or latency savings.",
        "chapter_count": len(chapter_ids),
        "dependency_edge_count": sum(len(items) for items in dependency_map.values()),
        "evidence_chapter_count": len(evidence_chapters),
        "whole_report_rewrite_chapters": len(chapter_ids),
        "single_stale_chapter": summarize(singles, len(chapter_ids)),
        "two_stale_chapters": summarize(pairs, len(chapter_ids)),
        "three_stale_chapters": summarize(triples, len(chapter_ids)),
        "highest_fanout_single_chapters": single_details[:10],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Benchmark report invalidation closure on the production DAG")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    result = evaluate()
    rendered = json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered + "\n", encoding="utf-8")
    print(rendered)


if __name__ == "__main__":
    main()
