from __future__ import annotations

import hashlib
import json
import os
import platform
from contextlib import contextmanager, nullcontext
from pathlib import Path
from datetime import UTC, datetime
from enum import Enum
from typing import Any, Literal, Protocol

from pydantic import BaseModel, Field, model_validator

from .models import MemoryNamespace


class EventType(str, Enum):
    FACT_UPSERTED = "fact_upserted"
    FACT_CONFLICTED = "fact_conflicted"
    FACT_RESOLVED = "fact_resolved"
    FACTS_MARKED_STALE = "facts_marked_stale"
    MATERIAL_REVISION_ACTIVATED = "material_revision_activated"
    REPORT_AUDITED = "report_audited"
    REPORT_PUBLISHED = "report_published"
    OPERATION_FAILED = "operation_failed"


class EventActorType(str, Enum):
    USER = "user"
    AGENT = "agent"
    SYSTEM = "system"


class ReportEvent(BaseModel):
    event_id: str
    namespace_id: str
    sequence: int
    event_type: EventType
    actor_type: EventActorType
    actor_id: str | None = None
    tenant_id: str
    owner_user_id: str
    thread_id: str
    report_id: str | None = None
    version_id: str | None = None
    operation_id: str | None = None
    material_revision_id: str | None = None
    related_fact_ids: list[str] = Field(default_factory=list)
    related_evidence_ids: list[str] = Field(default_factory=list)
    source_event_ids: list[str] = Field(default_factory=list)
    summary: str
    payload: dict[str, Any] = Field(default_factory=dict)
    semantic_hash: str
    previous_event_id: str | None = None
    occurred_at: str

    @model_validator(mode="after")
    def validate_namespace(self) -> "ReportEvent":
        namespace = MemoryNamespace(
            tenant_id=self.tenant_id,
            owner_user_id=self.owner_user_id,
            thread_id=self.thread_id,
            report_id=self.report_id,
            version_id=self.version_id,
        )
        if namespace.namespace_id != self.namespace_id:
            raise ValueError("event namespace_id does not match tenant/user/thread identity")
        if self.sequence < 1:
            raise ValueError("event sequence must be positive")
        if not self.summary.strip():
            raise ValueError("event summary is required")
        return self


class ReportEventState(BaseModel):
    namespace_id: str
    next_sequence: int = 1
    event_ids: list[str] = Field(default_factory=list)
    events: dict[str, ReportEvent] = Field(default_factory=dict)
    idempotency_index: dict[str, str] = Field(default_factory=dict)
    last_event_id: str | None = None

    @model_validator(mode="after")
    def validate_indexes(self) -> "ReportEventState":
        if len(self.event_ids) != len(set(self.event_ids)):
            raise ValueError("event state contains duplicate event IDs")
        if set(self.event_ids) != set(self.events):
            raise ValueError("event_ids does not match event records")
        for index, event_id in enumerate(self.event_ids, start=1):
            event = self.events[event_id]
            if event.event_id != event_id or event.namespace_id != self.namespace_id:
                raise ValueError("event state contains an invalid event")
            if event.sequence != index:
                raise ValueError("event sequence is not contiguous")
        for key, event_id in self.idempotency_index.items():
            if not key or event_id not in self.events:
                raise ValueError("event idempotency index is invalid")
        expected_last = self.event_ids[-1] if self.event_ids else None
        if self.last_event_id != expected_last or self.next_sequence != len(self.event_ids) + 1:
            raise ValueError("event state sequence metadata is invalid")
        return self


class EventStateStore(Protocol):
    async def load(self, key: str) -> dict[str, Any]: ...
    async def update(self, key: str, updater: Any) -> dict[str, Any]: ...


@contextmanager
def event_namespace_lock(store: Any, namespace_id: str):
    """Serialize event appends with namespace deletion on file-backed authority."""
    root_dir = getattr(store, "root_dir", None)
    if root_dir is None:
        with nullcontext():
            yield
        return
    if os.name != "posix" or platform.system() != "Linux":
        raise RuntimeError("file-backed event memory requires Linux/POSIX locking")
    if not namespace_id or "/" in namespace_id or "\\" in namespace_id:
        raise ValueError("invalid event memory namespace ID")
    lock_root = Path(root_dir).expanduser().resolve() / "report_memory" / ".locks"
    lock_root.mkdir(parents=True, exist_ok=True)
    path = lock_root / f"{namespace_id}.lock"
    with path.open("a+", encoding="utf-8") as handle:
        import fcntl

        fcntl.flock(handle.fileno(), fcntl.LOCK_EX)
        try:
            yield
        finally:
            fcntl.flock(handle.fileno(), fcntl.LOCK_UN)


