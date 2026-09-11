import pytest

from crypto_agent_domain.report.domain.material_extraction import TextSource, content_hash
from crypto_agent_domain.report.domain.pipeline_snapshot import (
    build_pipeline_snapshot,
    compare_pipeline_snapshots,
    verify_pipeline_snapshot,
)


def _source(text: str) -> TextSource:
    return TextSource(
        source_id="source-a",
        source_type="uploaded_file",
        source_ref="file-a",
        source_name="a.docx",
        content_hash=content_hash(text),
        content=text,
    )


def _snapshot(source: TextSource, *, dense_top_k: int = 12):
    return build_pipeline_snapshot(
        sources=[source],
        pipeline_version="text-extraction/v2",
        schema_version="material-extraction-schema/v1",
        prompt_version="material-group-extraction/v1",
        model_name="qwen3.7-max",
        embedding_model="text-embedding-v3",
        sparse_tokenizer_version="unicode-word-bigram/v1",
        index_version="text-extraction-index/v2",
        segmentation_version="text-segmentation/v1",
        segmentation_config={"target_tokens": 600, "max_tokens": 800, "overlap_tokens": 80},
        retrieval_config={"dense_top_k": dense_top_k, "sparse_top_k": 12, "rrf_rank_constant": 60},
        extraction_config={"field_fused_top_k": 8, "group_context_token_budget": 16000},
    )


def test_pipeline_snapshot_is_deterministic_and_verifies_sources() -> None:
    source = _source("system material")
    first = _snapshot(source)
    second = _snapshot(source)

    assert first == second
    assert first.fingerprint.startswith("pipeline_")
    verify_pipeline_snapshot(first, [source])


def test_pipeline_snapshot_rejects_changed_replay_source() -> None:
    with pytest.raises(ValueError, match="do not match"):
        verify_pipeline_snapshot(_snapshot(_source("before")), [_source("after")])


def test_pipeline_snapshot_diff_reports_algorithm_change() -> None:
    before = _snapshot(_source("same"), dense_top_k=12)
    after = _snapshot(_source("same"), dense_top_k=20)

    diff = compare_pipeline_snapshots(before, after)
    assert diff.identical is False
    assert diff.source_changes == ()
    assert "retrieval_config" in diff.configuration_changes
