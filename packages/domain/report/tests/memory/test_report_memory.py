from __future__ import annotations

import asyncio
import hashlib

import pytest
from pydantic import ValidationError

from crypto_agent_domain.report.domain.report_memory import MemoryNamespace, MemoryRecord, ReportMemoryService
from crypto_agent_domain.report.tools.sessions import FileSessionStore
from crypto_agent_domain.report.middleware import build_memory_context


def test_namespace_is_unambiguous_and_rejects_placeholders() -> None:
    left = MemoryNamespace(tenant_id="a:b", owner_user_id="c", thread_id="d")
    right = MemoryNamespace(tenant_id="a", owner_user_id="b:c", thread_id="d")
    assert left.namespace_id != right.namespace_id
    with pytest.raises(ValidationError):
        MemoryNamespace(tenant_id="tenant", owner_user_id="user", thread_id="default_thread")


def test_record_rejects_mismatched_namespace() -> None:
    with pytest.raises(ValidationError, match="namespace_id does not match"):
        MemoryRecord(
            memory_id="m1", namespace_id="wrong", tenant_id="tenant", owner_user_id="user",
            thread_id="thread", memory_type="fact", subject="system", predicate="level",
            value="3", content="level=3", content_hash=hashlib.sha256("level=3".encode()).hexdigest(), confidence=1,
            created_at="2026-01-01T00:00:00Z", updated_at="2026-01-01T00:00:00Z",
        )


def test_memory_service_round_trip_and_isolation(tmp_path) -> None:
    async def run() -> None:
        service = ReportMemoryService(FileSessionStore(tmp_path))
        namespace = MemoryNamespace(tenant_id="tenant", owner_user_id="alice", thread_id="thread-1")
        record = await service.write(
            namespace, memory_id="m1", memory_type="fact", subject="system",
            predicate="level", value="3", content="system level is 3",
        )
        assert await service.read(namespace, "m1") == record
        other = MemoryNamespace(tenant_id="tenant", owner_user_id="bob", thread_id="thread-1")
        with pytest.raises(FileNotFoundError):
            await service.read(other, "m1")

    asyncio.run(run())


def test_missing_memory_fails_fast(tmp_path) -> None:
    async def run() -> None:
        service = ReportMemoryService(FileSessionStore(tmp_path))
        namespace = MemoryNamespace(tenant_id="tenant", owner_user_id="alice", thread_id="thread-1")
        with pytest.raises(FileNotFoundError):
            await service.read(namespace, "missing")

    asyncio.run(run())


def test_conflict_is_explicit_and_blocks_context(tmp_path) -> None:
    async def run() -> None:
        service = ReportMemoryService(FileSessionStore(tmp_path))
        namespace = MemoryNamespace(tenant_id="tenant", owner_user_id="alice", thread_id="thread-1")
        await service.write(
            namespace, memory_id="m1", memory_type="fact", subject="system",
            predicate="level", value="3", content="level is 3", evidence_ids=["e1"],
        )
        disputed = await service.write(
            namespace, memory_id="m2", memory_type="fact", subject="system",
            predicate="level", value="2", content="level is 2", evidence_ids=["e2"],
        )
        assert disputed.status.value == "disputed"
        assert await service.list_active(namespace) == []
        assert build_memory_context([disputed]) == ""

        winner = await service.resolve_conflict(namespace, winner_id="m2", loser_ids=["m1"])
        assert winner.status.value == "active"
        assert "[MEMORY:m2]" in build_memory_context(await service.list_active(namespace))

    asyncio.run(run())


def test_memory_context_fails_when_budget_is_exceeded(tmp_path) -> None:
    async def run() -> None:
        service = ReportMemoryService(FileSessionStore(tmp_path))
        namespace = MemoryNamespace(tenant_id="tenant", owner_user_id="alice", thread_id="thread-1")
        record = await service.write(
            namespace, memory_id="m1", memory_type="fact", subject="system",
            predicate="description", value="x" * 100, content="description", source_refs=["source-1"],
        )
        context = build_memory_context([record], max_tokens=20)
        assert "MEMORY_OMITTED" in context
        assert "[MEMORY:m1]" not in context

    asyncio.run(run())


