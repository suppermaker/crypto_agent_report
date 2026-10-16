from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field


class MemoryReadInput(BaseModel):
    memory_id: str = Field(min_length=1)


class MemorySearchInput(BaseModel):
    query: str = Field(min_length=1)
    limit: int = Field(default=8, ge=1, le=50)


class MemoryWriteInput(BaseModel):
    memory_id: str = Field(min_length=1)
    memory_type: str
    subject: str = Field(min_length=1)
    predicate: str = Field(min_length=1)
    value: Any
    content: str = Field(min_length=1)
    source_refs: list[str] = Field(default_factory=list)
    evidence_ids: list[str] = Field(default_factory=list)
    confidence: float = Field(default=1.0, ge=0, le=1)
    source_event_ids: list[str] = Field(default_factory=list)


class MemoryRecordOutput(BaseModel):
    record: dict[str, Any]


class MemorySearchOutput(BaseModel):
    records: list[dict[str, Any]] = Field(default_factory=list)


class ArtifactReadInput(BaseModel):
    artifact_id: str = Field(pattern=r"^art_[0-9a-f]{64}$")


class ArtifactReadOutput(BaseModel):
    artifact_id: str
    payload: dict[str, Any]
