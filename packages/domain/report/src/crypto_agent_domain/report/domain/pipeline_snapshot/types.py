from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field


class SourceSnapshot(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    source_id: str = Field(min_length=1)
    source_ref: str = Field(min_length=1)
    content_hash: str = Field(min_length=1)
    revision: str | None = None
    supersedes_source_id: str | None = None


class PipelineSnapshot(BaseModel):
    """Immutable identity of the inputs and algorithms that produced a material revision."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    snapshot_version: Literal["report-pipeline-snapshot/v1"] = "report-pipeline-snapshot/v1"
    fingerprint: str = Field(min_length=1)
    sources: tuple[SourceSnapshot, ...]
    pipeline_version: str = Field(min_length=1)
    schema_version: str = Field(min_length=1)
    prompt_version: str = Field(min_length=1)
    model_name: str = Field(min_length=1)
    embedding_model: str = Field(min_length=1)
    sparse_tokenizer_version: str = Field(min_length=1)
    index_version: str = Field(min_length=1)
    segmentation_version: str = Field(min_length=1)
    segmentation_config: dict[str, Any]
    retrieval_config: dict[str, Any]
    extraction_config: dict[str, Any]


class PipelineSnapshotDiff(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    identical: bool
    source_changes: tuple[str, ...] = ()
    configuration_changes: dict[str, tuple[Any, Any]] = Field(default_factory=dict)