def test_three_way_conflict_remains_unresolved_until_explicit_resolution(tmp_path) -> None:
    async def run() -> None:
        service = ReportMemoryService(FileSessionStore(tmp_path))
        namespace = MemoryNamespace(tenant_id="tenant", owner_user_id="alice", thread_id="thread-1")
        for memory_id, value in (("m1", "1"), ("m2", "2"), ("m3", "3")):
            await service.write(
                namespace, memory_id=memory_id, memory_type="fact", subject="system",
                predicate="level", value=value, content=f"level is {value}", evidence_ids=[f"e-{memory_id}"],
            )
        state = await service.load_state(namespace)
        assert state.active_memory_ids == []
        assert {item.status.value for item in state.records.values()} == {"disputed"}
        await service.resolve_conflict(namespace, winner_id="m3", loser_ids=["m1", "m2"], source_event_ids=["user-confirmation"])
        state = await service.load_state(namespace)
        assert state.active_memory_ids == ["m3"]
        revision = list(state.revisions.values())[-1]
        assert revision.superseded_memory_ids == ["m1", "m2"]
        assert revision.source_event_ids == ["user-confirmation"]

    asyncio.run(run())


def test_duplicate_write_is_idempotent_and_does_not_resurrect_status(tmp_path) -> None:
    async def run() -> None:
        service = ReportMemoryService(FileSessionStore(tmp_path))
        namespace = MemoryNamespace(tenant_id="tenant", owner_user_id="alice", thread_id="thread-1")
        await service.write(namespace, memory_id="m1", memory_type="fact", subject="s", predicate="p", value="1", content="one", evidence_ids=["e1"])
        await service.write(namespace, memory_id="m2", memory_type="fact", subject="s", predicate="p", value="2", content="two", evidence_ids=["e2"])
        duplicate = await service.write(namespace, memory_id="m1", memory_type="fact", subject="s", predicate="p", value="1", content="one", evidence_ids=["e1"])
        assert duplicate.status.value == "disputed"

    asyncio.run(run())


def test_resolve_conflict_rejects_unrelated_memories(tmp_path) -> None:
    async def run() -> None:
        service = ReportMemoryService(FileSessionStore(tmp_path))
        namespace = MemoryNamespace(tenant_id="tenant", owner_user_id="alice", thread_id="thread-1")
        await service.write(namespace, memory_id="m1", memory_type="fact", subject="s", predicate="p", value="1", content="one", evidence_ids=["e1"])
        await service.write(namespace, memory_id="m2", memory_type="fact", subject="s", predicate="p", value="2", content="two", evidence_ids=["e2"])
        await service.write(namespace, memory_id="other", memory_type="fact", subject="other", predicate="p", value="x", content="other", evidence_ids=["e3"])
        with pytest.raises(ValueError):
            await service.resolve_conflict(namespace, winner_id="m1", loser_ids=["other"])

    asyncio.run(run())


def test_source_change_marks_dependent_memory_stale(tmp_path) -> None:
    async def run() -> None:
        service = ReportMemoryService(FileSessionStore(tmp_path))
        namespace = MemoryNamespace(tenant_id="tenant", owner_user_id="alice", thread_id="thread-1")
        await service.write(
            namespace, memory_id="m1", memory_type="fact", subject="s", predicate="p",
            value="1", content="one", source_refs=["file:v1"], evidence_ids=["e1"],
        )
        stale = await service.mark_stale_by_source(
            namespace, {"file:v1"}, source_event_ids=["file-updated"]
        )
        assert stale == ["m1"]
        state = await service.load_state(namespace)
        assert state.records["m1"].status.value == "stale"
        assert state.active_memory_ids == []
        assert list(state.revisions.values())[-1].source_event_ids == ["file-updated"]

    asyncio.run(run())


def test_source_change_stale_mark_is_idempotent_after_crash(tmp_path) -> None:
    async def run() -> None:
        service = ReportMemoryService(FileSessionStore(tmp_path))
        namespace = MemoryNamespace(
            tenant_id="tenant", owner_user_id="alice", thread_id="thread-1"
        )
        await service.write(
            namespace, memory_id="m1", memory_type="fact", subject="s", predicate="p",
            value="1", content="one", source_refs=["file:v1"], evidence_ids=["e1"],
        )
        first = await service.mark_stale_by_source(namespace, {"file:v1"})
        sequence_after_first = (await service.load_state(namespace)).sequence_number
        second = await service.mark_stale_by_source(namespace, {"file:v1"})

        assert first == second == ["m1"]
        assert (await service.load_state(namespace)).sequence_number == sequence_after_first

    asyncio.run(run())


def test_summary_watermark_is_persisted(tmp_path) -> None:
    async def run() -> None:
        service = ReportMemoryService(FileSessionStore(tmp_path))
        namespace = MemoryNamespace(tenant_id="tenant", owner_user_id="alice", thread_id="thread-1")
        await service.set_summary_watermark(namespace, "event-42")
        assert (await service.load_state(namespace)).summary_watermark == "event-42"

    asyncio.run(run())
