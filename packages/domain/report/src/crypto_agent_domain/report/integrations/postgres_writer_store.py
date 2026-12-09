"""Durable Report Writer runs and immutable pre-render snapshots."""
from __future__ import annotations

import asyncio
import logging
import os
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any, AsyncIterator

from pydantic import BaseModel

LOGGER = logging.getLogger("crypto_agent.report.writer.storage")
DATABASE_ENV = "CRYPTO_AGENT_REPORT_DATABASE_URL"
_SCHEMA = Path(__file__).resolve().parents[1] / "assets" / "sql" / "report_writer_v1.sql"


class WriterRunBusy(RuntimeError):
    """Another worker owns this generation run."""


class WriterSnapshot(BaseModel):
    generated_data: dict[str, Any]
    section_evidence_map: dict[str, list[str]]
    chapter_evidence_bundles: dict[str, dict[str, Any]]
    evidence_quality_reports: dict[str, dict[str, Any]]


class WriterChapterProgress(BaseModel):
    chapter_id: str
    status: str
    attempts: int = 0
    error_class: str | None = None


class WriterRunProgress(BaseModel):
    run_id: str
    status: str
    updated_at: str
    error_class: str | None = None
    chapters: list[WriterChapterProgress]


class PostgresWriterRun:
    def __init__(self, connection: Any, namespace_id: str, run_id: str) -> None:
        self.connection = connection
        self.key = (namespace_id, run_id)
        self.run_id = run_id

    async def completed_chapters(self) -> list[tuple[str, dict[str, Any], dict[str, Any] | None]]:
        cursor = await self.connection.execute(
            """SELECT chapter_id, result, evidence FROM report_writer_chapter
            WHERE namespace_id = %s AND run_id = %s AND status = 'succeeded'""",
            self.key,
        )
        return await cursor.fetchall()

    async def start_chapter(self, chapter_id: str) -> None:
        cursor = await self.connection.execute(
            """INSERT INTO report_writer_chapter (namespace_id, run_id, chapter_id, status, attempts)
            VALUES (%s, %s, %s, 'running', 1)
            ON CONFLICT (namespace_id, run_id, chapter_id) DO UPDATE SET
                status = 'running', attempts = report_writer_chapter.attempts + 1,
                result = NULL, evidence = NULL, error_class = NULL, updated_at = now()
            WHERE report_writer_chapter.status <> 'succeeded'""",
            (*self.key, chapter_id),
        )
        if cursor.rowcount != 1:
            raise RuntimeError(f"Refusing to restart a completed report chapter: {chapter_id}")
        LOGGER.info("chapter started run_id=%s chapter_id=%s", self.run_id, chapter_id)

    async def complete_chapter(
        self, chapter_id: str, result: dict[str, Any], evidence: dict[str, Any] | None,
    ) -> None:
        from psycopg.types.json import Json

        cursor = await self.connection.execute(
            """UPDATE report_writer_chapter SET status = 'succeeded', result = %s, evidence = %s,
                error_class = NULL, updated_at = now()
            WHERE namespace_id = %s AND run_id = %s AND chapter_id = %s AND status = 'running'""",
            (Json(result), Json(evidence) if evidence is not None else None, *self.key, chapter_id),
        )
        if cursor.rowcount != 1:
            raise RuntimeError(f"Report chapter is not running: {chapter_id}")
        LOGGER.info("chapter committed run_id=%s chapter_id=%s", self.run_id, chapter_id)

    async def record_chapter_status(self, chapter_id: str, status: str, error_class: str | None = None) -> None:
        cursor = await self.connection.execute(
            """INSERT INTO report_writer_chapter (namespace_id, run_id, chapter_id, status, error_class)
            VALUES (%s, %s, %s, %s, %s)
            ON CONFLICT (namespace_id, run_id, chapter_id) DO UPDATE SET
                status = EXCLUDED.status, result = NULL, evidence = NULL,
                error_class = EXCLUDED.error_class, updated_at = now()
            WHERE report_writer_chapter.status <> 'succeeded'""",
            (*self.key, chapter_id, status, error_class),
        )
        if cursor.rowcount != 1:
            raise RuntimeError(f"Refusing to change a completed report chapter: {chapter_id}")
        LOGGER.info(
            "chapter status run_id=%s chapter_id=%s status=%s error_class=%s",
            self.run_id, chapter_id, status, error_class,
        )

    async def ready_snapshot(self) -> WriterSnapshot | None:
        cursor = await self.connection.execute(
            """SELECT snapshot FROM report_writer_run
            WHERE namespace_id = %s AND run_id = %s AND status = 'ready'""",
            self.key,
        )
        row = await cursor.fetchone()
        return WriterSnapshot.model_validate(row[0]) if row is not None else None

    async def seal(self, snapshot: WriterSnapshot) -> None:
        from psycopg.types.json import Json

        cursor = await self.connection.execute(
            """UPDATE report_writer_run SET status = 'ready', snapshot = %s, error_class = NULL,
                updated_at = now()
            WHERE namespace_id = %s AND run_id = %s AND status = 'running'""",
            (Json(snapshot.model_dump(mode="json")), *self.key),
        )
        if cursor.rowcount != 1:
            raise RuntimeError(f"Report run cannot be sealed: {self.run_id}")
        LOGGER.info("pre-render snapshot sealed run_id=%s", self.run_id)

    async def fail(self, error_class: str) -> None:
        await self.connection.execute(
            """UPDATE report_writer_run SET status = 'failed', error_class = %s, updated_at = now()
            WHERE namespace_id = %s AND run_id = %s AND status = 'running'""",
            (error_class, *self.key),
        )
        LOGGER.info("report writing failed run_id=%s error_class=%s", self.run_id, error_class)


