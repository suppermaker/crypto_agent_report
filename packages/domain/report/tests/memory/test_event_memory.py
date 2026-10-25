from __future__ import annotations

import asyncio

import pytest

from crypto_agent_domain.report.domain.report_memory import MemoryNamespace
from crypto_agent_domain.report.domain.report_memory.event_memory import (
    EventActorType,
    EventType,
    ReportEventStore,
)
from crypto_agent_domain.report.tools.sessions import FileSessionStore


def test_event_store_appends_ordered_fact_timeline(tmp_path) -> None:
    async def run() -> None:
        namespace = MemoryNamespace(
            tenant_id="tenant",
            owner_user_id="alice",
            thread_id="thread-1",
            report_id="report-a",
        )
        store = ReportEventStore(FileSessionStore(tmp_path))
        first = await store.append(
            namespace,
            event_type=EventType.FACT_UPSERTED,
            actor_type=EventActorType.SYSTEM,
            summary="系统等级写入事实记忆",
            idempotency_key="fact:m1:upsert",
            related_fact_ids=["m1"],
            related_evidence_ids=["e1"],
            payload={"status": "active"},
        )
        second = await store.append(
            namespace,
            event_type=EventType.FACTS_MARKED_STALE,
            actor_type=EventActorType.SYSTEM,
            summary="来源更新导致事实过期",
            idempotency_key="facts:m1:stale:file-v1",
            related_fact_ids=["m1"],
            source_event_ids=["file-updated"],
            payload={"source_refs": ["file:v1"]},
        )

        assert first.sequence == 1
        assert second.sequence == 2
        assert second.previous_event_id == first.event_id
        assert [event.event_type for event in await store.timeline_for_fact(namespace, "m1")] == [
            EventType.FACT_UPSERTED,
            EventType.FACTS_MARKED_STALE,
        ]
        assert [event.event_id for event in await store.list_events(namespace, limit=1)] == [first.event_id]

    asyncio.run(run())


def test_event_store_is_idempotent_and_rejects_semantic_reuse(tmp_path) -> None:
    async def run() -> None:
        namespace = MemoryNamespace(tenant_id="tenant", owner_user_id="alice", thread_id="thread-1")
        store = ReportEventStore(FileSessionStore(tmp_path))
        first = await store.append(
            namespace,
            event_type="fact_upserted",
            actor_type="system",
            summary="fact written",
            idempotency_key="same-key",
            related_fact_ids=["m1"],
        )
        duplicate = await store.append(
            namespace,
            event_type="fact_upserted",
            actor_type="system",
            summary="fact written",
            idempotency_key="same-key",
            related_fact_ids=["m1"],
        )
        assert duplicate == first
        assert (await store.load_state(namespace)).next_sequence == 2

        with pytest.raises(ValueError, match="different semantics"):
            await store.append(
                namespace,
                event_type="fact_conflicted",
                actor_type="system",
                summary="different event",
                idempotency_key="same-key",
                related_fact_ids=["m1", "m2"],
            )

    asyncio.run(run())


def test_event_store_isolated_by_namespace(tmp_path) -> None:
    async def run() -> None:
        store = ReportEventStore(FileSessionStore(tmp_path))
        alice = MemoryNamespace(tenant_id="tenant", owner_user_id="alice", thread_id="thread-1")
        bob = MemoryNamespace(tenant_id="tenant", owner_user_id="bob", thread_id="thread-1")
        await store.append(
            alice,
            event_type="fact_upserted",
            actor_type="system",
            summary="alice fact",
            idempotency_key="fact:m1",
            related_fact_ids=["m1"],
        )
        assert len(await store.list_events(alice)) == 1
        assert await store.list_events(bob) == []

    asyncio.run(run())



def test_report_memory_service_emits_fact_conflict_and_resolution_timeline(tmp_path) -> None:
    from crypto_agent_domain.report.domain.report_memory import ReportMemoryService

    async def run() -> None:
        namespace = MemoryNamespace(
            tenant_id="tenant", owner_user_id="alice", thread_id="thread-1"
        )
        service = ReportMemoryService(FileSessionStore(tmp_path))
        await service.write(
            namespace,
            memory_id="m1",
            memory_type="fact",
            subject="system",
            predicate="level",
            value="3",
            content="sensitive original fact value 3",
            evidence_ids=["e1"],
            source_event_ids=["material-rev-1"],
        )
        await service.write(
            namespace,
            memory_id="m2",
            memory_type="fact",
            subject="system",
            predicate="level",
            value="2",
            content="sensitive original fact value 2",
            evidence_ids=["e2"],
            source_event_ids=["material-rev-2"],
        )
        await service.resolve_conflict(
            namespace,
            winner_id="m2",
            loser_ids=["m1"],
            source_event_ids=["user-confirmation"],
        )

        events = await service.list_events(namespace)
        assert [event.event_type for event in events] == [
            EventType.FACT_UPSERTED,
            EventType.FACT_UPSERTED,
            EventType.FACT_CONFLICTED,
            EventType.FACT_RESOLVED,
        ]
        timeline = await service.fact_timeline(namespace, "m2")
        assert [event.event_type for event in timeline] == [
            EventType.FACT_UPSERTED,
            EventType.FACT_CONFLICTED,
            EventType.FACT_RESOLVED,
        ]
        assert timeline[-1].payload["winner_id"] == "m2"
        serialized = " ".join(str(event.payload) for event in events)
        assert "sensitive original fact value" not in serialized

    asyncio.run(run())


