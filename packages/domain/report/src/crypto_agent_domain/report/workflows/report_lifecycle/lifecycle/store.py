from __future__ import annotations

import os
import platform
import asyncio
import shutil
from contextlib import asynccontextmanager
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Protocol

from crypto_agent_domain.report.tools.sessions import FileSessionStore, ToolSessionStore

from .constants import OPERATION_LOG_TAIL_LIMIT, REPORT_LIFECYCLE_ROOT_KEY, VERSION_CHAIN_MAX_DEPTH
from .errors import LifecycleError, sanitize_error_details
from .gates import escape_key_component, validate_thread_id, validate_user_id
from .locks import LifecycleLock, PosixFileLifecycleLock
from .types import (
    ArtifactStatus,
    ErrorCode,
    EvidenceItem,
    MemorySyncJournalEntry,
    MaterialRevision,
    OperationStatus,
    Permission,
    QualityGateResult,
    ReportArtifact,
    ReportOperation,
    ReportSession,
    ServiceResult,
    StructuredInfoSnapshot,
    utc_now_iso,
)


class ReportLifecycleStoreProtocol(Protocol):
    async def load_session(self, thread_id: str, owner_user_id: str) -> ReportSession:
        raise NotImplementedError

    async def save_session(self, session: ReportSession, expected_sequence: int) -> None:
        raise NotImplementedError

    async def save_artifact_index(
        self, thread_id: str, owner_user_id: str, artifact: ReportArtifact
    ) -> None:
        raise NotImplementedError

    async def load_artifact_index(
        self, thread_id: str, owner_user_id: str, report_id: str, version_id: str
    ) -> ReportArtifact:
        raise NotImplementedError

    async def load_structured_snapshot(
        self, thread_id: str, owner_user_id: str, snapshot_id: str
    ) -> StructuredInfoSnapshot:
        raise NotImplementedError

    async def atomic_upsert_evidence_batch(
        self,
        session: ReportSession,
        revision: MaterialRevision,
        evidence_items: list[EvidenceItem],
        structured_snapshot: StructuredInfoSnapshot | None = None,
        *,
        expected_memory_ids: list[str] | None = None,
        memory_sync_scope: dict[str, str | None] | None = None,
    ) -> tuple[list[str], list[str], ReportSession]:
        raise NotImplementedError

    async def atomic_publish(
        self,
        session: ReportSession,
        artifact: ReportArtifact,
        operation: ReportOperation,
        expected_sequence: int,
    ) -> ServiceResult:
        raise NotImplementedError


