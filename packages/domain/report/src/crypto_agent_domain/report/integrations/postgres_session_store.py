"""PostgreSQL backing for the Report lifecycle and its structured memory."""
from __future__ import annotations

import logging
from collections.abc import Callable
from contextlib import asynccontextmanager
from contextvars import ContextVar
from pathlib import Path
from typing import Any, AsyncIterator

from crypto_agent_domain.report.tools.sessions.base import ToolSessionStore
from .postgres_writer_store import connect_report_postgres

LOGGER = logging.getLogger("crypto_agent.report.session.storage")


class PostgresReportSessionStore(ToolSessionStore):
    def __init__(self, dsn: str, scope_id: str, root_dir: Path) -> None:
        self._dsn = dsn
        self.scope_id = scope_id
        # Versioned DOCX and filesystem locks still live on the shared runtime volume.
        self.root_dir = root_dir.resolve()
        self._active = ContextVar("report_session_pg_connection", default=None)

    def path_for(self, key: str) -> Path:
        segments = key.split("/")
        if any(not part or part in {".", ".."} or chr(92) in part or ":" in part for part in segments):
            raise ValueError("Invalid report session key")
        target = self.root_dir.joinpath(*segments).with_name(segments[-1] + ".json").resolve()
        target.relative_to(self.root_dir)
        return target

    @asynccontextmanager
    async def transaction(self) -> AsyncIterator[Any]:
        active = self._active.get()
        if active is not None:
            yield active
            return
        async with await connect_report_postgres(self._dsn) as connection:
            async with connection.transaction():
                token = self._active.set(connection)
                try:
                    yield connection
                finally:
                    self._active.reset(token)

    async def _read(self, connection: Any, key: str) -> dict[str, Any] | None:
        legacy_path = self.path_for(key)
        cursor = await connection.execute(
            "SELECT payload FROM report_session_state WHERE scope_id = %s AND state_key = %s",
            (self.scope_id, key),
        )
        row = await cursor.fetchone()
        if row is not None:
            return row[0]
        if legacy_path.is_file():
            raise RuntimeError(f"Legacy Report session data must be imported before using PostgreSQL: {key}")
        return None

    async def load(self, key: str) -> dict[str, Any]:
        async with self.transaction() as connection:
            return (await self._read(connection, key)) or {}

    async def exists(self, key: str) -> bool:
        async with self.transaction() as connection:
            return await self._read(connection, key) is not None

    async def _lock_key(self, connection: Any, key: str) -> None:
        self.path_for(key)
        await connection.execute(
            "SELECT pg_advisory_xact_lock(hashtextextended(%s, 0))",
            (f"report-session:{self.scope_id}:{key}",),
        )

    async def _write(self, connection: Any, key: str, data: dict[str, Any]) -> None:
        from psycopg.types.json import Json

        if not isinstance(data, dict):
            raise TypeError("Report session state must be a JSON object")
        await connection.execute(
            """INSERT INTO report_session_state (scope_id, state_key, payload)
            VALUES (%s, %s, %s) ON CONFLICT (scope_id, state_key) DO UPDATE
            SET payload = EXCLUDED.payload, updated_at = now()""",
            (self.scope_id, key, Json(data)),
        )

    async def save(self, key: str, data: dict[str, Any]) -> None:
        async with self.transaction() as connection:
            await self._lock_key(connection, key)
            await self._read(connection, key)
            await self._write(connection, key, data)

    async def update(
        self, key: str, updater: Callable[[dict[str, Any]], dict[str, Any]],
    ) -> dict[str, Any]:
        async with self.transaction() as connection:
            await self._lock_key(connection, key)
            updated = updater((await self._read(connection, key)) or {})
            await self._write(connection, key, updated)
            return updated

    async def purge_prefix(self, prefix: str, *, keep: str | None = None) -> None:
        async with self.transaction() as connection:
            await connection.execute(
                """DELETE FROM report_session_state
                WHERE scope_id = %s AND starts_with(state_key, %s) AND state_key IS DISTINCT FROM %s""",
                (self.scope_id, prefix, keep),
            )
        LOGGER.info("report session keys purged scope_id=%s prefix=%s", self.scope_id, prefix)

    async def import_legacy(self, entries: dict[str, dict[str, Any]]) -> None:
        from psycopg.types.json import Json

        async with self.transaction() as connection:
            for key, data in sorted(entries.items()):
                if not isinstance(data, dict):
                    raise TypeError(f"Legacy state is not a JSON object: {key}")
                await self._lock_key(connection, key)
                await connection.execute(
                    """INSERT INTO report_session_state (scope_id, state_key, payload)
                    VALUES (%s, %s, %s) ON CONFLICT (scope_id, state_key) DO NOTHING""",
                    (self.scope_id, key, Json(data)),
                )
                if await self._read(connection, key) != data:
                    raise RuntimeError(f"PostgreSQL state differs from legacy data at {key}")
        LOGGER.info("legacy report session keys imported scope_id=%s count=%s", self.scope_id, len(entries))
