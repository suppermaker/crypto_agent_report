import pytest

from crypto_agent_domain.report.domain.material_extraction import (
    exact_field_metrics,
    grouped_model_call_reduction,
    legacy_model_call_count,
    retrieval_recall_at_k,
)


def test_exact_field_metrics_measure_missing_and_unsupported_values() -> None:
    metrics = exact_field_metrics(
        {"系统名称": "系统A", "部署环境": "生产"},
        {"系统名称": "系统A", "fake": "unsupported"},
    )
    assert metrics.true_positive == 1
    assert metrics.false_positive == 1
    assert metrics.false_negative == 1
    assert metrics.f1 == pytest.approx(0.5)


def test_retrieval_recall_at_k_uses_manifest_segment_truth() -> None:
    assert retrieval_recall_at_k(
        {"q1": ["noise", "relevant"], "q2": ["relevant-2"]},
        {"q1": {"relevant"}, "q2": {"relevant-2"}},
        k=2,
    ) == 1.0


def test_grouped_pipeline_reduces_default_one_chunk_calls_by_over_90_percent() -> None:
    legacy = legacy_model_call_count(chunk_count=1)
    assert legacy == 330
    assert grouped_model_call_reduction(legacy_calls=legacy, group_calls=24) > 0.9