class ReportEventStore:
    """Append-only business event memory; fact authority remains ReportMemoryService."""

    def __init__(self, store: EventStateStore) -> None:
        self.store = store

    @staticmethod
    def _state_key(namespace: MemoryNamespace) -> str:
        return f"report_memory/{namespace.namespace_id}/event_memory/state"

    async def append(
        self,
        namespace: MemoryNamespace,
        *,
        event_type: EventType | str,
        actor_type: EventActorType | str,
        summary: str,
        idempotency_key: str,
        actor_id: str | None = None,
        report_id: str | None = None,
        version_id: str | None = None,
        operation_id: str | None = None,
        material_revision_id: str | None = None,
        related_fact_ids: list[str] | None = None,
        related_evidence_ids: list[str] | None = None,
        source_event_ids: list[str] | None = None,
        payload: dict[str, Any] | None = None,
    ) -> ReportEvent:
        normalized_key = idempotency_key.strip()
        if not normalized_key:
            raise ValueError("event idempotency_key is required")
        now = datetime.now(UTC).isoformat()
        result: dict[str, ReportEvent] = {}
        event_type_value = EventType(event_type)
        actor_type_value = EventActorType(actor_type)
        facts = sorted(set(related_fact_ids or []))
        evidence = sorted(set(related_evidence_ids or []))
        sources = list(dict.fromkeys(source_event_ids or []))
        event_payload = dict(payload or {})
        identity = {
            "event_type": event_type_value.value,
            "actor_type": actor_type_value.value,
            "actor_id": actor_id,
            "report_id": report_id or namespace.report_id,
            "version_id": version_id or namespace.version_id,
            "operation_id": operation_id,
            "material_revision_id": material_revision_id,
            "related_fact_ids": facts,
            "related_evidence_ids": evidence,
            "source_event_ids": sources,
            "summary": summary,
            "payload": event_payload,
        }
        identity_hash = hashlib.sha256(
            json.dumps(identity, ensure_ascii=False, sort_keys=True, default=str, separators=(",", ":")).encode("utf-8")
        ).hexdigest()
        event_id = "event-" + hashlib.sha256(
            f"{namespace.namespace_id}:{normalized_key}".encode("utf-8")
        ).hexdigest()[:32]

        def commit(raw: dict[str, Any]) -> dict[str, Any]:
            state = ReportEventState.model_validate(raw) if raw else ReportEventState(
                namespace_id=namespace.namespace_id
            )
            if state.namespace_id != namespace.namespace_id:
                raise PermissionError("event state belongs to another namespace")
            existing_id = state.idempotency_index.get(normalized_key)
            if existing_id is not None:
                existing = state.events[existing_id]
                if existing.semantic_hash != identity_hash:
                    raise ValueError("event idempotency key belongs to different semantics")
                result["event"] = existing
                return state.model_dump(mode="json")
            event = ReportEvent(
                event_id=event_id,
                namespace_id=namespace.namespace_id,
                sequence=state.next_sequence,
                event_type=event_type_value,
                actor_type=actor_type_value,
                actor_id=actor_id,
                tenant_id=namespace.tenant_id,
                owner_user_id=namespace.owner_user_id,
                thread_id=namespace.thread_id,
                report_id=report_id or namespace.report_id,
                version_id=version_id or namespace.version_id,
                operation_id=operation_id,
                material_revision_id=material_revision_id,
                related_fact_ids=facts,
                related_evidence_ids=evidence,
                source_event_ids=sources,
                summary=summary,
                payload=event_payload,
                semantic_hash=identity_hash,
                previous_event_id=state.last_event_id,
                occurred_at=now,
            )
            state.event_ids.append(event_id)
            state.events[event_id] = event
            state.idempotency_index[normalized_key] = event_id
            state.last_event_id = event_id
            state.next_sequence += 1
            result["event"] = event
            return state.model_dump(mode="json")

        with event_namespace_lock(self.store, namespace.namespace_id):
            authority = await self.store.load(f"report_memory/{namespace.namespace_id}/state")
            if authority.get("namespace_deleted_at") is not None:
                raise PermissionError("memory namespace is deleted")
            await self.store.update(self._state_key(namespace), commit)
        return result["event"]

    async def list_events(
        self,
        namespace: MemoryNamespace,
        *,
        event_types: set[EventType | str] | None = None,
        report_id: str | None = None,
        fact_id: str | None = None,
        after_sequence: int = 0,
        limit: int | None = None,
    ) -> list[ReportEvent]:
        if after_sequence < 0:
            raise ValueError("after_sequence cannot be negative")
        if limit is not None and limit < 1:
            raise ValueError("event limit must be positive")
        payload = await self.store.load(self._state_key(namespace))
        if not payload:
            return []
        state = ReportEventState.model_validate(payload)
        if state.namespace_id != namespace.namespace_id:
            raise PermissionError("event state belongs to another namespace")
        allowed = {EventType(item) for item in event_types} if event_types else None
        events = [
            state.events[event_id]
            for event_id in state.event_ids
            if state.events[event_id].sequence > after_sequence
            and (allowed is None or state.events[event_id].event_type in allowed)
            and (report_id is None or state.events[event_id].report_id in {None, report_id})
            and (fact_id is None or fact_id in state.events[event_id].related_fact_ids)
        ]
        return events[:limit] if limit is not None else events

    async def timeline_for_fact(
        self,
        namespace: MemoryNamespace,
        fact_id: str,
    ) -> list[ReportEvent]:
        if not fact_id.strip():
            raise ValueError("fact_id is required")
        return await self.list_events(namespace, fact_id=fact_id)

    async def load_state(self, namespace: MemoryNamespace) -> ReportEventState:
        payload = await self.store.load(self._state_key(namespace))
        if not payload:
            return ReportEventState(namespace_id=namespace.namespace_id)
        state = ReportEventState.model_validate(payload)
        if state.namespace_id != namespace.namespace_id:
            raise PermissionError("event state belongs to another namespace")
        return state


__all__ = [
    "EventActorType",
    "EventType",
    "ReportEvent",
    "ReportEventState",
    "ReportEventStore",
    "event_namespace_lock",
]
