import asyncio
from contextlib import contextmanager
from io import BytesIO

import pytest

from crypto_agent_domain.report.domain.report_memory.message_archive import (
    CallableSummaryGenerator,
    MessageArchiveService,
)
from crypto_agent_domain.report.domain.report_memory import MemoryNamespace
from crypto_agent_domain.report.tools.sessions import FileSessionStore


def test_archive_preserves_repeated_text_order_and_is_idempotent(tmp_path):
    async def run():
        store = FileSessionStore(tmp_path)
        service = MessageArchiveService(store)
        messages = [
            {"id": "m1", "role": "user", "content": "same"},
            {"id": "m2", "role": "user", "content": "same"},
        ]
        events = await service.archive("namespace", messages)
        assert [item.sequence for item in events] == [1, 2]
        assert events[0].event_id != events[1].event_id
        assert events[1].previous_event_id == events[0].event_id
        assert await service.archive("namespace", messages) == []

    asyncio.run(run())


def test_archive_rejects_message_id_content_mutation(tmp_path):
    async def run():
        service = MessageArchiveService(FileSessionStore(tmp_path))
        await service.archive("namespace", [{"id": "m1", "role": "user", "content": "one"}])
        with pytest.raises(ValueError, match="different content"):
            await service.archive("namespace", [{"id": "m1", "role": "user", "content": "two"}])

    asyncio.run(run())


def test_summary_watermark_is_monotonic_and_idempotent(tmp_path):
    async def run():
        service = MessageArchiveService(FileSessionStore(tmp_path))
        events = await service.archive(
            "namespace", [{"id": "m1", "role": "user", "content": "one"}]
        )
        event = events[0]
        await service.commit_summary(
            "namespace",
            expected_sequence=event.sequence,
            target_event_id=event.event_id,
            summary_id=f"summary-{event.event_id}",
            summary={"confirmed_facts": [], "source_event_ids": [event.event_id]},
        )
        await service.commit_summary(
            "namespace",
            expected_sequence=event.sequence,
            target_event_id=event.event_id,
            summary_id=f"summary-{event.event_id}",
            summary={"confirmed_facts": [], "source_event_ids": [event.event_id]},
        )
        with pytest.raises(ValueError, match="does not exist|conflict"):
            await service.commit_summary(
                "namespace",
                expected_sequence=event.sequence,
                target_event_id="other",
                summary_id="summary-other",
                summary={},
            )

    asyncio.run(run())


def test_generated_summary_commits_watermark_and_returns_compaction_ids(tmp_path):
    async def run():
        service = MessageArchiveService(FileSessionStore(tmp_path))
        await service.archive(
            "namespace",
            [{"id": "m1", "role": "user", "content": "one"}, {"id": "m2", "role": "assistant", "content": "two"}],
        )

        async def generate(events, previous):
            assert previous is None
            assert [item.message_id for item in events] == ["m1", "m2"]
            return {"confirmed_facts": ["one"]}

        summary, removed = await service.generate_and_commit_summary(
            "namespace", CallableSummaryGenerator(generate), min_events=2
        )
        assert summary is not None
        assert removed == ["m1", "m2"]
        assert (await service.pending_events("namespace")) == []
        assert (await service.latest_summary("namespace")).confirmed_facts == ["one"]

    asyncio.run(run())


def test_summary_generator_failure_does_not_advance_watermark(tmp_path):
    async def run():
        service = MessageArchiveService(FileSessionStore(tmp_path))
        await service.archive("namespace", [{"id": "m1", "role": "user", "content": "one"}])

        async def fail(events, previous):
            raise RuntimeError("model unavailable")

        with pytest.raises(RuntimeError, match="model unavailable"):
            await service.generate_and_commit_summary(
                "namespace", CallableSummaryGenerator(fail)
            )
        assert [event.message_id for event in await service.pending_events("namespace")] == ["m1"]

    asyncio.run(run())


def test_summary_artifact_manifest_is_saved_before_watermark(tmp_path):
    class ObjectStore:
        default_bucket = "bucket"

        def __init__(self):
            self.objects = {}

        def put_object(self, object_name, data, content_type="application/octet-stream"):
            self.objects[object_name] = data
            return f"s3://bucket/{object_name}"

        @contextmanager
        def get_object_stream(self, object_name):
            yield BytesIO(self.objects[object_name])

    async def run():
        store = FileSessionStore(tmp_path)
        service = MessageArchiveService(store)
        namespace = MemoryNamespace(tenant_id="tenant", owner_user_id="user", thread_id="thread")
        await service.archive(namespace.namespace_id, [{"id": "m1", "role": "user", "content": "one"}])

        async def generate(events, previous):
            return {"decisions": ["keep"]}

        summary, removed = await service.generate_and_commit_summary(
            namespace.namespace_id,
            CallableSummaryGenerator(generate),
            object_store=ObjectStore(),
            artifact_namespace=namespace,
            artifact_manifest_store=store,
        )
        assert removed == ["m1"]
        assert len(summary.artifact_refs) == 1
        manifest = await store.load(
            f"report_memory/{namespace.namespace_id}/artifacts/{summary.artifact_refs[0]}"
        )
        assert manifest["category"] == "conversation-summaries"

    asyncio.run(run())


def test_concurrent_summary_workers_commit_one_idempotent_watermark(tmp_path):
    async def run():
        service = MessageArchiveService(FileSessionStore(tmp_path))
        await service.archive("namespace", [{"id": "m1", "role": "user", "content": "one"}])
        entered = 0
        release = asyncio.Event()

        async def generate(events, previous):
            nonlocal entered
            entered += 1
            if entered == 2:
                release.set()
            await release.wait()
            return {"confirmed_facts": ["one"], "created_at": "2026-01-01T00:00:00+00:00"}

        results = await asyncio.gather(*[
            service.generate_and_commit_summary("namespace", CallableSummaryGenerator(generate))
            for _ in range(2)
        ])
        assert all(result[1] == ["m1"] for result in results)
        assert await service.pending_events("namespace") == []

    asyncio.run(run())
