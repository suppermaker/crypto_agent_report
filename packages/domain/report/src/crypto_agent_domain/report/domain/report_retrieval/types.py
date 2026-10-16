from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


class EvidenceRequirement(BaseModel):
    requirement_id: str
    description: str
    required: bool = False
    retrieval_limit: int = Field(default=6, ge=1, le=20)
    output_limit: int = Field(default=3, ge=1, le=10)
    min_relevance_score: float = Field(default=0.5, ge=0.0, le=1.0)


class EvidenceVectorSource(BaseModel):
    evidence_id: str
    source_id: str
    source_ref: str
    source_name: str | None = None
    vector_ref: str
    corpus_id: str | None = None


class RetrievedEvidenceChunk(BaseModel):
    chunk_id: str
    requirement_id: str
    evidence_id: str
    source_ref: str
    source_name: str | None = None
    text: str
    vector_score: float
    sparse_score: float | None = None
    fused_score: float | None = None
    rerank_score: float | None = None
    chunk_index: int | None = None
    segment_id: str | None = None
    source_char_start: int | None = None
    source_char_end: int | None = None


class RequirementEvidenceResult(BaseModel):
    requirement_id: str
    required: bool
    status: Literal["satisfied", "not_found"]
    chunks: list[RetrievedEvidenceChunk] = Field(default_factory=list)


class ChapterEvidenceBundle(BaseModel):
    chapter_id: str
    corpus_id: str
    query_fingerprint: str = ""
    requirements: list[RequirementEvidenceResult] = Field(default_factory=list)
    evidence_ids: list[str] = Field(default_factory=list)
    missing_required_requirements: list[str] = Field(default_factory=list)
