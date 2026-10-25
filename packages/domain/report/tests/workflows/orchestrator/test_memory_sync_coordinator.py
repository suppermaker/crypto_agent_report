from __future__ import annotations

import asyncio
from pathlib import Path

from crypto_agent_domain.report.domain.material_extraction import TextSource, content_hash
from crypto_agent_domain.report.domain.report_memory import MemoryNamespace, ReportMemoryService
from crypto_agent_domain.report.domain.report_memory.material_facts import plan_material_records
from crypto_agent_domain.report.tools.sessions import FileSessionStore
from crypto_agent_domain.report.workflows.report_lifecycle.lifecycle import FileReportLifecycleStore, MaterialRevision, ReportSession
from crypto_agent_domain.report.workflows.report_lifecycle.services.memory_sync import MaterialMemorySyncCoordinator
from crypto_agent_domain.report.workflows.report_lifecycle.lifecycle.errors import LifecycleError


class FakeVectorRuntime:
    def index_segments(self, uri: str, segments: list[dict]) -> str:
        assert segments
        Path(uri).mkdir(parents=True, exist_ok=True)
        return uri

    def validate_segment_index(self, uri: str) -> None:
        return None

    def query(self, uri: str, query: str, k: int = 3):
        return []


def test_coordinator_resumes_pending_journal(tmp_path: Path) -> None:
    async def run() -> None:
        scoped_root = tmp_path / "scopes" / "tenant-user"
        source = TextSource(source_id="s1", source_type="uploaded_file", source_ref="file-a", source_name="a", content_hash=content_hash("a"), content="a")
        revision = MaterialRevision(revision_id="rev-a", sources=[source], key_info={"name": "system-a"})
        namespace = MemoryNamespace(tenant_id="tenant-a", owner_user_id="user-a", thread_id="thread-a")
        service = ReportMemoryService(FileSessionStore(scoped_root))
        records = plan_material_records(service, namespace, {"key_info": revision.key_info, "core_info": {}, "system_key_info_chapter2": {}, "assessment_object_registry": {}}, source_refs=["file-a"], evidence_ids=[])
        store = FileReportLifecycleStore.from_root(scoped_root)
        session = ReportSession(thread_id="thread-a", owner_user_id="user-a")
        _, _, session = await store.atomic_upsert_evidence_batch(session, revision, [], expected_memory_ids=[r.memory_id for r in records], memory_sync_scope={"tenant_id": "tenant-a", "owner_user_id": "user-a", "thread_id": "thread-a"})
        coordinator = MaterialMemorySyncCoordinator(store, {"lifecycle_root": str(tmp_path), "tenant_id": "tenant-a", "memory_vector_runtime": FakeVectorRuntime()})
        reconciled = await coordinator.reconcile(session)
        entry = reconciled.memory_sync_journal["memory-sync-rev-a"]
        assert entry.status == "completed"
        assert entry.lease_id is None
        state = await service.load_state(namespace)
        assert set(state.records) == set(entry.expected_memory_ids)
        unscoped = await ReportMemoryService(FileSessionStore(tmp_path)).load_state(namespace)
        assert not unscoped.records
        assert Path(entry.vector_uri).is_relative_to(scoped_root / "vectors" / "memory")
        events = await service.list_events(namespace)
        assert events[-1].event_type.value == "material_revision_activated"
        assert events[-1].material_revision_id == "rev-a"
        assert events[-1].related_fact_ids == entry.expected_memory_ids

    asyncio.run(run())


def test_claim_prevents_concurrent_reconciler(tmp_path: Path) -> None:
    async def run() -> None:
        store = FileReportLifecycleStore.from_root(tmp_path)
        source = TextSource(
            source_id="s1", source_type="uploaded_file", source_ref="file-a",
            source_name="a", content_hash=content_hash("a"), content="a",
        )
        revision = MaterialRevision(
            revision_id="rev-a", sources=[source], key_info={"name": "system-a"}
        )
        session = ReportSession(thread_id="thread-a", owner_user_id="user-a")
        _, _, _ = await store.atomic_upsert_evidence_batch(session, revision, [], expected_memory_ids=[])
        first = await store.claim_memory_sync_journal("thread-a", "user-a", "memory-sync-rev-a", lease_id="worker-a")
        second = await store.claim_memory_sync_journal("thread-a", "user-a", "memory-sync-rev-a", lease_id="worker-b")
        assert first is not None
        assert second is None

    asyncio.run(run())