def connect_report_postgres(dsn: str):
    from psycopg import AsyncConnection

    return AsyncConnection.connect(dsn, autocommit=True, connect_timeout=10)


@asynccontextmanager
async def open_writer_run(
    dsn: str, *, namespace_id: str, run_id: str, input_hash: str, chapter_ids: tuple[str, ...] = (),
) -> AsyncIterator[PostgresWriterRun]:
    from psycopg.types.json import Json

    async with await connect_report_postgres(dsn) as connection:
        namespace_lock = await connection.execute(
            "SELECT pg_try_advisory_lock_shared(hashtextextended(%s, 0))",
            (f"report-writer-namespace:{namespace_id}",),
        )
        if not (await namespace_lock.fetchone())[0]:
            raise WriterRunBusy("Report namespace deletion is running")
        deleted = await connection.execute(
            "SELECT 1 FROM report_writer_deleted_namespace WHERE namespace_id = %s",
            (namespace_id,),
        )
        if await deleted.fetchone() is not None:
            raise PermissionError("Report writer namespace is deleted")
        lock = await connection.execute(
            "SELECT pg_try_advisory_lock(hashtextextended(%s, 0))",
            (f"report-writer:{namespace_id}:{run_id}",),
        )
        if not (await lock.fetchone())[0]:
            LOGGER.info("report run already owned namespace=%s run_id=%s", namespace_id, run_id)
            raise WriterRunBusy(f"Report generation is already running: {run_id}")
        cursor = await connection.execute(
            """INSERT INTO report_writer_run (namespace_id, run_id, input_hash, status, chapter_ids)
            VALUES (%s, %s, %s, 'running', %s)
            ON CONFLICT (namespace_id, run_id) DO UPDATE SET
                status = CASE WHEN report_writer_run.status = 'ready' THEN 'ready' ELSE 'running' END,
                error_class = NULL, updated_at = now()
            WHERE report_writer_run.input_hash = EXCLUDED.input_hash
            RETURNING status""",
            (namespace_id, run_id, input_hash, Json(list(chapter_ids))),
        )
        row = await cursor.fetchone()
        if row is None:
            raise ValueError("Report generation run inputs changed")
        run = PostgresWriterRun(connection, namespace_id, run_id)
        LOGGER.info("report run opened namespace=%s run_id=%s status=%s", namespace_id, run_id, row[0])
        try:
            yield run
        except Exception as exc:
            await run.fail(type(exc).__name__)
            raise