def test_non_fact_memory_does_not_emit_fact_events(tmp_path) -> None:
    from crypto_agent_domain.report.domain.report_memory import ReportMemoryService

    async def run() -> None:
        namespace = MemoryNamespace(
            tenant_id="tenant", owner_user_id="alice", thread_id="thread-1"
        )
        service = ReportMemoryService(FileSessionStore(tmp_path))
        await service.write(
            namespace,
            memory_id="decision-1",
            memory_type="decision",
            subject="report",
            predicate="template",
            value="v3",
            content="use template v3",
        )
        assert await service.list_events(namespace) == []

    asyncio.run(run())



def test_event_store_rejects_deleted_memory_namespace(tmp_path) -> None:
    from crypto_agent_domain.report.domain.report_memory import ReportMemoryService

    async def run() -> None:
        namespace = MemoryNamespace(
            tenant_id="tenant", owner_user_id="alice", thread_id="thread-1"
        )
        backing = FileSessionStore(tmp_path)
        service = ReportMemoryService(backing)
        await service.delete_namespace(namespace)
        with pytest.raises(PermissionError, match="namespace is deleted"):
            await ReportEventStore(backing).append(
                namespace,
                event_type="operation_failed",
                actor_type="system",
                summary="late event",
                idempotency_key="late-event",
            )

    asyncio.run(run())



def test_conflict_resolution_retry_repairs_missing_event(tmp_path) -> None:
    from crypto_agent_domain.report.domain.report_memory import ReportMemoryService

    async def run() -> None:
        namespace = MemoryNamespace(
            tenant_id="tenant", owner_user_id="alice", thread_id="thread-1"
        )
        backing = FileSessionStore(tmp_path)
        service = ReportMemoryService(backing)
        await service.write(
            namespace, memory_id="m1", memory_type="fact", subject="s",
            predicate="p", value="1", content="one", evidence_ids=["e1"],
        )
        await service.write(
            namespace, memory_id="m2", memory_type="fact", subject="s",
            predicate="p", value="2", content="two", evidence_ids=["e2"],
        )
        original_append = service.event_store.append
        failed = False

        async def fail_resolution_once(*args, **kwargs):  # noqa: ANN002, ANN003
            nonlocal failed
            if kwargs.get("event_type") == EventType.FACT_RESOLVED and not failed:
                failed = True
                raise OSError("injected event write failure")
            return await original_append(*args, **kwargs)

        service.event_store.append = fail_resolution_once  # type: ignore[method-assign]
        with pytest.raises(OSError, match="injected"):
            await service.resolve_conflict(namespace, winner_id="m2", loser_ids=["m1"])
        state = await service.load_state(namespace)
        assert state.records["m2"].status.value == "active"
        assert state.records["m1"].status.value == "superseded"

        service.event_store.append = original_append  # type: ignore[method-assign]
        winner = await service.resolve_conflict(namespace, winner_id="m2", loser_ids=["m1"])
        assert winner.status.value == "active"
        assert [event.event_type for event in await service.fact_timeline(namespace, "m2")][-1] == EventType.FACT_RESOLVED

    asyncio.run(run())



def test_non_fact_stale_and_resolution_do_not_emit_fact_events(tmp_path) -> None:
    from crypto_agent_domain.report.domain.report_memory import ReportMemoryService

    async def run() -> None:
        namespace = MemoryNamespace(
            tenant_id="tenant", owner_user_id="alice", thread_id="thread-1"
        )
        service = ReportMemoryService(FileSessionStore(tmp_path))
        await service.write(
            namespace, memory_id="d1", memory_type="decision", subject="s",
            predicate="p", value="1", content="one", source_refs=["file:v1"],
        )
        await service.write(
            namespace, memory_id="d2", memory_type="decision", subject="s",
            predicate="p", value="2", content="two", source_refs=["file:v2"],
        )
        assert await service.list_events(namespace) == []
        await service.resolve_conflict(namespace, winner_id="d2", loser_ids=["d1"])
        await service.mark_stale_by_source(namespace, {"file:v2"})
        assert await service.list_events(namespace) == []

    asyncio.run(run())