class FileReportLifecycleStore:
    def __init__(
        self,
        session_store: ToolSessionStore,
        *,
        lock: LifecycleLock | None = None,
        operation_log_tail_limit: int = OPERATION_LOG_TAIL_LIMIT,
    ) -> None:
        self.session_store = session_store
        self.operation_log_tail_limit = operation_log_tail_limit
        self.lock = lock or self._build_default_lock(session_store)
        self._process_lock = asyncio.Lock()

    @asynccontextmanager
    async def _locked_write(self, thread_key: str):
        with self.lock.acquire(thread_key):
            transaction = getattr(self.session_store, "transaction", None)
            if transaction is None:
                yield
            else:
                async with transaction():
                    yield

    @classmethod
    def from_root(cls, root_dir: str | Path) -> "FileReportLifecycleStore":
        if os.name != "posix" or platform.system() != "Linux":
            raise RuntimeError("FileReportLifecycleStore.from_root requires Linux/POSIX file locking semantics.")
        session_store = FileSessionStore(root_dir)
        return cls(session_store)

    async def load_session(self, thread_id: str, owner_user_id: str) -> ReportSession:
        safe_thread_id = validate_thread_id(thread_id)
        safe_owner_user_id = validate_user_id(owner_user_id)
        payload = await self.session_store.load(self._session_key(safe_thread_id))
        if not payload:
            return ReportSession(thread_id=safe_thread_id, owner_user_id=safe_owner_user_id)
        session = ReportSession.model_validate(payload)
        self.check_permission(session, safe_owner_user_id, Permission.READ_SESSION)
        return session

    async def save_session(self, session: ReportSession, expected_sequence: int) -> None:
        thread_key = self._thread_key(session.thread_id)
        async with self._process_lock:
            async with self._locked_write(thread_key):
                current = await self.session_store.load(self._session_key(session.thread_id))
                if current:
                    current_session = ReportSession.model_validate(current)
                    self.check_permission(current_session, session.owner_user_id, Permission.WRITE_SESSION)
                    self._assert_sequence(current_session.sequence_number, expected_sequence)
                elif expected_sequence != 0:
                    raise LifecycleError(ErrorCode.PUBLISH_CONFLICT, "session sequence does not match.")
                next_session = session.model_copy(deep=True)
                next_session.sequence_number = (current_session.sequence_number if current else 0) + 1
                next_session.updated_at = utc_now_iso()
                await self.session_store.save(
                    self._session_key(session.thread_id), next_session.model_dump(mode="json")
                )

    async def save_artifact_index(
        self, thread_id: str, owner_user_id: str, artifact: ReportArtifact
    ) -> None:
        thread_key = self._thread_key(thread_id)
        async with self._process_lock:
            async with self._locked_write(thread_key):
                payload = await self.session_store.load(self._session_key(thread_id))
                if not payload:
                    raise LifecycleError(
                        ErrorCode.MISSING_ACTIVE_REPORT,
                        "session does not exist for artifact index update.",
                    )
                session = ReportSession.model_validate(payload)
                self.check_permission(session, owner_user_id, Permission.WRITE_ARTIFACT)
                existing = session.report_index.get(artifact.version_id)
                if existing is not None and existing != artifact:
                    raise LifecycleError(
                        ErrorCode.VERSION_CHAIN_INVALID,
                        "artifact version already exists with different content.",
                    )
                session.report_index[artifact.version_id] = artifact
                session.sequence_number += 1
                session.updated_at = utc_now_iso()
                await self.session_store.save(
                    self._session_key(thread_id), session.model_dump(mode="json")
                )

    async def load_artifact_index(
        self, thread_id: str, owner_user_id: str, report_id: str, version_id: str
    ) -> ReportArtifact:
        session = await self.load_session(thread_id, owner_user_id)
        artifact = session.report_index.get(version_id)
        if artifact is None or artifact.report_id != report_id:
            raise LifecycleError(ErrorCode.MISSING_ACTIVE_VERSION, "artifact version was not found.")
        return artifact

    async def load_structured_snapshot(
        self, thread_id: str, owner_user_id: str, snapshot_id: str
    ) -> StructuredInfoSnapshot:
        session = await self.load_session(thread_id, owner_user_id)
        revision = session.active_material_revision
        if revision is None or revision.structured_snapshot_id != snapshot_id:
            raise LifecycleError(ErrorCode.EVIDENCE_NOT_FOUND, "structured extraction snapshot is not active.")
        payload = await self.session_store.load(self._material_revision_key(thread_id, revision.revision_id))
        snapshot_payload = payload.get("structured_snapshot") if payload else None
        if not isinstance(snapshot_payload, dict):
            raise LifecycleError(ErrorCode.EVIDENCE_NOT_FOUND, "structured extraction snapshot was not found.")
        return StructuredInfoSnapshot.model_validate(snapshot_payload)

    async def atomic_upsert_evidence_batch(
        self,
        session: ReportSession,
        revision: MaterialRevision,
        evidence_items: list[EvidenceItem],
        structured_snapshot: StructuredInfoSnapshot | None = None,
        *,
        expected_memory_ids: list[str] | None = None,
        memory_sync_scope: dict[str, str | None] | None = None,
    ) -> tuple[list[str], list[str], ReportSession]:
        """Persist a batch of evidence artifacts before activating them in one session write."""
        thread_key = self._thread_key(session.thread_id)
        async with self._process_lock:
            async with self._locked_write(thread_key):
                payload = await self.session_store.load(self._session_key(session.thread_id))
                current_session = ReportSession.model_validate(payload) if payload else session
                self.check_permission(current_session, session.owner_user_id, Permission.INGEST_EVIDENCE)
                self._assert_sequence(current_session.sequence_number, session.sequence_number)
                if revision.evidence_ids != [item.evidence_id for item in evidence_items]:
                    raise ValueError("material revision evidence_ids do not match the evidence batch")
                if revision.structured_snapshot_id != (
                    structured_snapshot.snapshot_id if structured_snapshot is not None else None
                ):
                    raise ValueError("material revision structured snapshot does not match the batch")
                if (
                    current_session.active_material_revision is not None
                    and current_session.active_material_revision.revision_id == revision.revision_id
                ):
                    stored = await self.session_store.load(
                        self._material_revision_key(session.thread_id, revision.revision_id)
                    )
                    if _material_bundle_identity_from_payload(stored) != _material_bundle_identity(
                        revision, evidence_items, structured_snapshot
                    ):
                        raise ValueError("duplicate material revision ID has different content")
                    journal_id = f"memory-sync-{revision.revision_id}"
                    planned_ids = list(expected_memory_ids or [])
                    if journal_id not in current_session.memory_sync_journal:
                        current_session.memory_sync_journal[journal_id] = MemorySyncJournalEntry(
                            journal_id=journal_id,
                            material_revision_id=revision.revision_id,
                            status="pending",
                            expected_memory_ids=planned_ids,
                            **dict(memory_sync_scope or {}),
                        )
                        current_session.sequence_number += 1
                        current_session.updated_at = utc_now_iso()
                        await self.session_store.save(
                            self._session_key(session.thread_id),
                            current_session.model_dump(mode="json"),
                        )
                    elif (
                        expected_memory_ids is not None
                        and current_session.memory_sync_journal[journal_id].expected_memory_ids
                        != planned_ids
                    ):
                        raise ValueError("duplicate material revision has different expected memory IDs")
                    return [], list(revision.evidence_ids), current_session

                next_session = current_session.model_copy(deep=True)
                identity_to_id = {
                    self._evidence_identity(existing): existing_id
                    for existing_id, existing in sorted(next_session.evidence_index.items())
                }
                known_ids = dict(next_session.evidence_index)
                new_ids: list[str] = []
                duplicate_ids: list[str] = []
                pending: list[EvidenceItem] = []

                for evidence in evidence_items:
                    identity = self._evidence_identity(evidence)
                    existing_id = identity_to_id.get(identity)
                    if existing_id is not None:
                        if existing_id != evidence.evidence_id:
                            raise ValueError(
                                "evidence identity must use its deterministic evidence_id"
                            )
                        duplicate_ids.append(existing_id)
                        continue
                    colliding = known_ids.get(evidence.evidence_id)
                    if colliding is not None:
                        raise ValueError(
                            f"evidence_id already belongs to a different source identity: {evidence.evidence_id}"
                        )
                    identity_to_id[identity] = evidence.evidence_id
                    known_ids[evidence.evidence_id] = evidence
                    pending.append(evidence)
                    new_ids.append(evidence.evidence_id)

                revision_payload = {
                    "revision": revision.model_dump(mode="json"),
                    "evidence": [item.model_dump(mode="json") for item in evidence_items],
                    "structured_snapshot": (
                        structured_snapshot.model_dump(mode="json") if structured_snapshot is not None else None
                    ),
                }
                await self.session_store.save(
                    self._material_revision_key(session.thread_id, revision.revision_id),
                    revision_payload,
                )

                next_session.evidence_index = known_ids
                next_session.active_material_revision = revision
                journal_id = f"memory-sync-{revision.revision_id}"
                existing_journal = next_session.memory_sync_journal.get(journal_id)
                if existing_journal is None:
                    next_session.memory_sync_journal[journal_id] = MemorySyncJournalEntry(
                        journal_id=journal_id,
                        material_revision_id=revision.revision_id,
                        status="pending",
                        expected_memory_ids=list(expected_memory_ids or []),
                        **dict(memory_sync_scope or {}),
                    )
                elif existing_journal.material_revision_id != revision.revision_id:
                    raise ValueError("memory sync journal ID belongs to another revision")
                elif (
                    expected_memory_ids is not None
                    and existing_journal.expected_memory_ids != list(expected_memory_ids)
                ):
                    raise ValueError("memory sync journal expected IDs do not match")
                next_session.sequence_number = current_session.sequence_number + 1
                next_session.updated_at = utc_now_iso()
                await self.session_store.save(
                    self._session_key(session.thread_id),
                    next_session.model_dump(mode="json"),
                )
                return new_ids, duplicate_ids, next_session

    async def load_evidence(self, thread_id: str, owner_user_id: str, evidence_id: str) -> EvidenceItem:
        session = await self.load_session(thread_id, owner_user_id)
        evidence = session.evidence_index.get(evidence_id)
        if evidence is None:
            raise LifecycleError(ErrorCode.EVIDENCE_NOT_FOUND, "evidence was not found.")
        return evidence

    async def load_material_revision_bundle(
        self,
        thread_id: str,
        owner_user_id: str,
        revision_id: str,
    ) -> dict[str, object]:
        session = await self.load_session(thread_id, owner_user_id)
        if revision_id not in {
            entry.material_revision_id for entry in session.memory_sync_journal.values()
        }:
            raise LifecycleError(
                ErrorCode.EVIDENCE_NOT_FOUND,
                "material revision is not referenced by the session journal",
            )
        payload = await self.session_store.load(
            self._material_revision_key(thread_id, revision_id)
        )
        if not payload:
            raise LifecycleError(
                ErrorCode.EVIDENCE_NOT_FOUND,
                "material revision bundle was not found",
            )
        MaterialRevision.model_validate(payload.get("revision"))
        return payload

    async def pending_memory_sync_journals(
        self, thread_id: str, owner_user_id: str
    ) -> list[MemorySyncJournalEntry]:
        session = await self.load_session(thread_id, owner_user_id)
        return [
            entry
            for entry in session.memory_sync_journal.values()
            if entry.status != "completed"
        ]

    async def claim_memory_sync_journal(
        self,
        thread_id: str,
        owner_user_id: str,
        journal_id: str,
        *,
        lease_id: str,
        lease_seconds: int = 120,
    ) -> MemorySyncJournalEntry | None:
        if not lease_id.strip():
            raise ValueError("lease_id is required")
        if lease_seconds < 1:
            raise ValueError("lease_seconds must be positive")
        thread_key = self._thread_key(thread_id)
        now = datetime.now(UTC)
        async with self._process_lock:
            async with self._locked_write(thread_key):
                payload = await self.session_store.load(self._session_key(thread_id))
                if not payload:
                    raise LifecycleError(ErrorCode.MISSING_ACTIVE_REPORT, "session was not found")
                session = ReportSession.model_validate(payload)
                self.check_permission(session, owner_user_id, Permission.WRITE_SESSION)
                entry = session.memory_sync_journal.get(journal_id)
                if entry is None:
                    raise LifecycleError(ErrorCode.EVIDENCE_NOT_FOUND, "memory sync journal was not found")
                if entry.status == "completed":
                    return None
                if bool(entry.lease_id) != bool(entry.lease_expires_at):
                    raise ValueError("memory sync lease ID and expiry must be set together")
                if entry.lease_id and entry.lease_id != lease_id:
                    expires_at = self._parse_memory_sync_lease_expiry(entry.lease_expires_at)
                    if expires_at > now:
                        return None
                claimed = entry.model_copy(update={
                    "lease_id": lease_id,
                    "lease_expires_at": (now + timedelta(seconds=lease_seconds)).isoformat(),
                    "updated_at": utc_now_iso(),
                })
                session.memory_sync_journal[journal_id] = claimed
                session.sequence_number += 1
                session.updated_at = utc_now_iso()
                await self.session_store.save(
                    self._session_key(thread_id), session.model_dump(mode="json")
                )
                return claimed

    async def renew_memory_sync_journal_lease(
        self,
        thread_id: str,
        owner_user_id: str,
        journal_id: str,
        *,
        lease_id: str,
        lease_seconds: int = 120,
    ) -> MemorySyncJournalEntry:
        """Extend an unexpired lease while preserving lease fencing semantics."""
        if not lease_id.strip():
            raise ValueError("lease_id is required")
        if lease_seconds < 1:
            raise ValueError("lease_seconds must be positive")
        thread_key = self._thread_key(thread_id)
        now = datetime.now(UTC)
        async with self._process_lock:
            async with self._locked_write(thread_key):
                payload = await self.session_store.load(self._session_key(thread_id))
                if not payload:
                    raise LifecycleError(ErrorCode.MISSING_ACTIVE_REPORT, "session was not found")
                session = ReportSession.model_validate(payload)
                self.check_permission(session, owner_user_id, Permission.WRITE_SESSION)
                entry = session.memory_sync_journal.get(journal_id)
                if entry is None:
                    raise LifecycleError(ErrorCode.EVIDENCE_NOT_FOUND, "memory sync journal was not found")
                if entry.status == "completed":
                    raise LifecycleError(ErrorCode.PUBLISH_CONFLICT, "completed memory sync cannot renew a lease")
                if entry.lease_id != lease_id:
                    raise LifecycleError(ErrorCode.PUBLISH_CONFLICT, "memory sync lease is not owned by caller")
                expires_at = self._parse_memory_sync_lease_expiry(entry.lease_expires_at)
                if expires_at <= now:
                    raise LifecycleError(ErrorCode.PUBLISH_CONFLICT, "memory sync lease has expired")
                renewed = entry.model_copy(update={
                    "lease_expires_at": (now + timedelta(seconds=lease_seconds)).isoformat(),
                    "updated_at": utc_now_iso(),
                })
                session.memory_sync_journal[journal_id] = renewed
                session.sequence_number += 1
                session.updated_at = utc_now_iso()
                await self.session_store.save(
                    self._session_key(thread_id), session.model_dump(mode="json")
                )
                return renewed

    async def update_memory_sync_journal(
        self,
        thread_id: str,
        owner_user_id: str,
        journal_id: str,
        *,
        status: str,
        expected_memory_ids: list[str],
        stale_memory_ids: list[str] | None = None,
        memory_sequence: int | None = None,
        indexed_sequence: int | None = None,
        vector_uri: str | None = None,
        last_error: str | None = None,
        lease_id: str | None = None,
    ) -> ReportSession:
        allowed = {
            "pending": {"pending"},
            "failed": {"pending", "failed", "memory_committed", "indexed"},
            "memory_committed": {"pending", "failed", "memory_committed"},
            "indexed": {"memory_committed", "indexed"},
            "completed": {"indexed", "completed"},
        }
        if status not in allowed:
            raise ValueError(f"invalid memory sync status: {status}")
        thread_key = self._thread_key(thread_id)
        async with self._process_lock:
            async with self._locked_write(thread_key):
                payload = await self.session_store.load(self._session_key(thread_id))
                if not payload:
                    raise LifecycleError(ErrorCode.MISSING_ACTIVE_REPORT, "session was not found")
                session = ReportSession.model_validate(payload)
                self.check_permission(session, owner_user_id, Permission.WRITE_SESSION)
                entry = session.memory_sync_journal.get(journal_id)
                if entry is None:
                    raise LifecycleError(ErrorCode.EVIDENCE_NOT_FOUND, "memory sync journal was not found")
                if lease_id is not None and entry.lease_id != lease_id:
                    raise LifecycleError(ErrorCode.PUBLISH_CONFLICT, "memory sync lease is not owned by caller")
                if lease_id is not None:
                    expires_at = self._parse_memory_sync_lease_expiry(entry.lease_expires_at)
                    if expires_at <= datetime.now(UTC):
                        raise LifecycleError(ErrorCode.PUBLISH_CONFLICT, "memory sync lease has expired")
                if list(expected_memory_ids) != entry.expected_memory_ids:
                    raise LifecycleError(
                        ErrorCode.SCHEMA_MISMATCH,
                        "memory sync expected IDs are immutable",
                    )
                if entry.status not in allowed[status]:
                    raise LifecycleError(
                        ErrorCode.SCHEMA_MISMATCH,
                        f"invalid memory sync transition: {entry.status} -> {status}",
                    )
                session.memory_sync_journal[journal_id] = entry.model_copy(
                    update={
                        "status": status,
                        "expected_memory_ids": list(expected_memory_ids),
                        "stale_memory_ids": (
                            list(stale_memory_ids)
                            if stale_memory_ids is not None
                            else entry.stale_memory_ids
                        ),
                        "memory_sequence": memory_sequence,
                        "indexed_sequence": indexed_sequence,
                        "vector_uri": vector_uri,
                        "last_error": last_error,
                        "lease_id": None if status in {"completed", "failed"} else entry.lease_id,
                        "lease_expires_at": None if status in {"completed", "failed"} else entry.lease_expires_at,
                        "attempts": entry.attempts + 1,
                        "updated_at": utc_now_iso(),
                    }
                )
                session.sequence_number += 1
                session.updated_at = utc_now_iso()
                await self.session_store.save(
                    self._session_key(thread_id), session.model_dump(mode="json")
                )
                return session

    @staticmethod
    def _parse_memory_sync_lease_expiry(value: str | None) -> datetime:
        if value is None:
            raise ValueError("memory sync lease expiry is required")
        expires_at = datetime.fromisoformat(value)
        if expires_at.tzinfo is None:
            raise ValueError("memory sync lease timestamp must be timezone-aware")
        return expires_at.astimezone(UTC)

    async def atomic_publish(
        self,
        session: ReportSession,
        artifact: ReportArtifact,
        operation: ReportOperation,
        expected_sequence: int,
    ) -> ServiceResult:
        thread_key = self._thread_key(session.thread_id)
        try:
            async with self._process_lock:
                async with self._locked_write(thread_key):
                    current_payload = await self.session_store.load(self._session_key(session.thread_id))
                    current_session = ReportSession.model_validate(current_payload) if current_payload else session
                    self.check_permission(current_session, session.owner_user_id, Permission.PUBLISH_VERSION)
                    self._assert_sequence(current_session.sequence_number, expected_sequence)
                    self.validate_version_chain(current_session, artifact)

                    next_sequence = current_session.sequence_number + 1
                    published_artifact = self._snapshot_artifact_files(
                        session.thread_id,
                        artifact.model_copy(update={"status": ArtifactStatus.PUBLISHED}),
                    )
                    published_operation = operation.model_copy(
                        update={
                            "session_sequence": next_sequence,
                            "status": OperationStatus.SUCCEEDED,
                            "target_report_id": artifact.report_id,
                            "target_version_id": artifact.version_id,
                            "result_ref": self._artifact_key(
                                session.thread_id, artifact.report_id, artifact.version_id
                            ),
                            "finished_at": utc_now_iso(),
                        },
                        deep=True,
                    )
                    next_session = current_session.model_copy(deep=True)
                    next_session.active_report_id = published_artifact.report_id
                    next_session.active_version_id = published_artifact.version_id
                    next_session.report_index[published_artifact.version_id] = published_artifact
                    next_session.operation_index[published_operation.operation_id] = published_operation
                    next_session.operation_count += 1
                    next_session.sequence_number = next_sequence
                    next_session.updated_at = utc_now_iso()
                    next_session.operation_log_tail = [*next_session.operation_log_tail, published_operation][
                        -self.operation_log_tail_limit :
                    ]
                    try:
                        await self.session_store.save(
                            self._artifact_key(
                                session.thread_id,
                                published_artifact.report_id,
                                published_artifact.version_id,
                            ),
                            published_artifact.model_dump(mode="json"),
                        )
                        await self.session_store.save(
                            self._session_key(session.thread_id), next_session.model_dump(mode="json")
                        )
                    except Exception:
                        self._remove_artifact_snapshot(published_artifact)
                        raise
                    return ServiceResult(
                        status="succeeded",
                        data={
                            "active_report_id": published_artifact.report_id,
                            "active_version_id": published_artifact.version_id,
                            "session_sequence": next_sequence,
                        },
                        gate_results=[
                            QualityGateResult(gate="publish", passed=True, message="artifact published atomically")
                        ],
                    )
        except (BlockingIOError, LifecycleError) as exc:
            error_code = exc.error_code if isinstance(exc, LifecycleError) else ErrorCode.PUBLISH_CONFLICT
            error_details = exc.error_details if isinstance(exc, LifecycleError) else {"gate": "publish", "provider_error_code": "lock_busy"}
            message = str(exc) if str(exc) else "lifecycle publish lock is busy."
            return ServiceResult(
                status="failed",
                error_code=error_code,
                error_details=sanitize_error_details(error_details),
                message=message,
                gate_results=[
                    QualityGateResult(
                        gate="publish",
                        passed=False,
                        message=message,
                        error_code=error_code,
                        error_details=sanitize_error_details(error_details),
                    )
                ],
            )

    def check_permission(self, session: ReportSession, owner_user_id: str, permission: Permission) -> None:
        safe_owner_user_id = validate_user_id(owner_user_id)
        if session.owner_user_id != safe_owner_user_id:
            raise LifecycleError(
                ErrorCode.PERMISSION_DENIED,
                "session owner does not match requested user.",
                error_details={"gate": "permission", "resource_ref": session.thread_id},
            )
        _ = permission

    def validate_version_chain(self, session: ReportSession, candidate: ReportArtifact) -> None:
        existing = {
            version_id: artifact
            for version_id, artifact in session.report_index.items()
            if artifact.report_id == candidate.report_id
        }
        if candidate.version_id in existing:
            raise LifecycleError(ErrorCode.VERSION_CHAIN_INVALID, "version_id already exists.")
        if candidate.parent_version_id is None and existing:
            raise LifecycleError(ErrorCode.VERSION_CHAIN_INVALID, "non-initial version requires parent_version_id.")
        if candidate.parent_version_id is not None and candidate.parent_version_id not in existing:
            raise LifecycleError(ErrorCode.VERSION_CHAIN_INVALID, "parent_version_id does not exist.")

        graph = dict(existing)
        graph[candidate.version_id] = candidate
        seen: set[str] = set()
        cursor: str | None = candidate.version_id
        while cursor is not None:
            if len(seen) >= VERSION_CHAIN_MAX_DEPTH:
                raise LifecycleError(ErrorCode.VERSION_CHAIN_INVALID, "version chain exceeds max depth.")
            if cursor in seen:
                raise LifecycleError(ErrorCode.VERSION_CHAIN_INVALID, "version chain contains a cycle.")
            seen.add(cursor)
            artifact = graph.get(cursor)
            if artifact is None:
                raise LifecycleError(ErrorCode.VERSION_CHAIN_INVALID, "version chain references a missing version.")
            cursor = artifact.parent_version_id

    def _assert_sequence(self, current_sequence: int, expected_sequence: int) -> None:
        if current_sequence != expected_sequence:
            raise LifecycleError(
                ErrorCode.PUBLISH_CONFLICT,
                "session sequence does not match expected_sequence.",
                error_details={"gate": "publish", "provider_error_code": "sequence_mismatch"},
            )

    def _thread_key(self, thread_id: str) -> str:
        return escape_key_component(validate_thread_id(thread_id))

    def _session_key(self, thread_id: str) -> str:
        return f"{REPORT_LIFECYCLE_ROOT_KEY}/{self._thread_key(thread_id)}/session"

    def _artifact_key(self, thread_id: str, report_id: str, version_id: str) -> str:
        return (
            f"{REPORT_LIFECYCLE_ROOT_KEY}/{self._thread_key(thread_id)}/artifacts/"
            f"{escape_key_component(report_id)}/{escape_key_component(version_id)}"
        )

    def _operation_key(self, thread_id: str, operation_id: str) -> str:
        return f"{REPORT_LIFECYCLE_ROOT_KEY}/{self._thread_key(thread_id)}/operations/{escape_key_component(operation_id)}"

    def _evidence_key(self, thread_id: str, evidence_id: str) -> str:
        return f"{REPORT_LIFECYCLE_ROOT_KEY}/{self._thread_key(thread_id)}/evidence/{escape_key_component(evidence_id)}"

    def _snapshot_artifact_files(self, thread_id: str, artifact: ReportArtifact) -> ReportArtifact:
        root_dir = getattr(self.session_store, "root_dir", None)
        if root_dir is None:
            return artifact
        target_dir = (
            Path(root_dir)
            / REPORT_LIFECYCLE_ROOT_KEY
            / self._thread_key(thread_id)
            / "version_files"
            / escape_key_component(artifact.report_id)
            / escape_key_component(artifact.version_id)
        )
        updates: dict[str, object] = {}
        for field_name in (
            "writer_artifact_ref",
            "generated_data_path",
            "report_draft_path",
            "final_report_path",
            "retrieval_manifest_ref",
        ):
            source_value = getattr(artifact, field_name)
            if not source_value:
                continue
            # URI references are owned by an external artifact service and are
            # already immutable outside this file store. Local paths must be
            # snapshotted; silently retaining a missing path would make the
            # published version depend on mutable working output.
            if "://" in str(source_value):
                continue
            source = Path(source_value).expanduser().resolve()
            if not source.is_file():
                raise FileNotFoundError(
                    f"published artifact source does not exist: {source}"
                )
            target_dir.mkdir(parents=True, exist_ok=True)
            target = target_dir / f"{field_name}{source.suffix}"
            temporary = target.with_name(f".{target.name}.tmp")
            shutil.copyfile(source, temporary)
            temporary.replace(target)
            updates[field_name] = str(target)
        if "final_report_path" in updates:
            updates["download_ref"] = None
        return artifact.model_copy(update=updates)

    def _remove_artifact_snapshot(self, artifact: ReportArtifact) -> None:
        for value in (
            artifact.writer_artifact_ref,
            artifact.generated_data_path,
            artifact.report_draft_path,
            artifact.final_report_path,
            artifact.retrieval_manifest_ref,
        ):
            if not value or "://" in str(value):
                continue
            path = Path(value)
            if REPORT_LIFECYCLE_ROOT_KEY not in path.parts or "version_files" not in path.parts:
                continue
            path.unlink(missing_ok=True)

    def _structured_snapshot_key(self, thread_id: str, snapshot_id: str) -> str:
        return (
            f"{REPORT_LIFECYCLE_ROOT_KEY}/{self._thread_key(thread_id)}/structured_snapshots/"
            f"{escape_key_component(snapshot_id)}"
        )

    def _material_revision_key(self, thread_id: str, revision_id: str) -> str:
        return (
            f"{REPORT_LIFECYCLE_ROOT_KEY}/{self._thread_key(thread_id)}/material_revisions/"
            f"{escape_key_component(revision_id)}"
        )

    @staticmethod
    def _evidence_identity(evidence: EvidenceItem) -> tuple[str, str, str, str | None]:
        source_type = (
            evidence.source_type.value
            if hasattr(evidence.source_type, "value")
            else str(evidence.source_type)
        )
        return source_type, evidence.source_ref, evidence.content_hash, evidence.corpus_id

    @staticmethod
    def _build_default_lock(session_store: ToolSessionStore) -> LifecycleLock:
        root_dir = getattr(session_store, "root_dir", None)
        if root_dir is None:
            raise TypeError("FileReportLifecycleStore requires an explicit LifecycleLock for non-file stores.")
        return PosixFileLifecycleLock(Path(root_dir) / ".locks")


