from __future__ import annotations

import asyncio

import pytest

from crypto_agent_domain.report.domain.report_memory import MemoryNamespace, ReportMemoryService
from crypto_agent_domain.report.tools.sessions import FileSessionStore


def test_memory_sync_journal_is_idempotent_and_validates_expected_records(tmp_path):
    async def run():
        service = ReportMemoryService(FileSessionStore(tmp_path))
        namespace = MemoryNamespace(tenant_id="tenant", owner_user_id="user", thread_id="thread")
        pending = await service.begin_sync(
            namespace, operation_id="sync-1", material_revision_id="revision-1",
            expected_memory_ids=["m1"],
        )
        assert pending.status == "pending"
        assert [item.operation_id for item in await service.pending_syncs(namespace)] == ["sync-1"]
        with pytest.raises(ValueError, match="missing expected records"):
            await service.complete_sync(namespace, "sync-1")
        record = service.make_record(
            namespace, memory_id="m1", memory_type="fact", subject="s", predicate="p",
            value="v", content="value", evidence_ids=["e1"],
        )
        await service.write_batch(namespace, [record], source_event_ids=["revision-1"])
        complete = await service.complete_sync(namespace, "sync-1")
        assert complete.status == "completed"
        assert await service.pending_syncs(namespace) == []

    asyncio.run(run())


def test_memory_sync_failure_remains_retryable(tmp_path):
    async def run():
        service = ReportMemoryService(FileSessionStore(tmp_path))
        namespace = MemoryNamespace(tenant_id="tenant", owner_user_id="user", thread_id="thread")
        await service.begin_sync(
            namespace, operation_id="sync-1", material_revision_id="revision-1",
            expected_memory_ids=[],
        )
        await service.fail_sync(namespace, "sync-1", "vector unavailable")
        pending = await service.pending_syncs(namespace)
        assert pending[0].status == "failed"
        assert pending[0].error == "vector unavailable"

    asyncio.run(run())
