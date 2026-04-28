from __future__ import annotations

import os
import asyncio
import time
from pathlib import Path

import pytest

from crypto_agent_domain.report.tools import FileReadTool, ToolExecutor, build_default_tool_registry
from crypto_agent_domain.report.tools.core import ToolExecutionContext, ToolPermissionError, ToolRegistrationError
from crypto_agent_domain.report.tools.sessions import (
    FileSessionStore,
    build_report_image_session_store,
    cleanup_report_image_sessions,
    image_session_key,
    load_report_image_session,
    report_image_session_path,
    save_report_image_session,
)


def test_executor_reads_file_and_preserves_formatted_output() -> None:
    async def run() -> None:
        registry = build_default_tool_registry()
        executor = ToolExecutor(registry)

        executed = await executor.execute(
            FileReadTool.name,
            {"path": "packages/domain/report/pyproject.toml", "limit": 2},
            ToolExecutionContext(allowed_roots=[os.getcwd()]),
        )

        assert executed.result.data.total_lines > 0
        assert "path=" in executed.formatted
        assert "total_lines=" in executed.formatted

    asyncio.run(run())


def test_executor_rejects_file_outside_allowed_roots() -> None:
    async def run() -> None:
        registry = build_default_tool_registry()
        executor = ToolExecutor(registry)

        with pytest.raises(ToolPermissionError):
            await executor.execute(
                FileReadTool.name,
                {"path": "/etc/passwd", "limit": 1},
                ToolExecutionContext(allowed_roots=[os.getcwd()]),
            )

    asyncio.run(run())


def test_registry_rejects_duplicate_tool_names() -> None:
    registry = build_default_tool_registry()

    with pytest.raises(ToolRegistrationError):
        registry.register(FileReadTool)


def test_file_session_store_rejects_path_escape(tmp_path: Path) -> None:
    async def run() -> None:
        store = FileSessionStore(tmp_path)
        await store.save("image_sessions/thread_a", {"ok": True})

        assert await store.load("image_sessions/thread_a") == {"ok": True}
        with pytest.raises(ValueError):
            store.path_for("../escape")

    asyncio.run(run())


def test_report_image_session_helpers_share_one_key_protocol(tmp_path: Path) -> None:
    async def run() -> None:
        store = build_report_image_session_store(tmp_path)
        assert image_session_key("thread:1") == "thread_1"
        assert report_image_session_path("thread:1", tmp_path) == tmp_path.resolve() / "thread_1.json"

        await save_report_image_session("thread:1", {"ok": True}, store)
        assert await load_report_image_session("thread:1", store) == {"ok": True}

    asyncio.run(run())


def test_report_image_session_key_rejects_missing_or_placeholder_thread_id() -> None:
    for value in ["", "   ", "default_user", "default_thread", "!!!"]:
        with pytest.raises(ValueError):
            image_session_key(value)


def test_report_image_session_cleanup_uses_store_root(tmp_path: Path) -> None:
    old_file = tmp_path / "old.json"
    old_file.write_text("{}", encoding="utf-8")
    old_time = time.time() - 10_000
    os.utime(old_file, (old_time, old_time))

    recent_file = tmp_path / "recent.json"
    recent_file.write_text("{}", encoding="utf-8")

    deleted_count = cleanup_report_image_sessions(tmp_path, max_age_seconds=1, max_storage_size_mb=1)

    assert deleted_count == 1
    assert not old_file.exists()
    assert recent_file.exists()
