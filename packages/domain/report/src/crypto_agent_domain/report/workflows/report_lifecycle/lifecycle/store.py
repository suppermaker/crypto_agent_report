from __future__ import annotations

import os
import platform
import asyncio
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
    OperationStatus,
    Permission,
    QualityGateResult,
    ReportArtifact,
    ReportOperation,
    ReportSession,
    ServiceResult,
    utc_now_iso,
)


class ReportLifecycleStoreProtocol(Protocol):
    async def load_session(self, thread_id: str, owner_user_id: str) -> ReportSession:
        raise NotImplementedError

    async def save_session(self, session: ReportSession, expected_sequence: int) -> None:
        raise NotImplementedError

    async def save_artifact_index(self, thread_id: str, artifact: ReportArtifact) -> None:
        raise NotImplementedError

    async def load_artifact_index(self, thread_id: str, report_id: str, version_id: str) -> ReportArtifact:
        raise NotImplementedError

    async def save_evidence(self, thread_id: str, evidence: EvidenceItem) -> None:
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
            with self.lock.acquire(thread_key):
                current = await self.session_store.load(self._session_key(session.thread_id))
                if current:
                    current_session = ReportSession.model_validate(current)
                    self.check_permission(current_session, session.owner_user_id, Permission.WRITE_SESSION)
                    self._assert_sequence(current_session.sequence_number, expected_sequence)
                elif expected_sequence != 0:
                    raise LifecycleError(ErrorCode.PUBLISH_CONFLICT, "session sequence does not match.")
                await self.session_store.save(self._session_key(session.thread_id), session.model_dump(mode="json"))

    async def save_artifact_index(self, thread_id: str, artifact: ReportArtifact) -> None:
        validate_thread_id(thread_id)
        await self.session_store.save(self._artifact_key(thread_id, artifact.report_id, artifact.version_id), artifact.model_dump(mode="json"))

    async def load_artifact_index(self, thread_id: str, report_id: str, version_id: str) -> ReportArtifact:
        validate_thread_id(thread_id)
        payload = await self.session_store.load(self._artifact_key(thread_id, report_id, version_id))
        if not payload:
            raise LifecycleError(ErrorCode.MISSING_ACTIVE_VERSION, "artifact version was not found.")
        return ReportArtifact.model_validate(payload)

    async def save_evidence(self, thread_id: str, evidence: EvidenceItem) -> None:
        validate_thread_id(thread_id)
        await self.session_store.save(self._evidence_key(thread_id, evidence.evidence_id), evidence.model_dump(mode="json"))

    async def upsert_evidence(
        self,
        session: ReportSession,
        evidence: EvidenceItem,
    ) -> tuple[str, bool, ReportSession]:
        thread_key = self._thread_key(session.thread_id)
        async with self._process_lock:
            with self.lock.acquire(thread_key):
                payload = await self.session_store.load(self._session_key(session.thread_id))
                current_session = ReportSession.model_validate(payload) if payload else session
                self.check_permission(current_session, session.owner_user_id, Permission.INGEST_EVIDENCE)
                for existing_id, existing in current_session.evidence_index.items():
                    if existing.content_hash == evidence.content_hash:
                        return existing_id, True, current_session

                current_session.evidence_index[evidence.evidence_id] = evidence
                current_session.updated_at = utc_now_iso()
                await self.session_store.save(self._evidence_key(session.thread_id, evidence.evidence_id), evidence.model_dump(mode="json"))
                await self.session_store.save(self._session_key(session.thread_id), current_session.model_dump(mode="json"))
                return evidence.evidence_id, False, current_session

    async def load_evidence(self, thread_id: str, evidence_id: str) -> EvidenceItem:
        validate_thread_id(thread_id)
        payload = await self.session_store.load(self._evidence_key(thread_id, evidence_id))
        if not payload:
            raise LifecycleError(ErrorCode.EVIDENCE_NOT_FOUND, "evidence was not found.")
        return EvidenceItem.model_validate(payload)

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
                with self.lock.acquire(thread_key):
                    current_payload = await self.session_store.load(self._session_key(session.thread_id))
                    current_session = ReportSession.model_validate(current_payload) if current_payload else session
                    self.check_permission(current_session, session.owner_user_id, Permission.PUBLISH_VERSION)
                    self._assert_sequence(current_session.sequence_number, expected_sequence)
                    self.validate_version_chain(current_session, artifact)

                    next_sequence = current_session.sequence_number + 1
                    operation.session_sequence = next_sequence
                    operation.status = OperationStatus.SUCCEEDED
                    operation.target_report_id = artifact.report_id
                    operation.target_version_id = artifact.version_id
                    operation.result_ref = self._artifact_key(session.thread_id, artifact.report_id, artifact.version_id)
                    operation.finished_at = utc_now_iso()

                    published_artifact = artifact.model_copy(update={"status": ArtifactStatus.PUBLISHED})
                    await self.session_store.save(
                        self._artifact_key(session.thread_id, published_artifact.report_id, published_artifact.version_id),
                        published_artifact.model_dump(mode="json"),
                    )
                    await self.session_store.save(
                        self._operation_key(session.thread_id, operation.operation_id),
                        operation.model_dump(mode="json"),
                    )

                    current_session.active_report_id = published_artifact.report_id
                    current_session.active_version_id = published_artifact.version_id
                    current_session.report_index[published_artifact.version_id] = published_artifact
                    current_session.operation_count += 1
                    current_session.sequence_number = next_sequence
                    current_session.updated_at = utc_now_iso()
                    current_session.operation_log_tail = [*current_session.operation_log_tail, operation][
                        -self.operation_log_tail_limit :
                    ]
                    await self.session_store.save(self._session_key(session.thread_id), current_session.model_dump(mode="json"))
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

    @staticmethod
    def _build_default_lock(session_store: ToolSessionStore) -> LifecycleLock:
        root_dir = getattr(session_store, "root_dir", None)
        if root_dir is None:
            raise TypeError("FileReportLifecycleStore requires an explicit LifecycleLock for non-file stores.")
        return PosixFileLifecycleLock(Path(root_dir) / ".locks")
