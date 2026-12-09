"""Import legacy, tenant-scoped Report session metadata while workers are stopped."""
from __future__ import annotations

import argparse
import asyncio
import json
import os
import re
from pathlib import Path

from crypto_agent_domain.report.integrations.postgres_session_store import PostgresReportSessionStore
from crypto_agent_domain.report.integrations.postgres_writer_store import DATABASE_ENV, migrate_writer_schema

STATE_DIRECTORIES = ("report_lifecycle", "report_memory", "report_memory_deletions")


async def migrate(runtime_root: Path, dsn: str) -> None:
    lifecycle = runtime_root.resolve() / "lifecycle"
    legacy_roots = [lifecycle / name for name in STATE_DIRECTORIES]
    if any(path.exists() for path in legacy_roots):
        raise ValueError("Convert unscoped Report lifecycle data to its trusted tenant/user scope before importing")
    await migrate_writer_schema(dsn)
    scopes = lifecycle / "scopes"
    if not scopes.is_dir():
        print("No legacy Report session scopes found.")
        return
    for scope in sorted(scopes.iterdir()):
        if scope.is_symlink() or not scope.is_dir() or not re.fullmatch(r"[a-f0-9]{64}", scope.name):
            raise ValueError(f"Invalid Report session scope directory: {scope}")
        entries = {}
        for name in STATE_DIRECTORIES:
            directory = scope / name
            if directory.is_symlink():
                raise ValueError(f"Report session state directory is a symlink: {directory}")
            for file in sorted(directory.rglob("*.json")):
                relative = file.relative_to(scope)
                if "version_files" in relative.parts:
                    continue
                if file.is_symlink() or not file.resolve().is_relative_to(scope):
                    raise ValueError(f"Report session file escapes its scope: {file}")
                entries[relative.with_suffix("").as_posix()] = json.loads(file.read_text(encoding="utf-8"))
        store = PostgresReportSessionStore(dsn, scope.name, scope)
        await store.import_legacy(entries)
        print(f"Imported {len(entries)} Report records for scope {scope.name}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runtime-root", type=Path, required=True)
    args = parser.parse_args()
    asyncio.run(migrate(args.runtime_root, os.environ[DATABASE_ENV]))


if __name__ == "__main__":
    main()
