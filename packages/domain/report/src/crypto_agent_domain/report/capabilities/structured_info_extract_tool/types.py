from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

from crypto_agent_domain.report.domain.material_extraction import (
    FIELD_DEFINITIONS,
    FieldGroup,
    LegacyProjection,
    ResolvedClaim,
    SegmentationConfig,
    TextSource,
    build_field_groups,
)
from crypto_agent_domain.report.domain.material_extraction.sparse import TOKENIZER_VERSION
from crypto_agent_domain.report.domain.material_extraction.quality import ExtractionQualityReport


class ExtractionRuntimeConfig(BaseModel):
    model_config = ConfigDict(extra="forbid")

    segmentation: SegmentationConfig = Field(default_factory=SegmentationConfig)
    dense_top_k: int = Field(default=12, ge=1, le=50)
    sparse_top_k: int = Field(default=12, ge=1, le=50)
    field_fused_top_k: int = Field(default=8, ge=1, le=30)
    group_context_token_budget: int = Field(default=16_000, ge=1)
    rrf_rank_constant: int = Field(default=60, ge=0)
    index_version: Literal["text-extraction-index/v2"] = "text-extraction-index/v2"
    sparse_tokenizer_version: Literal[TOKENIZER_VERSION] = TOKENIZER_VERSION
    schema_version: Literal["material-extraction-schema/v1"] = "material-extraction-schema/v1"
    prompt_version: Literal["material-group-extraction/v1"] = "material-group-extraction/v1"
    model_name: Literal["qwen3.7-max"] = "qwen3.7-max"
    embedding_model: Literal["text-embedding-v3"] = "text-embedding-v3"


class StructuredInfoIssue(BaseModel):
    """记录一次模型输出无法进入结构化结果的原因。"""

    model_config = ConfigDict(extra="forbid")

    stage: str
    group_id: str | None = None
    field_path: str | None = None
    message: str
    raw_preview: str = ""
    fatal: bool = True


class StructuredPromptSpec(BaseModel):
    """Published v1 prompt descriptor retained for import compatibility."""

    model_config = ConfigDict(extra="ignore")

    path: str = Field(min_length=1)
    prompt: str = Field(min_length=1)


class StructuredInfoExtractInput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    sources: tuple[TextSource, ...]
    data_dir: str = Field(min_length=1)
    groups: tuple[FieldGroup, ...] = Field(default_factory=build_field_groups)
    config: ExtractionRuntimeConfig = Field(default_factory=ExtractionRuntimeConfig)

    @model_validator(mode="after")
    def validate_actual_group_budget(self) -> "StructuredInfoExtractInput":
        if not self.groups:
            return self
        for group in self.groups:
            for field in group.fields:
                canonical = FIELD_DEFINITIONS.get(field.field_path)
                if canonical is None or field.model_dump(mode="json") != canonical.model_dump(mode="json"):
                    raise ValueError(
                        f"configured field definition must match the canonical schema: {field.field_path}"
                    )
        required = max(len(group.fields) for group in self.groups) * self.config.segmentation.max_tokens
        if self.config.group_context_token_budget < required:
            raise ValueError(
                "group_context_token_budget cannot cover one maximum-size segment for every field "
                f"in the configured groups ({required} tokens required)"
            )
        return self


class StructuredInfoExtractOutput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    extraction_corpus_id: str
    vector_ref: str
    pipeline_version: str = "text-extraction/v2"
    schema_version: str
    prompt_version: str
    model_name: str
    embedding_model: str
    sparse_tokenizer_version: str
    index_version: str
    segmentation_version: str
    segmentation_config: SegmentationConfig
    runtime_config: dict[str, Any] = Field(default_factory=dict)
    claims: tuple[ResolvedClaim, ...] = ()
    projection: LegacyProjection = Field(default_factory=LegacyProjection)
    issues: tuple[StructuredInfoIssue, ...] = ()
    source_count: int = Field(ge=0)
    segment_count: int = Field(ge=0)
    group_count: int = Field(ge=0)
    model_call_count: int = Field(ge=0)
    candidate_claim_count: int = Field(ge=0)
    validated_claim_count: int = Field(ge=0)
    accepted_claim_count: int = Field(ge=0)
    accepted_mapped_claim_count: int = Field(ge=0)
    conflicted_claim_count: int = Field(ge=0)
    failed_group_count: int = Field(ge=0)
    quality_report: ExtractionQualityReport


class ModelEvidenceQuote(BaseModel):
    model_config = ConfigDict(extra="forbid")

    segment_id: str = Field(min_length=1)
    quote: str = Field(min_length=1)
    entity_index: int | None = Field(default=None, ge=0)
    property_path: str | None = None


class ModelExtractedClaim(BaseModel):
    model_config = ConfigDict(extra="forbid")

    field_path: str = Field(min_length=1)
    value: Any
    evidence: tuple[ModelEvidenceQuote, ...]
    entity_id: str | None = None


class ModelFieldGroupExtraction(BaseModel):
    model_config = ConfigDict(extra="forbid")

    group_id: str = Field(min_length=1)
    claims: tuple[ModelExtractedClaim, ...] = ()
