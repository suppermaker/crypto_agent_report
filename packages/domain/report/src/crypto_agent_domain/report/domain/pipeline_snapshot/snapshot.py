from __future__ import annotations

from typing import Any, Iterable, Mapping

from crypto_agent_domain.report.domain.material_extraction import TextSource, content_hash

from .types import PipelineSnapshot, PipelineSnapshotDiff, SourceSnapshot


def build_pipeline_snapshot(
    *,
    sources: Iterable[TextSource],
    pipeline_version: str,
    schema_version: str,
    prompt_version: str,
    model_name: str,
    embedding_model: str,
    sparse_tokenizer_version: str,
    index_version: str,
    segmentation_version: str,
    segmentation_config: Mapping[str, Any],
    retrieval_config: Mapping[str, Any],
    extraction_config: Mapping[str, Any],
) -> PipelineSnapshot:
    source_snapshots = tuple(
        sorted(
            (
                SourceSnapshot(
                    source_id=source.source_id,
                    source_ref=source.source_ref,
                    content_hash=source.content_hash,
                    revision=source.revision,
                    supersedes_source_id=source.supersedes_source_id,
                )
                for source in sources
            ),
            key=lambda item: (item.source_id, item.content_hash),
        )
    )
    identity = {
        "sources": [item.model_dump(mode="json") for item in source_snapshots],
        "pipeline_version": pipeline_version,
        "schema_version": schema_version,
        "prompt_version": prompt_version,
        "model_name": model_name,
        "embedding_model": embedding_model,
        "sparse_tokenizer_version": sparse_tokenizer_version,
        "index_version": index_version,
        "segmentation_version": segmentation_version,
        "segmentation_config": dict(segmentation_config),
        "retrieval_config": dict(retrieval_config),
        "extraction_config": dict(extraction_config),
    }
    return PipelineSnapshot(fingerprint=f"pipeline_{content_hash(identity)[:24]}", **identity)


def verify_pipeline_snapshot(snapshot: PipelineSnapshot, sources: Iterable[TextSource]) -> None:
    actual = {
        source.source_id: (source.content_hash, source.revision, source.supersedes_source_id)
        for source in sources
    }
    expected = {
        source.source_id: (source.content_hash, source.revision, source.supersedes_source_id)
        for source in snapshot.sources
    }
    if actual != expected:
        raise ValueError("pipeline replay sources do not match the recorded snapshot")


def compare_pipeline_snapshots(
    before: PipelineSnapshot, after: PipelineSnapshot
) -> PipelineSnapshotDiff:
    before_sources = {item.source_id: item for item in before.sources}
    after_sources = {item.source_id: item for item in after.sources}
    source_changes = []
    for source_id in sorted(set(before_sources) | set(after_sources)):
        left = before_sources.get(source_id)
        right = after_sources.get(source_id)
        if left != right:
            source_changes.append(source_id)

    ignored = {"fingerprint", "sources"}
    left_payload = before.model_dump(mode="python")
    right_payload = after.model_dump(mode="python")
    configuration_changes = {
        key: (left_payload.get(key), right_payload.get(key))
        for key in sorted((set(left_payload) | set(right_payload)) - ignored)
        if left_payload.get(key) != right_payload.get(key)
    }
    return PipelineSnapshotDiff(
        identical=not source_changes and not configuration_changes,
        source_changes=tuple(source_changes),
        configuration_changes=configuration_changes,
    )