async def load_writer_snapshot(dsn: str, namespace_id: str, run_id: str) -> WriterSnapshot:
    async with await connect_report_postgres(dsn) as connection:
        snapshot = await PostgresWriterRun(connection, namespace_id, run_id).ready_snapshot()
    if snapshot is None:
        raise FileNotFoundError(f"Completed report writer snapshot not found: {run_id}")
    return snapshot


async def load_writer_chapter(dsn: str, namespace_id: str, run_id: str, chapter_id: str) -> Any:
    async with await connect_report_postgres(dsn) as connection:
        cursor = await connection.execute(
            """SELECT json_extract_path(snapshot, 'generated_data', %s)
            FROM report_writer_run WHERE namespace_id = %s AND run_id = %s AND status = 'ready'""",
            (chapter_id, namespace_id, run_id),
        )
        row = await cursor.fetchone()
    if row is None or row[0] is None:
        raise FileNotFoundError(f"Published report chapter not found: {chapter_id}")
    return row[0]


async def load_latest_writer_progress(dsn: str, namespace_id: str) -> WriterRunProgress | None:
    async with await connect_report_postgres(dsn) as connection:
        cursor = await connection.execute(
            """SELECT run.run_id, run.status, run.error_class,
                GREATEST(run.updated_at, (
                    SELECT max(c.updated_at) FROM report_writer_chapter c
                    WHERE c.namespace_id = run.namespace_id AND c.run_id = run.run_id
                )) AS latest_update, run.chapter_ids,
                COALESCE((
                    SELECT json_agg(json_build_object('chapter_id', c.chapter_id, 'status', c.status,
                        'attempts', c.attempts, 'error_class', c.error_class))
                    FROM report_writer_chapter c
                    WHERE c.namespace_id = run.namespace_id AND c.run_id = run.run_id
                ), '[]'::json)
            FROM report_writer_run run WHERE run.namespace_id = %s
            ORDER BY latest_update DESC, run.run_id LIMIT 1""",
            (namespace_id,),
        )
        row = await cursor.fetchone()
    if row is None:
        return None
    run_id, status, error_class, updated_at, chapter_ids, chapter_records = row
    progress = {record["chapter_id"]: WriterChapterProgress.model_validate(record) for record in chapter_records}
    return WriterRunProgress(
        run_id=run_id, status=status, updated_at=updated_at.isoformat(), error_class=error_class,
        chapters=[
            progress.get(chapter_id) or WriterChapterProgress(chapter_id=chapter_id, status="pending")
            for chapter_id in dict.fromkeys([*chapter_ids, *progress])
        ],
    )


async def delete_writer_namespace(dsn: str, namespace_id: str) -> None:
    async with await connect_report_postgres(dsn) as connection:
        async with connection.transaction():
            lock = await connection.execute(
                "SELECT pg_try_advisory_xact_lock(hashtextextended(%s, 0))",
                (f"report-writer-namespace:{namespace_id}",),
            )
            if not (await lock.fetchone())[0]:
                raise WriterRunBusy("Report writer namespace is still in use")
            await connection.execute(
                """INSERT INTO report_writer_deleted_namespace (namespace_id) VALUES (%s)
                ON CONFLICT (namespace_id) DO NOTHING""",
                (namespace_id,),
            )
            await connection.execute("DELETE FROM report_writer_run WHERE namespace_id = %s", (namespace_id,))
    LOGGER.info("report writer namespace deleted namespace=%s", namespace_id)


async def migrate_writer_schema(dsn: str) -> None:
    async with await connect_report_postgres(dsn) as connection:
        async with connection.transaction():
            await connection.execute(_SCHEMA.read_text(encoding="utf-8"))


if __name__ == "__main__":
    asyncio.run(migrate_writer_schema(os.environ[DATABASE_ENV]))
