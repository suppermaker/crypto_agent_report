from __future__ import annotations

import hashlib
import logging
import uuid
from datetime import UTC, datetime
from typing import Any, Callable, Protocol

from .event_memory import EventActorType, EventType, ReportEventStore
from .models import (
    MemoryNamespace,
    MemoryRecord,
    MemoryRevision,
    MemoryState,
    MemoryStatus,
    MemorySyncOperation,
)

LOGGER = logging.getLogger("crypto_agent.report.memory")


class MemoryStateStore(Protocol):
    async def load(self, key: str) -> dict[str, Any]: ...
    async def update(
        self, key: str, updater: Callable[[dict[str, Any]], dict[str, Any]]
    ) -> dict[str, Any]: ...


def _now() -> str:
    return datetime.now(UTC).isoformat()


class ReportMemoryService:
    """Transactional authority for report memory; vector indexes remain derived data."""

    def __init__(
        self,
        store: MemoryStateStore,
        *,
        event_store: ReportEventStore | None = None,
    ) -> None:
        self.store = store
        self.event_store = event_store or ReportEventStore(store)

    @staticmethod
    def _assert_namespace_writable(state: MemoryState) -> None:
        if state.namespace_deleted_at is not None:
            raise PermissionError("memory namespace is deleted")

    def _state_key(self, namespace: MemoryNamespace) -> str:
        return f"report_memory/{namespace.namespace_id}/state"

    def make_record(
        self,
        namespace: MemoryNamespace,
        *,
        memory_id: str,
        memory_type: str,
        subject: str,
        predicate: str,
        value: Any,
        content: str,
        source_refs: list[str] | None = None,
        evidence_ids: list[str] | None = None,
        confidence: float = 1.0,
        report_id: str | None = None,
        version_id: str | None = None,
    ) -> MemoryRecord:
        now = _now()
        return MemoryRecord(
            memory_id=memory_id,
            namespace_id=namespace.namespace_id,
            tenant_id=namespace.tenant_id,
            owner_user_id=namespace.owner_user_id,
            thread_id=namespace.thread_id,
            memory_type=memory_type,
            subject=subject,
            predicate=predicate,
            value=value,
            content=content,
            content_hash=hashlib.sha256(content.encode("utf-8")).hexdigest(),
            source_refs=source_refs or [],
            evidence_ids=evidence_ids or [],
            report_id=report_id or namespace.report_id,
            version_id=version_id or namespace.version_id,
            confidence=confidence,
            created_at=now,
            updated_at=now,
        )

    async def load_state(self, namespace: MemoryNamespace) -> MemoryState:
        payload = await self.store.load(self._state_key(namespace))
        if not payload:
            return MemoryState(namespace_id=namespace.namespace_id)
        state = MemoryState.model_validate(payload)
        if state.namespace_id != namespace.namespace_id:
            raise PermissionError("memory state belongs to a different namespace")
        return state

    async def begin_sync(
        self,
        namespace: MemoryNamespace,
        *,
        operation_id: str,
        material_revision_id: str,
        expected_memory_ids: list[str],
    ) -> MemorySyncOperation:
        now = _now()

        def commit(payload: dict[str, Any]) -> dict[str, Any]:
            state = MemoryState.model_validate(payload) if payload else MemoryState(
                namespace_id=namespace.namespace_id
            )
            self._assert_namespace_writable(state)
            existing = state.sync_operations.get(operation_id)
            if existing:
                if (
                    existing.material_revision_id != material_revision_id
                    or existing.expected_memory_ids != expected_memory_ids
                ):
                    raise ValueError("sync operation ID belongs to different material")
                return state.model_dump(mode="json")
            state.sync_operations[operation_id] = MemorySyncOperation(
                operation_id=operation_id,
                namespace_id=namespace.namespace_id,
                material_revision_id=material_revision_id,
                expected_memory_ids=expected_memory_ids,
                sequence_before=state.sequence_number,
                created_at=now,
                updated_at=now,
            )
            return state.model_dump(mode="json")

        state = MemoryState.model_validate(
            await self.store.update(self._state_key(namespace), commit)
        )
        return state.sync_operations[operation_id]

    async def complete_sync(
        self,
        namespace: MemoryNamespace,
        operation_id: str,
        *,
        vector_uri: str | None = None,
    ) -> MemorySyncOperation:
        now = _now()

        def commit(payload: dict[str, Any]) -> dict[str, Any]:
            state = MemoryState.model_validate(payload)
            self._assert_namespace_writable(state)
            operation = state.sync_operations.get(operation_id)
            if operation is None:
                raise FileNotFoundError(f"memory sync operation not found: {operation_id}")
            missing = sorted(set(operation.expected_memory_ids) - set(state.records))
            if missing:
                raise ValueError(f"memory sync is missing expected records: {missing}")
            if operation.status not in {"pending", "failed", "memory_committed", "indexed"}:
                raise ValueError(f"cannot complete sync from status: {operation.status}")
            state.sync_operations[operation_id] = operation.model_copy(
                update={
                    "status": "completed",
                    "sequence_after": state.sequence_number,
                    "memory_sequence": operation.memory_sequence or state.sequence_number,
                    "indexed_sequence": operation.indexed_sequence or state.sequence_number,
                    "vector_uri": vector_uri,
                    "error": None,
                    "updated_at": now,
                }
            )
            if vector_uri:
                state.vector_uri = vector_uri
            return state.model_dump(mode="json")

        state = MemoryState.model_validate(
            await self.store.update(self._state_key(namespace), commit)
        )
        return state.sync_operations[operation_id]

    async def advance_sync(
        self,
        namespace: MemoryNamespace,
        operation_id: str,
        status: str,
        *,
        memory_sequence: int | None = None,
        indexed_sequence: int | None = None,
        vector_uri: str | None = None,
    ) -> MemorySyncOperation:
        allowed = {
            "pending": {"pending", "failed"},
            "memory_committed": {"pending", "failed", "memory_committed"},
            "indexed": {"memory_committed", "indexed"},
            "completed": {"indexed", "completed"},
        }
        if status not in allowed:
            raise ValueError(f"unknown sync status: {status}")
        def commit(payload: dict[str, Any]) -> dict[str, Any]:
            state = MemoryState.model_validate(payload)
            self._assert_namespace_writable(state)
            operation = state.sync_operations.get(operation_id)
            if operation is None:
                raise FileNotFoundError(f"memory sync operation not found: {operation_id}")
            if operation.status not in allowed[status]:
                raise ValueError(f"invalid sync status transition: {operation.status} -> {status}")
            state.sync_operations[operation_id] = operation.model_copy(
                update={
                    "status": status,
                    "memory_sequence": memory_sequence if memory_sequence is not None else operation.memory_sequence,
                    "indexed_sequence": indexed_sequence if indexed_sequence is not None else operation.indexed_sequence,
                    "vector_uri": vector_uri or operation.vector_uri,
                    "error": None,
                    "updated_at": _now(),
                }
            )
            if vector_uri:
                state.vector_uri = vector_uri
            return state.model_dump(mode="json")
        state = MemoryState.model_validate(await self.store.update(self._state_key(namespace), commit))
        return state.sync_operations[operation_id]

    async def fail_sync(
        self,
        namespace: MemoryNamespace,
        operation_id: str,
        error: str,
    ) -> None:
        if not error.strip():
            raise ValueError("sync error is required")

        def commit(payload: dict[str, Any]) -> dict[str, Any]:
            state = MemoryState.model_validate(payload)
            self._assert_namespace_writable(state)
            operation = state.sync_operations.get(operation_id)
            if operation is None:
                raise FileNotFoundError(f"memory sync operation not found: {operation_id}")
            if operation.status == "completed":
                raise ValueError("completed memory sync cannot be marked failed")
            state.sync_operations[operation_id] = operation.model_copy(
                update={"status": "failed", "error": error, "updated_at": _now()}
            )
            return state.model_dump(mode="json")

        await self.store.update(self._state_key(namespace), commit)

    async def pending_syncs(self, namespace: MemoryNamespace) -> list[MemorySyncOperation]:
        state = await self.load_state(namespace)
        return [
            operation
            for operation in state.sync_operations.values()
            if operation.status in {"pending", "failed"}
        ]

    async def write(
        self, namespace: MemoryNamespace, *, memory_id: str, memory_type: str,
        subject: str, predicate: str, value: Any, content: str,
        source_refs: list[str] | None = None, evidence_ids: list[str] | None = None,
        confidence: float = 1.0, report_id: str | None = None,
        version_id: str | None = None, source_event_ids: list[str] | None = None,
    ) -> MemoryRecord:
        record = self.make_record(
            namespace,
            memory_id=memory_id,
            memory_type=memory_type,
            subject=subject,
            predicate=predicate,
            value=value,
            content=content,
            source_refs=source_refs,
            evidence_ids=evidence_ids,
            confidence=confidence,
            report_id=report_id,
            version_id=version_id,
        )
        now = _now()
        revision_id = f"memrev-{uuid.uuid4().hex}"

        def commit(payload: dict[str, Any]) -> dict[str, Any]:
            state = MemoryState.model_validate(payload) if payload else MemoryState(namespace_id=namespace.namespace_id)
            if state.namespace_id != namespace.namespace_id:
                raise PermissionError("memory state belongs to a different namespace")
            if state.namespace_deleted_at is not None:
                raise PermissionError("memory namespace is deleted")
            existing = state.records.get(memory_id)
            if existing:
                ignored = {"created_at", "updated_at", "status", "conflict_group_id", "parent_memory_id", "supersedes_memory_id"}
                if existing.model_dump(exclude=ignored) != record.model_dump(exclude=ignored):
                    raise ValueError(f"memory_id already exists with different semantics: {memory_id}")
                return state.model_dump(mode="json")
            conflict_ids = [
                candidate.memory_id for candidate in state.records.values()
                if candidate.status in {MemoryStatus.ACTIVE, MemoryStatus.DISPUTED}
                and candidate.report_id == record.report_id
                and candidate.version_id == record.version_id
                and candidate.subject == subject and candidate.predicate == predicate
                and candidate.value != value
            ]
            next_record = record
            disputed_ids: list[str] = []
            if conflict_ids:
                conflict_group = hashlib.sha256(f"{namespace.namespace_id}:{subject}:{predicate}".encode()).hexdigest()[:24]
                next_record = record.model_copy(update={"status": MemoryStatus.DISPUTED, "conflict_group_id": conflict_group})
                for conflict_id in conflict_ids:
                    old = state.records[conflict_id]
                    state.records[conflict_id] = old.model_copy(update={"status": MemoryStatus.DISPUTED, "conflict_group_id": conflict_group, "updated_at": now})
                disputed_ids = [*conflict_ids, memory_id]
            state.records[memory_id] = next_record
            state.active_memory_ids = sorted(
                key for key, item in state.records.items() if item.status == MemoryStatus.ACTIVE
            )
            state.sequence_number += 1
            state.revisions[revision_id] = MemoryRevision(
                revision_id=revision_id, namespace_id=namespace.namespace_id,
                added_memory_ids=[memory_id], disputed_memory_ids=disputed_ids,
                source_event_ids=source_event_ids or [], created_at=now,
            )
            return state.model_dump(mode="json")

        committed = await self.store.update(self._state_key(namespace), commit)
        committed_state = MemoryState.model_validate(committed)
        result = committed_state.records[memory_id]
        await self._append_fact_upsert_event(
            namespace,
            result,
            source_event_ids=source_event_ids or [],
        )
        await self._append_conflict_event_if_needed(
            namespace,
            committed_state,
            result,
            source_event_ids=source_event_ids or [],
        )
        LOGGER.info("memory.write namespace=%s memory_id=%s status=%s", namespace.namespace_id, memory_id, result.status.value)
        return result

    async def write_batch(
        self,
        namespace: MemoryNamespace,
        records: list[MemoryRecord],
        *,
        source_event_ids: list[str] | None = None,
    ) -> list[MemoryRecord]:
        if not records:
            return []
        if any(record.namespace_id != namespace.namespace_id for record in records):
            raise PermissionError("memory batch contains another namespace")
        if len({record.memory_id for record in records}) != len(records):
            raise ValueError("memory batch contains duplicate memory_id values")
        now = _now()
        revision_id = f"memrev-{uuid.uuid4().hex}"

        def commit(payload: dict[str, Any]) -> dict[str, Any]:
            state = MemoryState.model_validate(payload) if payload else MemoryState(
                namespace_id=namespace.namespace_id
            )
            if state.namespace_deleted_at is not None:
                raise PermissionError("memory namespace is deleted")
            added: list[str] = []
            disputed: set[str] = set()
            ignored = {
                "created_at",
                "updated_at",
                "status",
                "conflict_group_id",
                "parent_memory_id",
                "supersedes_memory_id",
            }
            for record in records:
                existing = state.records.get(record.memory_id)
                if existing:
                    if existing.model_dump(exclude=ignored) != record.model_dump(exclude=ignored):
                        raise ValueError(
                            f"memory_id already exists with different semantics: {record.memory_id}"
                        )
                    if existing.status == MemoryStatus.STALE:
                        state.records[record.memory_id] = existing.model_copy(
                            update={
                                "status": MemoryStatus.ACTIVE,
                                "conflict_group_id": None,
                                "updated_at": now,
                            }
                        )
                        added.append(record.memory_id)
                    continue
                for stale in [
                    candidate
                    for candidate in state.records.values()
                    if candidate.status == MemoryStatus.STALE
                    and candidate.report_id == record.report_id
                    and candidate.version_id == record.version_id
                    and candidate.subject == record.subject
                    and candidate.predicate == record.predicate
                ]:
                    state.records[stale.memory_id] = stale.model_copy(
                        update={"status": MemoryStatus.SUPERSEDED, "updated_at": now}
                    )
                conflicts = [
                    candidate
                    for candidate in state.records.values()
                    if candidate.status in {MemoryStatus.ACTIVE, MemoryStatus.DISPUTED}
                    and candidate.report_id == record.report_id
                    and candidate.version_id == record.version_id
                    and candidate.subject == record.subject
                    and candidate.predicate == record.predicate
                    and candidate.value != record.value
                ]
                next_record = record
                if conflicts:
                    group = hashlib.sha256(
                        f"{namespace.namespace_id}:{record.report_id}:{record.version_id}:"
                        f"{record.subject}:{record.predicate}".encode("utf-8")
                    ).hexdigest()[:24]
                    next_record = record.model_copy(
                        update={"status": MemoryStatus.DISPUTED, "conflict_group_id": group}
                    )
                    for conflict in conflicts:
                        state.records[conflict.memory_id] = conflict.model_copy(
                            update={
                                "status": MemoryStatus.DISPUTED,
                                "conflict_group_id": group,
                                "updated_at": now,
                            }
                        )
                        disputed.add(conflict.memory_id)
                    disputed.add(record.memory_id)
                state.records[record.memory_id] = next_record
                added.append(record.memory_id)
            if not added:
                return state.model_dump(mode="json")
            state.active_memory_ids = sorted(
                key for key, item in state.records.items() if item.status == MemoryStatus.ACTIVE
            )
            state.sequence_number += 1
            state.revisions[revision_id] = MemoryRevision(
                revision_id=revision_id,
                namespace_id=namespace.namespace_id,
                added_memory_ids=added,
                disputed_memory_ids=sorted(disputed),
                source_event_ids=source_event_ids or [],
                created_at=now,
            )
            return state.model_dump(mode="json")

        committed = MemoryState.model_validate(
            await self.store.update(self._state_key(namespace), commit)
        )
        results = [committed.records[record.memory_id] for record in records]
        for result in results:
            await self._append_fact_upsert_event(
                namespace,
                result,
                source_event_ids=source_event_ids or [],
            )
            await self._append_conflict_event_if_needed(
                namespace,
                committed,
                result,
                source_event_ids=source_event_ids or [],
            )
        return results

    @staticmethod
    def _event_key(*parts: str) -> str:
        canonical = "\0".join(str(part) for part in parts)
        return hashlib.sha256(canonical.encode("utf-8")).hexdigest()

    async def _append_fact_upsert_event(
        self,
        namespace: MemoryNamespace,
        record: MemoryRecord,
        *,
        source_event_ids: list[str],
    ) -> None:
        if record.memory_type.value != "fact":
            return
        await self.event_store.append(
            namespace,
            event_type=EventType.FACT_UPSERTED,
            actor_type=EventActorType.SYSTEM,
            summary="事实记忆已写入或确认",
            idempotency_key=self._event_key(
                "fact-upserted",
                record.memory_id,
                record.content_hash,
                record.status.value,
                *sorted(source_event_ids),
            ),
            report_id=record.report_id,
            version_id=record.version_id,
            related_fact_ids=[record.memory_id],
            related_evidence_ids=record.evidence_ids,
            source_event_ids=source_event_ids,
            payload={
                "memory_type": record.memory_type.value,
                "status": record.status.value,
                "subject": record.subject,
                "predicate": record.predicate,
                "source_refs": sorted(record.source_refs),
            },
        )

    async def _append_conflict_event_if_needed(
        self,
        namespace: MemoryNamespace,
        state: MemoryState,
        record: MemoryRecord,
        *,
        source_event_ids: list[str],
    ) -> None:
        if (
            record.memory_type.value != "fact"
            or record.status != MemoryStatus.DISPUTED
            or not record.conflict_group_id
        ):
            return
        peers = sorted(
            candidate.memory_id
            for candidate in state.records.values()
            if candidate.status == MemoryStatus.DISPUTED
            and candidate.conflict_group_id == record.conflict_group_id
        )
        await self.event_store.append(
            namespace,
            event_type=EventType.FACT_CONFLICTED,
            actor_type=EventActorType.SYSTEM,
            summary="同一事实字段出现多个未裁决值",
            idempotency_key=self._event_key(
                "fact-conflicted",
                record.conflict_group_id,
                *peers,
                *sorted(source_event_ids),
            ),
            report_id=record.report_id,
            version_id=record.version_id,
            related_fact_ids=peers,
            related_evidence_ids=[
                evidence_id
                for memory_id in peers
                for evidence_id in state.records[memory_id].evidence_ids
            ],
            source_event_ids=source_event_ids,
            payload={
                "conflict_group_id": record.conflict_group_id,
                "subject": record.subject,
                "predicate": record.predicate,
            },
        )

    async def list_events(
        self,
        namespace: MemoryNamespace,
        *,
        event_types: set[EventType | str] | None = None,
        report_id: str | None = None,
        fact_id: str | None = None,
        after_sequence: int = 0,
        limit: int | None = None,
    ):
        return await self.event_store.list_events(
            namespace,
            event_types=event_types,
            report_id=report_id,
            fact_id=fact_id,
            after_sequence=after_sequence,
            limit=limit,
        )

    async def fact_timeline(
        self,
        namespace: MemoryNamespace,
        memory_id: str,
    ):
        return await self.event_store.timeline_for_fact(namespace, memory_id)

    async def read(self, namespace: MemoryNamespace, memory_id: str) -> MemoryRecord:
        state = await self.load_state(namespace)
        record = state.records.get(memory_id)
        if record is None:
            raise FileNotFoundError(f"memory record not found: {namespace.namespace_id}/{memory_id}")
        if record.status == MemoryStatus.DELETED:
            raise FileNotFoundError(f"memory record is deleted: {namespace.namespace_id}/{memory_id}")
        LOGGER.info("memory.read namespace=%s memory_id=%s", namespace.namespace_id, memory_id)
        return record

    async def list_active(self, namespace: MemoryNamespace, *, report_id: str | None = None) -> list[MemoryRecord]:
        state = await self.load_state(namespace)
        records = [state.records[mid] for mid in state.active_memory_ids]
        if report_id is not None:
            records = [record for record in records if record.report_id in {None, report_id}]
        return records

    async def resolve_conflict(
        self,
        namespace: MemoryNamespace,
        *,
        winner_id: str,
        loser_ids: list[str],
        source_event_ids: list[str] | None = None,
    ) -> MemoryRecord:
        if winner_id in loser_ids or len(set(loser_ids)) != len(loser_ids):
            raise ValueError("winner and loser IDs must be distinct")
        now = _now()
        revision_id = f"memrev-{uuid.uuid4().hex}"

        def commit(payload: dict[str, Any]) -> dict[str, Any]:
            state = MemoryState.model_validate(payload)
            self._assert_namespace_writable(state)
            winner = state.records.get(winner_id)
            losers = [state.records.get(item) for item in loser_ids]
            if winner is None or any(item is None for item in losers):
                raise FileNotFoundError("conflict memory record not found")
            if not loser_ids:
                raise ValueError("conflict resolution requires loser memories")
            concrete_losers = [item for item in losers if item is not None]
            group = winner.conflict_group_id
            already_resolved = (
                winner.status == MemoryStatus.ACTIVE
                and all(item.status == MemoryStatus.SUPERSEDED for item in concrete_losers)
                and group is not None
                and all(item.conflict_group_id == group for item in concrete_losers)
            )
            if already_resolved:
                return state.model_dump(mode="json")
            if winner.status != MemoryStatus.DISPUTED:
                raise ValueError("winner must be a disputed memory")
            if any(item.status != MemoryStatus.DISPUTED for item in concrete_losers):
                raise ValueError("all losers must be disputed memories")
            expected_losers = {
                item.memory_id for item in state.records.values()
                if item.status == MemoryStatus.DISPUTED and item.conflict_group_id == group
                and item.memory_id != winner_id
            }
            if set(loser_ids) != expected_losers:
                raise ValueError("all disputed peers in the conflict group must be resolved together")
            if not group or any(item.conflict_group_id != group for item in concrete_losers):
                raise ValueError("winner and losers must share a conflict group")
            if any(item.subject != winner.subject or item.predicate != winner.predicate for item in concrete_losers):
                raise ValueError("winner and losers must share subject and predicate")
            for loser in concrete_losers:
                state.records[loser.memory_id] = loser.model_copy(
                    update={"status": MemoryStatus.SUPERSEDED, "updated_at": now}
                )
            state.records[winner_id] = winner.model_copy(
                update={"status": MemoryStatus.ACTIVE, "updated_at": now}
            )
            state.active_memory_ids = sorted(
                key for key, item in state.records.items() if item.status == MemoryStatus.ACTIVE
            )
            state.sequence_number += 1
            state.revisions[revision_id] = MemoryRevision(
                revision_id=revision_id,
                namespace_id=namespace.namespace_id,
                added_memory_ids=[winner_id],
                superseded_memory_ids=list(loser_ids),
                source_event_ids=source_event_ids or [],
                created_at=now,
            )
            return state.model_dump(mode="json")

        committed = MemoryState.model_validate(
            await self.store.update(self._state_key(namespace), commit)
        )
        winner = committed.records[winner_id]
        if winner.memory_type.value != "fact":
            return winner
        await self.event_store.append(
            namespace,
            event_type=EventType.FACT_RESOLVED,
            actor_type=EventActorType.SYSTEM,
            summary="事实冲突已完成显式裁决",
            idempotency_key=self._event_key(
                "fact-resolved",
                winner.conflict_group_id or "no-group",
                winner_id,
                *sorted(loser_ids),
                *sorted(source_event_ids or []),
            ),
            report_id=winner.report_id,
            version_id=winner.version_id,
            related_fact_ids=[winner_id, *loser_ids],
            related_evidence_ids=[
                evidence_id
                for memory_id in [winner_id, *loser_ids]
                for evidence_id in committed.records[memory_id].evidence_ids
            ],
            source_event_ids=source_event_ids or [],
            payload={
                "winner_id": winner_id,
                "loser_ids": sorted(loser_ids),
                "conflict_group_id": winner.conflict_group_id,
            },
        )
        return winner


    async def mark_stale_by_source(
        self,
        namespace: MemoryNamespace,
        source_refs: set[str],
        *,
        source_event_ids: list[str] | None = None,
    ) -> list[str]:
        if not source_refs:
            raise ValueError("source_refs cannot be empty")
        now = _now()
        revision_id = f"memrev-{uuid.uuid4().hex}"
        result_ids: list[str] = []

        def commit(payload: dict[str, Any]) -> dict[str, Any]:
            state = MemoryState.model_validate(payload)
            self._assert_namespace_writable(state)
            stale_ids = sorted(
                record.memory_id
                for record in state.records.values()
                if record.status in {MemoryStatus.ACTIVE, MemoryStatus.DISPUTED, MemoryStatus.STALE}
                and source_refs.intersection(record.source_refs)
            )
            result_ids[:] = stale_ids
            # Retrying after a crash must return the original invalidation set.
            newly_stale = [
                memory_id for memory_id in stale_ids
                if state.records[memory_id].status in {MemoryStatus.ACTIVE, MemoryStatus.DISPUTED}
            ]
            for memory_id in newly_stale:
                record = state.records[memory_id]
                state.records[memory_id] = record.model_copy(
                    update={"status": MemoryStatus.STALE, "updated_at": now}
                )
            if newly_stale:
                state.active_memory_ids = sorted(
                    key for key, item in state.records.items() if item.status == MemoryStatus.ACTIVE
                )
                state.sequence_number += 1
                state.revisions[revision_id] = MemoryRevision(
                    revision_id=revision_id,
                    namespace_id=namespace.namespace_id,
                    stale_memory_ids=stale_ids,
                    source_event_ids=source_event_ids or [],
                    created_at=now,
                )
            return state.model_dump(mode="json")

        committed = MemoryState.model_validate(
            await self.store.update(self._state_key(namespace), commit)
        )
        fact_ids = [
            memory_id
            for memory_id in result_ids
            if committed.records[memory_id].memory_type.value == "fact"
        ]
        if fact_ids:
            await self.event_store.append(
                namespace,
                event_type=EventType.FACTS_MARKED_STALE,
                actor_type=EventActorType.SYSTEM,
                summary="材料来源变化导致相关事实失效",
                idempotency_key=self._event_key(
                    "facts-stale",
                    *sorted(source_refs),
                    *sorted(fact_ids),
                    *sorted(source_event_ids or []),
                ),
                related_fact_ids=fact_ids,
                related_evidence_ids=[
                    evidence_id
                    for memory_id in fact_ids
                    for evidence_id in committed.records[memory_id].evidence_ids
                ],
                source_event_ids=source_event_ids or [],
                payload={"source_refs": sorted(source_refs)},
            )
        return result_ids

    async def set_summary_watermark(
        self,
        namespace: MemoryNamespace,
        event_id: str,
    ) -> None:
        if not event_id.strip():
            raise ValueError("event_id is required")

        def commit(payload: dict[str, Any]) -> dict[str, Any]:
            state = MemoryState.model_validate(payload) if payload else MemoryState(
                namespace_id=namespace.namespace_id
            )
            self._assert_namespace_writable(state)
            state.summary_watermark = event_id
            state.sequence_number += 1
            return state.model_dump(mode="json")

        await self.store.update(self._state_key(namespace), commit)


    async def set_vector_uri(self, namespace: MemoryNamespace, uri: str) -> None:
        if not uri.strip():
            raise ValueError("vector uri is required")

        def commit(payload: dict[str, Any]) -> dict[str, Any]:
            state = MemoryState.model_validate(payload) if payload else MemoryState(namespace_id=namespace.namespace_id)
            if state.namespace_id != namespace.namespace_id:
                raise PermissionError("memory state belongs to a different namespace")
            self._assert_namespace_writable(state)
            state.vector_uri = uri
            return state.model_dump(mode="json")

        await self.store.update(self._state_key(namespace), commit)


    async def delete_namespace(self, namespace: MemoryNamespace) -> int:
        """Tombstone every memory in one namespace; physical artifacts are retained for audit cleanup."""
        now = _now()

        def commit(payload: dict[str, Any]) -> dict[str, Any]:
            state = MemoryState.model_validate(payload) if payload else MemoryState(namespace_id=namespace.namespace_id)
            if state.namespace_deleted_at is not None:
                return state.model_dump(mode="json")
            count = 0
            for memory_id, record in list(state.records.items()):
                if record.status != MemoryStatus.DELETED:
                    state.records[memory_id] = record.model_copy(update={"status": MemoryStatus.DELETED, "updated_at": now})
                    count += 1
            state.active_memory_ids = []
            state.deleted_vector_uri = state.vector_uri
            state.vector_uri = None
            state.sequence_number += 1
            state.namespace_deleted_at = now
            revision_id = "memrev-delete-" + hashlib.sha256(
                f"{namespace.namespace_id}:{now}".encode("utf-8")
            ).hexdigest()[:24]
            state.revisions[revision_id] = MemoryRevision(
                revision_id=revision_id,
                namespace_id=namespace.namespace_id,
                stale_memory_ids=sorted(state.records),
                source_event_ids=["namespace-delete"],
                created_at=now,
            )
            return state.model_dump(mode="json")

        before = await self.load_state(namespace)
        await self.store.update(self._state_key(namespace), commit)
        return sum(record.status != MemoryStatus.DELETED for record in before.records.values())
