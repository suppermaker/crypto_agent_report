from __future__ import annotations

from enum import Enum
from typing import Any, Literal

from pydantic import BaseModel, Field, model_validator


class MemoryType(str, Enum):
    FACT = "fact"
    DECISION = "decision"
    PREFERENCE = "preference"
    CONSTRAINT = "constraint"
    SUMMARY = "summary"
    ERROR_LESSON = "error_lesson"


class MemoryStatus(str, Enum):
    ACTIVE = "active"
    SUPERSEDED = "superseded"
    DISPUTED = "disputed"
    STALE = "stale"
    DELETED = "deleted"


class MemoryNamespace(BaseModel):
    """Stable storage boundary for all report memory records."""

    tenant_id: str
    owner_user_id: str
    thread_id: str
    report_id: str | None = None
    version_id: str | None = None

    @model_validator(mode="after")
    def validate_identity(self) -> "MemoryNamespace":
        placeholders = {"default", "default_thread", "default_user", "unknown", "unknown_thread"}
        for name in ("tenant_id", "owner_user_id", "thread_id"):
            value = getattr(self, name).strip()
            if not value or value.lower() in placeholders:
                raise ValueError(f"{name} must be a real identifier")
            if value in {".", ".."} or "/" in value or "\\" in value:
                raise ValueError(f"{name} contains a path separator")
            if any(ord(char) < 32 or ord(char) == 127 for char in value):
                raise ValueError(f"{name} contains a control character")
            setattr(self, name, value)
        return self

    @property
    def namespace_id(self) -> str:
        import hashlib
        import json

        raw = json.dumps(
            [self.tenant_id, self.owner_user_id, self.thread_id],
            ensure_ascii=False,
            separators=(",", ":"),
        )
        return hashlib.sha256(raw.encode("utf-8")).hexdigest()


class MemoryRecord(BaseModel):
    memory_id: str
    namespace_id: str
    tenant_id: str
    owner_user_id: str
    thread_id: str
    memory_type: MemoryType
    subject: str
    predicate: str
    value: Any
    content: str
    content_hash: str
    source_refs: list[str] = Field(default_factory=list)
    evidence_ids: list[str] = Field(default_factory=list)
    report_id: str | None = None
    version_id: str | None = None
    chapter_ids: list[str] = Field(default_factory=list)
    confidence: float = Field(ge=0.0, le=1.0)
    status: MemoryStatus = MemoryStatus.ACTIVE
    parent_memory_id: str | None = None
    supersedes_memory_id: str | None = None
    conflict_group_id: str | None = None
    created_at: str
    updated_at: str
    model_version: str | None = None
    prompt_version: str | None = None

    @model_validator(mode="after")
    def validate_namespace(self) -> "MemoryRecord":
        namespace = MemoryNamespace(
            tenant_id=self.tenant_id,
            owner_user_id=self.owner_user_id,
            thread_id=self.thread_id,
            report_id=self.report_id,
            version_id=self.version_id,
        )
        if namespace.namespace_id != self.namespace_id:
            raise ValueError("namespace_id does not match tenant/user/thread identity")
        if not self.content.strip() or not self.content_hash.strip():
            raise ValueError("content and content_hash are required")
        import hashlib
        expected = hashlib.sha256(self.content.encode("utf-8")).hexdigest()
        if self.content_hash != expected:
            raise ValueError("content_hash does not match content")
        return self


class MemoryRevision(BaseModel):
    revision_id: str
    namespace_id: str
    added_memory_ids: list[str] = Field(default_factory=list)
    superseded_memory_ids: list[str] = Field(default_factory=list)
    disputed_memory_ids: list[str] = Field(default_factory=list)
    stale_memory_ids: list[str] = Field(default_factory=list)
    source_event_ids: list[str] = Field(default_factory=list)
    created_at: str


class MemorySyncOperation(BaseModel):
    operation_id: str
    namespace_id: str
    material_revision_id: str
    expected_memory_ids: list[str] = Field(default_factory=list)
    status: Literal["pending", "failed", "memory_committed", "indexed", "completed"] = "pending"
    sequence_before: int
    sequence_after: int | None = None
    memory_sequence: int | None = None
    indexed_sequence: int | None = None
    vector_uri: str | None = None
    error: str | None = None
    created_at: str
    updated_at: str

    @model_validator(mode="after")
    def validate_stage(self) -> "MemorySyncOperation":
        if self.status in {"memory_committed", "indexed", "completed"} and self.memory_sequence is None:
            raise ValueError("memory_sequence is required after memory commit")
        if self.status in {"indexed", "completed"} and self.indexed_sequence != self.memory_sequence:
            raise ValueError("indexed_sequence must equal memory_sequence after indexing")
        return self


class MemoryState(BaseModel):
    namespace_id: str
    sequence_number: int = 0
    records: dict[str, MemoryRecord] = Field(default_factory=dict)
    revisions: dict[str, MemoryRevision] = Field(default_factory=dict)
    active_memory_ids: list[str] = Field(default_factory=list)
    summary_watermark: str | None = None
    vector_uri: str | None = None
    sync_operations: dict[str, MemorySyncOperation] = Field(default_factory=dict)
    namespace_deleted_at: str | None = None
    deleted_vector_uri: str | None = None

    @model_validator(mode="after")
    def validate_indexes(self) -> "MemoryState":
        for key, record in self.records.items():
            if key != record.memory_id or record.namespace_id != self.namespace_id:
                raise ValueError("memory state contains an invalid record index")
        for key, revision in self.revisions.items():
            if key != revision.revision_id or revision.namespace_id != self.namespace_id:
                raise ValueError("memory state contains an invalid revision index")
        for key, operation in self.sync_operations.items():
            if key != operation.operation_id or operation.namespace_id != self.namespace_id:
                raise ValueError("memory state contains an invalid sync operation")
        expected = sorted(
            key for key, record in self.records.items() if record.status == MemoryStatus.ACTIVE
        )
        if sorted(self.active_memory_ids) != expected:
            raise ValueError("active_memory_ids does not match active records")
        return self
