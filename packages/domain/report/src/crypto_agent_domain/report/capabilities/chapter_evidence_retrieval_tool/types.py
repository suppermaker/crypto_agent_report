from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from crypto_agent_domain.report.domain.report_retrieval import (
    ChapterEvidenceBundle,
    EvidenceRequirement,
    EvidenceVectorSource,
)


class ChapterEvidenceRequest(BaseModel):
    chapter_id: str
    chapter_title: str
    chapter_info: dict[str, object] = Field(default_factory=dict)
    requirements: list[EvidenceRequirement] = Field(default_factory=list)
    query_fingerprint: str


class ChapterEvidenceRetrievalInput(BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True)

    corpus_id: str
    chapters: list[ChapterEvidenceRequest] = Field(default_factory=list)
    sources: list[EvidenceVectorSource] = Field(default_factory=list)
    retrieval_mode: Literal["vector", "hybrid"] = "hybrid"
    use_reranker: bool = False


class ChapterEvidenceRetrievalOutput(BaseModel):
    bundles: dict[str, ChapterEvidenceBundle] = Field(default_factory=dict)
