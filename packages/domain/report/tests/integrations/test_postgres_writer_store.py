from __future__ import annotations

import asyncio
import os
import sys
from pathlib import Path
from uuid import uuid4

import pytest

from crypto_agent_domain.report.integrations.postgres_writer_store import (
    WriterRunBusy,
    WriterSnapshot,
    delete_writer_namespace,
    load_latest_writer_progress,
    load_writer_snapshot,
    migrate_writer_schema,
    open_writer_run,
)

pytestmark = pytest.mark.skipif(
    not os.getenv("REPORT_TEST_POSTGRES_DSN"), reason="requires a disposable PostgreSQL database",
)


def test_writer_resumes_committed_chapters_and_seals_ordered_snapshot() -> None:
    async def run() -> None:
        dsn = os.environ["REPORT_TEST_POSTGRES_DSN"]
        await migrate_writer_schema(dsn)
        namespace = uuid4().hex
        scope = {
            "namespace_id": namespace, "run_id": "run-one", "input_hash": "fingerprint",
            "chapter_ids": ("section_10", "section_2"),
        }
        content = {"section_10": {"a": 1}, "section_2": {"a": 2}}
        snapshot = WriterSnapshot(
            generated_data=content, section_evidence_map={"section_10": ["evidence-1"]},
            chapter_evidence_bundles={}, evidence_quality_reports={},
        )

        async with open_writer_run(dsn, **scope) as writer:
            await writer.start_chapter("section_10")
            await writer.complete_chapter("section_10", content["section_10"], {"evidence_ids": ["evidence-1"]})
            progress = await load_latest_writer_progress(dsn, namespace)
            assert progress is not None
            assert [chapter.status for chapter in progress.chapters] == ["succeeded", "pending"]
            await writer.start_chapter("section_2")
            with pytest.raises(WriterRunBusy):
                async with open_writer_run(dsn, **scope):
                    pytest.fail("a second worker acquired the same report run")
            with pytest.raises(WriterRunBusy):
                await delete_writer_namespace(dsn, namespace)
            with pytest.raises(FileNotFoundError):
                await load_writer_snapshot(dsn, namespace, "run-one")

        async with open_writer_run(dsn, **scope) as writer:
            assert await writer.completed_chapters() == [
                ("section_10", {"a": 1}, {"evidence_ids": ["evidence-1"]}),
            ]
            await writer.start_chapter("section_2")
            await writer.complete_chapter("section_2", content["section_2"], None)
            await writer.seal(snapshot)
            with pytest.raises(RuntimeError, match="cannot be sealed"):
                await writer.seal(snapshot)

        async with open_writer_run(dsn, **scope) as writer:
            assert await writer.ready_snapshot() == snapshot
        stored = await load_writer_snapshot(dsn, namespace, "run-one")
        assert list(stored.generated_data) == list(content)
        progress = await load_latest_writer_progress(dsn, namespace)
        assert progress is not None
        assert progress.status == "ready" and [chapter.attempts for chapter in progress.chapters] == [1, 2]
        with pytest.raises(FileNotFoundError):
            await load_writer_snapshot(dsn, uuid4().hex, "run-one")

        await delete_writer_namespace(dsn, namespace)
        await delete_writer_namespace(dsn, namespace)
        with pytest.raises(FileNotFoundError):
            await load_writer_snapshot(dsn, namespace, "run-one")
        with pytest.raises(PermissionError):
            async with open_writer_run(dsn, **scope):
                pytest.fail("a deleted writer namespace was recreated")

    if sys.platform == "win32":
        with asyncio.Runner(loop_factory=asyncio.SelectorEventLoop) as runner:
            runner.run(run())
    else:
        asyncio.run(run())


def test_lifecycle_database_import_atomic_update_and_delete(tmp_path: Path) -> None:
    from crypto_agent_domain.report.integrations.postgres_session_store import PostgresReportSessionStore

    async def run() -> None:
        dsn = os.environ["REPORT_TEST_POSTGRES_DSN"]
        await migrate_writer_schema(dsn)
        scope = uuid4().hex
        store = PostgresReportSessionStore(dsn, scope, tmp_path)
        key = "report_lifecycle/thread-1/session"
        material = "report_lifecycle/thread-1/material_revisions/rev-1"
        legacy = store.path_for(key)
        legacy.parent.mkdir(parents=True)
        legacy.write_text('{"sequence_number": 1}', encoding="utf-8")

        with pytest.raises(RuntimeError, match="must be imported"):
            await store.load(key)
        await store.import_legacy({key: {"sequence_number": 1}})
        await store.import_legacy({key: {"sequence_number": 1}})
        assert await store.load(key) == {"sequence_number": 1}
        with pytest.raises(RuntimeError, match="PostgreSQL state differs"):
            await store.import_legacy({key: {"sequence_number": 99}})

        with pytest.raises(RuntimeError, match="injected transaction failure"):
            async with store.transaction():
                await store.save(material, {"id": "rev-1"})
                await store.save(key, {"sequence_number": 2})
                raise RuntimeError("injected transaction failure")
        assert await store.load(key) == {"sequence_number": 1}
        assert not await store.exists(material)

        writers = [PostgresReportSessionStore(dsn, scope, tmp_path) for _ in range(4)]
        await asyncio.gather(*[
            writer.update(key, lambda row: {"sequence_number": row["sequence_number"] + 1})
            for writer in writers
        ])
        assert await store.load(key) == {"sequence_number": 5}
        other_scope = PostgresReportSessionStore(dsn, uuid4().hex, tmp_path / "other-scope")
        assert not await other_scope.exists(key)
        await store.purge_prefix("report_lifecycle/thread-1/")
        legacy.unlink()
        assert not await store.exists(key)

    if sys.platform == "win32":
        with asyncio.Runner(loop_factory=asyncio.SelectorEventLoop) as runner:
            runner.run(run())
    else:
        asyncio.run(run())
