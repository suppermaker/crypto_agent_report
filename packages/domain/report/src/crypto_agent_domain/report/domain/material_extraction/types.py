from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator


class TextSource(BaseModel):
    model_config = ConfigDict(extra="forbid")

    source_id: str = Field(min_length=1)
    source_type: Literal["uploaded_file", "user_message"]
    source_ref: str = Field(min_length=1)
    source_name: str = Field(min_length=1)
    content_hash: str = Field(min_length=1)
    content: str
    revision: str | None = None
    supersedes_source_id: str | None = None


class TextSegment(BaseModel):
    model_config = ConfigDict(extra="forbid")

    segment_id: str = Field(min_length=1)
    source_id: str = Field(min_length=1)
    source_name: str = Field(min_length=1)
    ordinal: int = Field(ge=0)
    char_start: int = Field(ge=0)
    char_end: int = Field(ge=0)
    text: str = Field(min_length=1)
    token_count: int = Field(ge=1)
    content_hash: str = Field(min_length=1)
    retrieval_text: str | None = None
    chapter_path: tuple[str, ...] = ()
    section_title: str | None = None
    segment_kind: Literal["window", "section"] = "window"

    @model_validator(mode="after")
    def validate_offsets(self) -> "TextSegment":
        if self.char_end <= self.char_start:
            raise ValueError("char_end must be greater than char_start")
        if len(self.text) != self.char_end - self.char_start:
            raise ValueError("text length must equal the source character range")
        if self.retrieval_text is None:
            self.retrieval_text = self.text
        elif not self.retrieval_text.strip():
            raise ValueError("retrieval_text must not be empty")
        return self


class SegmentationConfig(BaseModel):
    model_config = ConfigDict(extra="forbid")

    target_tokens: int = Field(default=600, ge=1)
    max_tokens: int = Field(default=800, ge=1)
    overlap_tokens: int = Field(default=80, ge=0)
    version: str = Field(default="text-segmentation/v2", min_length=1)

    @model_validator(mode="after")
    def validate_window(self) -> "SegmentationConfig":
        if self.target_tokens > self.max_tokens:
            raise ValueError("target_tokens must not exceed max_tokens")
        if self.overlap_tokens >= self.target_tokens:
            raise ValueError("overlap_tokens must be less than target_tokens")
        return self


class FieldDefinition(BaseModel):
    model_config = ConfigDict(extra="forbid")

    field_path: str = Field(min_length=1)
    legacy_section: str
    legacy_key: str = Field(min_length=1)
    group_id: str = Field(min_length=1)
    description: str
    value_schema: dict[str, Any]
    cardinality: Literal["one", "many", "entity_property_many"]
    constraints: tuple[dict[str, Any], ...] = ()
    retrieval_queries: tuple[str, ...] = Field(min_length=1)
    entity_identity_fields: tuple[str, ...] = ()

    @model_validator(mode="after")
    def validate_retrieval_queries(self) -> "FieldDefinition":
        if any(not query.strip() for query in self.retrieval_queries):
            raise ValueError("retrieval queries must contain searchable text")
        return self


class FieldGroup(BaseModel):
    model_config = ConfigDict(extra="forbid")

    group_id: str = Field(min_length=1)
    title: str = Field(min_length=1)
    fields: tuple[FieldDefinition, ...] = Field(min_length=1)


class EvidenceQuote(BaseModel):
    model_config = ConfigDict(extra="forbid")

    segment_id: str = Field(min_length=1)
    quote: str = Field(min_length=1)
    entity_index: int | None = Field(default=None, ge=0)
    property_path: str | None = None


class TextEvidenceAnchor(BaseModel):
    model_config = ConfigDict(extra="forbid")

    source_id: str = Field(min_length=1)
    source_name: str = Field(min_length=1)
    segment_id: str = Field(min_length=1)
    quote: str = Field(min_length=1)
    segment_char_start: int = Field(ge=0)
    segment_char_end: int = Field(ge=0)
    source_char_start: int = Field(ge=0)
    source_char_end: int = Field(ge=0)
    entity_index: int | None = Field(default=None, ge=0)
    property_path: str | None = None


class ExtractedClaim(BaseModel):
    model_config = ConfigDict(extra="forbid")

    field_path: str = Field(min_length=1)
    value: Any
    evidence: tuple[EvidenceQuote, ...] = ()
    entity_id: str | None = None


class FieldClaim(BaseModel):
    model_config = ConfigDict(extra="forbid")

    claim_id: str = Field(min_length=1)
    field_path: str = Field(min_length=1)
    value: Any
    anchors: tuple[TextEvidenceAnchor, ...] = Field(min_length=1)
    entity_id: str | None = None
    extractor_run_id: str = Field(min_length=1)
    validation_status: Literal["accepted", "rejected"] = "accepted"


class ResolvedClaim(BaseModel):
    model_config = ConfigDict(extra="forbid")

    field_path: str = Field(min_length=1)
    entity_id: str | None = None
    status: Literal["accepted", "conflicted", "constraint_violated"]
    value: Any | None = None
    candidate_claim_ids: tuple[str, ...]
    candidate_claims: tuple[FieldClaim, ...] = ()
    anchors: tuple[TextEvidenceAnchor, ...]
    resolution_reason: str = Field(min_length=1)


class ConstraintViolation(BaseModel):
    model_config = ConfigDict(extra="forbid")

    field_path: str = Field(min_length=1)
    dependency_field_path: str = Field(min_length=1)
    kind: str = Field(min_length=1)
    message: str = Field(min_length=1)


class ExtractionIssue(BaseModel):
    model_config = ConfigDict(extra="forbid")

    code: str = Field(min_length=1)
    message: str = Field(min_length=1)
    field_path: str | None = None
    segment_id: str | None = None


class LegacyProjection(BaseModel):
    model_config = ConfigDict(extra="forbid")

    merged_info: dict[str, Any] = Field(default_factory=dict)
    core_info: dict[str, Any] = Field(default_factory=dict)
    key_info: dict[str, Any] = Field(default_factory=dict)
    system_key_info_chapter2: dict[str, dict[str, Any]] = Field(default_factory=dict)


class StructuredExtractionSnapshotV2(BaseModel):
    model_config = ConfigDict(extra="forbid")

    snapshot_id: str = Field(min_length=1)
    pipeline_version: Literal["text-extraction/v2"] = "text-extraction/v2"
    corpus_id: str = Field(min_length=1)
    source_ids: tuple[str, ...]
    schema_version: str = Field(min_length=1)
    prompt_version: str = Field(min_length=1)
    model_name: str = Field(min_length=1)
    embedding_model: str = Field(min_length=1)
    sparse_tokenizer_version: str = Field(min_length=1)
    index_version: str = Field(min_length=1)
    segmentation_version: str = Field(min_length=1)
    segmentation_config: SegmentationConfig
    retrieval_config: dict[str, Any] = Field(default_factory=dict)
    extraction_config: dict[str, Any] = Field(default_factory=dict)
    claims: tuple[ResolvedClaim, ...] = ()
    issues: tuple[ExtractionIssue, ...] = ()
    candidate_claim_count: int = Field(ge=0)
    validated_claim_count: int = Field(ge=0)
    accepted_claim_count: int = Field(ge=0)
    accepted_mapped_claim_count: int = Field(ge=0)
    core_info: dict[str, Any] = Field(default_factory=dict)
    key_info: dict[str, Any] = Field(default_factory=dict)
    system_key_info_chapter2: dict[str, dict[str, Any]] = Field(default_factory=dict)
    content_hash: str = Field(min_length=1)
