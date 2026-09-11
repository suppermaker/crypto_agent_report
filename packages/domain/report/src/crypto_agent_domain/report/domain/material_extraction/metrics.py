from __future__ import annotations

from dataclasses import dataclass
from typing import AbstractSet, Mapping, Sequence


@dataclass(frozen=True, slots=True)
class ExtractionMetrics:
    precision: float
    recall: float
    f1: float
    true_positive: int
    false_positive: int
    false_negative: int


def exact_field_metrics(expected: Mapping[str, object], actual: Mapping[str, object]) -> ExtractionMetrics:
    expected_pairs = {(path, _stable_value(value)) for path, value in expected.items()}
    actual_pairs = {(path, _stable_value(value)) for path, value in actual.items()}
    true_positive = len(expected_pairs & actual_pairs)
    false_positive = len(actual_pairs - expected_pairs)
    false_negative = len(expected_pairs - actual_pairs)
    precision = _ratio(true_positive, true_positive + false_positive)
    recall = _ratio(true_positive, true_positive + false_negative)
    f1 = _ratio(2 * precision * recall, precision + recall)
    return ExtractionMetrics(precision, recall, f1, true_positive, false_positive, false_negative)


def retrieval_recall_at_k(
    rankings: Mapping[str, Sequence[str]],
    relevant: Mapping[str, AbstractSet[str]],
    *,
    k: int,
) -> float:
    if k <= 0:
        raise ValueError("retrieval metric k must be positive")
    if set(rankings) != set(relevant):
        raise ValueError("retrieval rankings and relevance judgments must contain the same query IDs")
    recalls: list[float] = []
    for query_id in sorted(relevant):
        expected = set(relevant[query_id])
        if not expected:
            raise ValueError(f"query has no relevant segments: {query_id}")
        recalls.append(len(set(rankings[query_id][:k]) & expected) / len(expected))
    return sum(recalls) / len(recalls) if recalls else 0.0


def legacy_model_call_count(*, chunk_count: int, field_count: int = 165, prompts_per_call: int = 1) -> int:
    if chunk_count < 1 or field_count < 1 or prompts_per_call < 1:
        raise ValueError("legacy call-count inputs must be positive")
    prompt_groups = (field_count + prompts_per_call - 1) // prompts_per_call
    return (chunk_count + 1) * prompt_groups


def grouped_model_call_reduction(*, legacy_calls: int, group_calls: int) -> float:
    if legacy_calls <= 0 or group_calls < 0 or group_calls > legacy_calls:
        raise ValueError("model call counts are inconsistent")
    return 1 - group_calls / legacy_calls


def _ratio(numerator: float, denominator: float) -> float:
    return numerator / denominator if denominator else 0.0


def _stable_value(value: object) -> str:
    import json

    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
