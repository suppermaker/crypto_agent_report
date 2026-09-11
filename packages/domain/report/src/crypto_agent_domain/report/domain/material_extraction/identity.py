from __future__ import annotations

import hashlib
import json
from typing import Any

from .types import SegmentationConfig, TextSource


def canonical_json(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), default=str)


def content_hash(value: Any) -> str:
    return hashlib.sha256(canonical_json(value).encode("utf-8")).hexdigest()


def build_segment_id(
    *,
    source_id: str,
    source_content_hash: str,
    char_start: int,
    char_end: int,
    segmentation: SegmentationConfig,
) -> str:
    digest = content_hash(
        {
            "source_id": source_id,
            "source_content_hash": source_content_hash,
            "char_start": char_start,
            "char_end": char_end,
            "segmentation": segmentation.model_dump(mode="json"),
        }
    )
    return f"seg_{digest[:24]}"


def build_corpus_id(
    sources: list[TextSource] | tuple[TextSource, ...],
    *,
    segmentation: SegmentationConfig,
    index_version: str,
    embedding_model: str,
    sparse_tokenizer_version: str,
    schema_version: str,
) -> str:
    source_identity = sorted((item.source_id, item.content_hash, item.revision) for item in sources)
    digest = content_hash(
        {
            "sources": source_identity,
            "segmentation": segmentation.model_dump(mode="json"),
            "index_version": index_version,
            "embedding_model": embedding_model,
            "sparse_tokenizer_version": sparse_tokenizer_version,
            "schema_version": schema_version,
        }
    )
    return f"corpus_{digest[:24]}"


def build_claim_id(
    *, field_path: str, value: Any, anchors: list[dict[str, Any]], extractor_run_id: str, entity_id: str | None
) -> str:
    digest = content_hash(
        {
            "field_path": field_path,
            "value": value,
            "anchors": anchors,
            "extractor_run_id": extractor_run_id,
            "entity_id": entity_id,
        }
    )
    return f"claim_{digest[:24]}"