def _material_bundle_identity(
    revision: MaterialRevision,
    evidence_items: list[EvidenceItem],
    structured_snapshot: StructuredInfoSnapshot | None,
) -> dict[str, object]:
    return {
        "revision": revision.model_dump(mode="json", exclude={"created_at"}),
        "evidence": [item.model_dump(mode="json", exclude={"created_at"}) for item in evidence_items],
        "structured_snapshot": (
            structured_snapshot.model_dump(mode="json", exclude={"created_at"})
            if structured_snapshot is not None
            else None
        ),
    }


def _material_bundle_identity_from_payload(payload: object) -> dict[str, object] | None:
    if not isinstance(payload, dict):
        return None
    revision_payload = payload.get("revision")
    evidence_payload = payload.get("evidence")
    snapshot_payload = payload.get("structured_snapshot")
    if not isinstance(revision_payload, dict) or not isinstance(evidence_payload, list):
        return None
    try:
        revision = MaterialRevision.model_validate(revision_payload)
        evidence = [EvidenceItem.model_validate(item) for item in evidence_payload]
        snapshot = (
            StructuredInfoSnapshot.model_validate(snapshot_payload)
            if isinstance(snapshot_payload, dict)
            else None
        )
    except Exception:
        return None
    return _material_bundle_identity(revision, evidence, snapshot)
