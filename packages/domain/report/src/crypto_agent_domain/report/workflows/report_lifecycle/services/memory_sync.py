from __future__ import annotations

import asyncio
import hashlib
import logging
import uuid
from pathlib import Path
from typing import Any

from crypto_agent_domain.report.domain.report_memory import MemoryNamespace, ReportMemoryService, ReportMemoryVectorIndex
from crypto_agent_domain.report.domain.report_memory.material_facts import derive_field_provenance, plan_material_records
from crypto_agent_domain.report.integrations import build_default_report_client_provider
from ..lifecycle.store import FileReportLifecycleStore
from ..lifecycle.types import MemorySyncJournalEntry, ReportSession

LOGGER = logging.getLogger("crypto_agent.report.memory_sync")


class MaterialMemorySyncCoordinator:
    """Reconciles lifecycle journal entries after crashes, before state hydration."""

    def __init__(self, lifecycle_store: FileReportLifecycleStore, cfg: dict[str, Any]):
        self.lifecycle_store = lifecycle_store
        self.cfg = cfg

    async def reconcile(self, session: ReportSession) -> ReportSession:
        pending = await self.lifecycle_store.pending_memory_sync_journals(session.thread_id, session.owner_user_id)
        for entry in pending:
            lease_id = f"reconcile-{uuid.uuid4().hex}"
            lease_seconds = self._lease_seconds()
            claimed = await self.lifecycle_store.claim_memory_sync_journal(
                session.thread_id, session.owner_user_id, entry.journal_id,
                lease_id=lease_id, lease_seconds=lease_seconds,
            )
            if claimed is None:
                latest = await self.lifecycle_store.load_session(
                    session.thread_id, session.owner_user_id
                )
                if latest.memory_sync_journal[entry.journal_id].status == "completed":
                    continue
                raise RuntimeError(
                    f"memory sync journal is owned by another reconciler: {entry.journal_id}"
                )
            try:
                await self._reconcile_entry(session, claimed, lease_id)
            except Exception as exc:
                LOGGER.exception("memory sync reconciliation failed before completion", extra={"journal_id": entry.journal_id})
                latest = (await self.lifecycle_store.load_session(session.thread_id, session.owner_user_id)).memory_sync_journal[entry.journal_id]
                if latest.lease_id == lease_id:
                    await self.lifecycle_store.update_memory_sync_journal(
                        session.thread_id, session.owner_user_id, entry.journal_id,
                        status="failed", expected_memory_ids=entry.expected_memory_ids,
                        memory_sequence=latest.memory_sequence, indexed_sequence=latest.indexed_sequence,
                        vector_uri=latest.vector_uri, last_error=str(exc), lease_id=lease_id,
                    )
                raise
        return await self.lifecycle_store.load_session(session.thread_id, session.owner_user_id)

    async def _reconcile_entry(
        self,
        session: ReportSession,
        entry: MemorySyncJournalEntry,
        lease_id: str,
    ) -> None:
        bundle = await self.lifecycle_store.load_material_revision_bundle(
            session.thread_id, session.owner_user_id, entry.material_revision_id
        )
        revision = bundle["revision"]
        if entry.planner_version != "material-facts-v1":
            raise ValueError(f"unsupported material fact planner: {entry.planner_version}")
        if not entry.tenant_id or not entry.owner_user_id or not entry.thread_id:
            raise ValueError(f"memory sync journal has incomplete identity scope: {entry.journal_id}")
        if entry.owner_user_id != session.owner_user_id or entry.thread_id != session.thread_id:
            raise PermissionError(f"memory sync journal identity does not match session: {entry.journal_id}")
        namespace = MemoryNamespace(
            tenant_id=entry.tenant_id,
            owner_user_id=entry.owner_user_id,
            thread_id=entry.thread_id,
            report_id=entry.report_id,
            version_id=entry.version_id,
        )
        # The lifecycle store may be physically scoped (tenant/user).  Reuse its
        # session store instead of rebuilding one from the unscoped config root;
        # otherwise reconciliation can commit authoritative memories into a
        # different namespace than the journal that triggered it.
        service = ReportMemoryService(self.lifecycle_store.session_store)
        records = plan_material_records(
            service,
            namespace,
            {
                "key_info": revision.get("key_info") or {},
                "core_info": revision.get("core_info") or {},
                "system_key_info_chapter2": revision.get("system_key_info_chapter2") or {},
                "assessment_object_registry": revision.get("assessment_object_registry") or {},
            },
            source_refs=sorted(str(item.get("source_ref")) for item in revision.get("sources") or [] if isinstance(item, dict) and item.get("source_ref")),
            evidence_ids=[str(item) for item in revision.get("evidence_ids") or []],
            field_provenance=derive_field_provenance(
                {
                    "key_info": revision.get("key_info") or {},
                    "core_info": revision.get("core_info") or {},
                    "system_key_info_chapter2": revision.get("system_key_info_chapter2") or {},
                    "assessment_object_registry": revision.get("assessment_object_registry") or {},
                },
                bundle.get("structured_snapshot"),
                revision.get("sources") or [],
                bundle.get("evidence") or [],
            ),
        )
        expected = [r.memory_id for r in records]
        if expected != entry.expected_memory_ids:
            raise ValueError(f"memory sync expected IDs changed for {entry.journal_id}")
        operation_id = "memory-sync-" + hashlib.sha256(f"{namespace.namespace_id}:{entry.material_revision_id}".encode()).hexdigest()[:24]
        operation = await service.begin_sync(
            namespace,
            operation_id=operation_id,
            material_revision_id=entry.material_revision_id,
            expected_memory_ids=expected,
        )
        try:
            if entry.status in {"pending", "failed"}:
                if operation.status not in {"indexed", "completed"}:
                    await service.write_batch(
                        namespace, records, source_event_ids=[entry.material_revision_id]
                    )
                state = await service.load_state(namespace)
                operation = state.sync_operations[operation_id]
                memory_sequence = operation.memory_sequence or state.sequence_number
                if operation.status not in {"indexed", "completed"}:
                    await service.advance_sync(
                        namespace, operation_id, "memory_committed",
                        memory_sequence=memory_sequence,
                    )
                await self.lifecycle_store.update_memory_sync_journal(session.thread_id, session.owner_user_id, entry.journal_id, status="memory_committed", expected_memory_ids=expected, memory_sequence=memory_sequence, lease_id=lease_id)
                entry = entry.model_copy(update={
                    "status": "memory_committed", "memory_sequence": memory_sequence,
                })
                if operation.status in {"indexed", "completed"}:
                    if not operation.vector_uri or operation.indexed_sequence != memory_sequence:
                        raise RuntimeError("authoritative sync operation has invalid indexed state")
                    await self.lifecycle_store.update_memory_sync_journal(
                        session.thread_id, session.owner_user_id, entry.journal_id,
                        status="indexed", expected_memory_ids=expected,
                        memory_sequence=memory_sequence,
                        indexed_sequence=memory_sequence,
                        vector_uri=operation.vector_uri, lease_id=lease_id,
                    )
                    entry = entry.model_copy(update={
                        "status": "indexed", "memory_sequence": memory_sequence,
                        "indexed_sequence": memory_sequence,
                        "vector_uri": operation.vector_uri,
                    })
            if entry.status in {"memory_committed", "indexed"}:
                state = await service.load_state(namespace)
                # The memory authority can legitimately advance after the batch
                # commit.  The journal records the generation of the derived
                # index, so recovery rebuilds from the current generation rather
                # than wedging forever on an obsolete sequence number.
                if (
                    entry.status == "indexed"
                    and entry.vector_uri
                    and entry.indexed_sequence == state.sequence_number
                ):
                    provider = self.cfg.get("report_client_provider") or build_default_report_client_provider()
                    runtime = self.cfg.get("memory_vector_runtime") or provider.build_memory_vector_store_runtime()
                    index = ReportMemoryVectorIndex(runtime, self._vector_root())
                    index.validate(namespace, entry.vector_uri)
                    if operation.status != "completed":
                        await service.advance_sync(namespace, operation_id, "completed", memory_sequence=state.sequence_number, indexed_sequence=state.sequence_number, vector_uri=entry.vector_uri)
                    await self._append_activation_event(
                        service, namespace, entry, operation_id, expected,
                        [str(item) for item in revision.get("evidence_ids") or []],
                    )
                    await self.lifecycle_store.update_memory_sync_journal(session.thread_id, session.owner_user_id, entry.journal_id, status="completed", expected_memory_ids=expected, memory_sequence=state.sequence_number, indexed_sequence=state.sequence_number, vector_uri=entry.vector_uri, lease_id=lease_id)
                    return
                operation = await service.advance_sync(
                    namespace, operation_id, "memory_committed",
                    memory_sequence=state.sequence_number,
                )
                provider = self.cfg.get("report_client_provider") or build_default_report_client_provider()
                runtime = self.cfg.get("memory_vector_runtime") or provider.build_memory_vector_store_runtime()
                index = ReportMemoryVectorIndex(runtime, self._vector_root())
                vector_uri = await self._rebuild_with_lease_heartbeat(
                    index, namespace, list(state.records.values()),
                    f"memory-seq-{state.sequence_number}-{lease_id}", session, entry, lease_id,
                )
                state_after_index = await service.load_state(namespace)
                if state_after_index.sequence_number != state.sequence_number:
                    raise RuntimeError("memory state changed while rebuilding vector index")
                await service.advance_sync(namespace, operation_id, "indexed", memory_sequence=state.sequence_number, indexed_sequence=state.sequence_number, vector_uri=vector_uri)
                await self.lifecycle_store.update_memory_sync_journal(session.thread_id, session.owner_user_id, entry.journal_id, status="indexed", expected_memory_ids=expected, memory_sequence=state.sequence_number, indexed_sequence=state.sequence_number, vector_uri=vector_uri, lease_id=lease_id)
                await service.advance_sync(namespace, operation_id, "completed", memory_sequence=state.sequence_number, indexed_sequence=state.sequence_number, vector_uri=vector_uri)
                await self._append_activation_event(
                    service, namespace, entry, operation_id, expected,
                    [str(item) for item in revision.get("evidence_ids") or []],
                )
                await self.lifecycle_store.update_memory_sync_journal(session.thread_id, session.owner_user_id, entry.journal_id, status="completed", expected_memory_ids=expected, memory_sequence=state.sequence_number, indexed_sequence=state.sequence_number, vector_uri=vector_uri, lease_id=lease_id)
        except Exception as exc:
            latest_state = await service.load_state(namespace)
            latest_operation = latest_state.sync_operations[operation_id]
            if latest_operation.status != "completed":
                retained = await self.lifecycle_store.claim_memory_sync_journal(
                    session.thread_id,
                    session.owner_user_id,
                    entry.journal_id,
                    lease_id=lease_id,
                    lease_seconds=self._lease_seconds(),
                )
                if retained is not None:
                    await service.fail_sync(namespace, operation_id, str(exc))
                else:
                    LOGGER.warning(
                        "memory sync lease lost; preserving authoritative operation state",
                        extra={"journal_id": entry.journal_id, "operation_id": operation_id},
                    )
            raise

    async def _append_activation_event(
        self,
        service: ReportMemoryService,
        namespace: MemoryNamespace,
        entry: MemorySyncJournalEntry,
        operation_id: str,
        expected: list[str],
        evidence_ids: list[str],
    ) -> None:
        await service.event_store.append(
            namespace,
            event_type="material_revision_activated",
            actor_type="system",
            summary="材料版本及其事实记忆已完成激活",
            idempotency_key=f"material-revision-activated:{entry.material_revision_id}",
            operation_id=operation_id,
            material_revision_id=entry.material_revision_id,
            related_fact_ids=expected,
            related_evidence_ids=evidence_ids,
            source_event_ids=[entry.material_revision_id],
            payload={
                "memory_count": len(expected),
                "stale_memory_ids": sorted(entry.stale_memory_ids),
            },
        )

    def _lease_seconds(self) -> int:
        value = int(self.cfg.get("memory_sync_lease_seconds", 120))
        if value < 3:
            raise ValueError("memory_sync_lease_seconds must be at least 3")
        return value

    def _vector_root(self) -> Path:
        explicit = self.cfg.get("memory_vector_root")
        if explicit:
            return Path(explicit)
        store_root = getattr(self.lifecycle_store.session_store, "root_dir", None)
        if store_root is None:
            raise RuntimeError("memory_vector_root is required for a non-file lifecycle store")
        return Path(store_root) / "vectors" / "memory"

    async def _rebuild_with_lease_heartbeat(
        self,
        index: ReportMemoryVectorIndex,
        namespace: MemoryNamespace,
        records: list[Any],
        revision_id: str,
        session: ReportSession,
        entry: MemorySyncJournalEntry,
        lease_id: str,
    ) -> str:
        lease_seconds = self._lease_seconds()
        rebuild = asyncio.create_task(
            asyncio.to_thread(index.rebuild, namespace, records, revision_id)
        )

        async def heartbeat() -> None:
            while True:
                await asyncio.sleep(max(1, lease_seconds // 3))
                await self.lifecycle_store.renew_memory_sync_journal_lease(
                    session.thread_id, session.owner_user_id, entry.journal_id,
                    lease_id=lease_id, lease_seconds=lease_seconds,
                )

        lease_heartbeat = asyncio.create_task(heartbeat())
        try:
            done, _ = await asyncio.wait(
                {rebuild, lease_heartbeat}, return_when=asyncio.FIRST_COMPLETED
            )
            if lease_heartbeat in done:
                heartbeat_error: BaseException | None = None
                try:
                    await lease_heartbeat
                except BaseException as exc:
                    heartbeat_error = exc
                await asyncio.gather(rebuild, return_exceptions=True)
                if heartbeat_error is not None:
                    raise heartbeat_error
                raise RuntimeError("memory sync lease heartbeat stopped unexpectedly")
            return await rebuild
        finally:
            lease_heartbeat.cancel()
            await asyncio.gather(lease_heartbeat, return_exceptions=True)