def test_lease_fencing_and_expected_ids_are_strict(tmp_path: Path) -> None:
    async def run() -> None:
        store = FileReportLifecycleStore.from_root(tmp_path)
        revision = MaterialRevision(revision_id="rev-a", key_info={"name": "system-a"})
        session = ReportSession(thread_id="thread-a", owner_user_id="user-a")
        await store.atomic_upsert_evidence_batch(session, revision, [], expected_memory_ids=["m1"])
        claimed = await store.claim_memory_sync_journal(
            "thread-a", "user-a", "memory-sync-rev-a", lease_id="worker-a", lease_seconds=10
        )
        assert claimed is not None
        renewed = await store.renew_memory_sync_journal_lease(
            "thread-a", "user-a", "memory-sync-rev-a", lease_id="worker-a", lease_seconds=30
        )
        assert renewed.lease_id == "worker-a"
        try:
            await store.update_memory_sync_journal(
                "thread-a", "user-a", "memory-sync-rev-a", status="failed",
                expected_memory_ids=["different"], lease_id="worker-a", last_error="boom",
            )
        except LifecycleError as exc:
            assert "expected IDs" in str(exc)
        else:
            raise AssertionError("expected memory IDs must be immutable")
        try:
            await store.update_memory_sync_journal(
                "thread-a", "user-a", "memory-sync-rev-a", status="failed",
                expected_memory_ids=["m1"], lease_id="worker-b", last_error="boom",
            )
        except LifecycleError:
            pass
        else:
            raise AssertionError("stale lease owner must be fenced")

    asyncio.run(run())


def test_coordinator_rebuilds_when_memory_advanced_after_commit(tmp_path: Path) -> None:
    async def run() -> None:
        store = FileReportLifecycleStore.from_root(tmp_path)
        source = TextSource(
            source_id="s1", source_type="uploaded_file", source_ref="file-a",
            source_name="a", content_hash=content_hash("a"), content="a",
        )
        revision = MaterialRevision(
            revision_id="rev-a", sources=[source], key_info={"name": "system-a"}
        )
        namespace = MemoryNamespace(
            tenant_id="tenant-a", owner_user_id="user-a", thread_id="thread-a"
        )
        service = ReportMemoryService(FileSessionStore(tmp_path))
        records = plan_material_records(
            service,
            namespace,
            {"key_info": revision.key_info, "core_info": {},
             "system_key_info_chapter2": {}, "assessment_object_registry": {}},
            source_refs=["file-a"], evidence_ids=[],
        )
        session = ReportSession(thread_id="thread-a", owner_user_id="user-a")
        _, _, session = await store.atomic_upsert_evidence_batch(
            session, revision, [], expected_memory_ids=[record.memory_id for record in records],
            memory_sync_scope={"tenant_id": "tenant-a", "owner_user_id": "user-a",
                               "thread_id": "thread-a"},
        )
        operation_id = "memory-sync-" + __import__("hashlib").sha256(
            f"{namespace.namespace_id}:rev-a".encode()
        ).hexdigest()[:24]
        await service.begin_sync(
            namespace, operation_id=operation_id, material_revision_id="rev-a",
            expected_memory_ids=[record.memory_id for record in records],
        )
        await service.write_batch(namespace, records, source_event_ids=["rev-a"])
        committed_sequence = (await service.load_state(namespace)).sequence_number
        await service.advance_sync(
            namespace, operation_id, "memory_committed", memory_sequence=committed_sequence
        )
        lease = await store.claim_memory_sync_journal(
            "thread-a", "user-a", "memory-sync-rev-a", lease_id="setup"
        )
        assert lease is not None
        await store.update_memory_sync_journal(
            "thread-a", "user-a", "memory-sync-rev-a", status="failed",
            expected_memory_ids=[record.memory_id for record in records],
            memory_sequence=committed_sequence, last_error="simulated crash", lease_id="setup",
        )
        await service.write(
            namespace, memory_id="later", memory_type="fact", subject="later",
            predicate="value", value="2", content="later=2", source_refs=["file-b"],
        )

        reconciled = await MaterialMemorySyncCoordinator(
            store, {"memory_vector_runtime": FakeVectorRuntime()}
        ).reconcile(await store.load_session("thread-a", "user-a"))
        entry = reconciled.memory_sync_journal["memory-sync-rev-a"]
        current_sequence = (await service.load_state(namespace)).sequence_number
        assert entry.status == "completed"
        assert entry.memory_sequence == current_sequence
        assert entry.indexed_sequence == current_sequence

    asyncio.run(run())
