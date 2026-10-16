from __future__ import annotations

import os
import asyncio
import concurrent.futures
import time
from pathlib import Path

import pytest

from crypto_agent_domain.report.tools import FileReadTool, ToolExecutor, build_default_tool_registry
from crypto_agent_domain.report.tools.core import (
    ToolExecutionContext,
    ToolFormattingError,
    ToolPermissionError,
    ToolRegistrationError,
)
from crypto_agent_domain.report.tools.sessions import (
    FileSessionStore,
    build_report_image_session_store,
    cleanup_report_image_sessions,
    image_session_key,
    load_report_image_session,
    report_image_session_path,
    scoped_image_session_key,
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


def test_executor_rejects_formatted_output_over_tool_limit() -> None:
    async def run() -> None:
        registry = build_default_tool_registry()
        executor = ToolExecutor(registry)
        original_limit = FileReadTool.max_result_size_chars
        FileReadTool.max_result_size_chars = 1
        try:
            with pytest.raises(ToolFormattingError, match="exceeds max_result_size_chars"):
                await executor.execute(
                    FileReadTool.name,
                    {"path": "packages/domain/report/pyproject.toml", "limit": 1},
                    ToolExecutionContext(allowed_roots=[os.getcwd()]),
                )
        finally:
            FileReadTool.max_result_size_chars = original_limit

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


def test_file_session_store_update_serializes_concurrent_mutations(tmp_path: Path) -> None:
    store = FileSessionStore(tmp_path)

    async def increment() -> None:
        def updater(current: dict[str, object]) -> dict[str, object]:
            return {"count": int(current.get("count", 0)) + 1}

        await store.update("counter", updater)

    def run_increment() -> None:
        asyncio.run(increment())

    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as executor:
        list(executor.map(lambda _: run_increment(), range(40)))

    assert asyncio.run(store.load("counter")) == {"count": 40}


def test_report_image_session_helpers_share_one_key_protocol(tmp_path: Path) -> None:
    async def run() -> None:
        store = build_report_image_session_store(tmp_path)
        assert image_session_key("thread:1").startswith("thread_1--")
        assert image_session_key("tenant@thread") != image_session_key("tenant#thread")
        assert report_image_session_path("thread:1", tmp_path) == tmp_path.resolve() / f"{image_session_key('thread:1')}.json"

        await save_report_image_session("thread:1", {"ok": True}, store)
        assert await load_report_image_session("thread:1", store) == {"ok": True}

    asyncio.run(run())


def test_report_image_session_key_rejects_missing_or_placeholder_thread_id() -> None:
    for value in ["", "   ", "default_user", "default_thread", "!!!"]:
        with pytest.raises(ValueError):
            image_session_key(value)


def test_report_image_session_cleanup_uses_store_root(tmp_path: Path) -> None:
    nested = tmp_path / "tenant" / "user"
    nested.mkdir(parents=True)
    old_file = nested / "old.json"
    old_file.write_text("{}", encoding="utf-8")
    old_time = time.time() - 10_000
    os.utime(old_file, (old_time, old_time))

    recent_file = tmp_path / "recent.json"
    recent_file.write_text("{}", encoding="utf-8")

    deleted_count = cleanup_report_image_sessions(tmp_path, max_age_seconds=1, max_storage_size_mb=1)

    assert deleted_count == 1
    assert not old_file.exists()
    assert recent_file.exists()


def test_scoped_image_session_key_isolates_tenant_and_user() -> None:
    baseline = scoped_image_session_key("tenant-a", "user-a", "thread-a")
    assert baseline != scoped_image_session_key("tenant-b", "user-a", "thread-a")
    assert baseline != scoped_image_session_key("tenant-a", "user-b", "thread-a")
    assert baseline != scoped_image_session_key("tenant-a", "user-a", "thread-b")



def test_executor_enforces_deadline_and_call_budget() -> None:
    from pydantic import BaseModel

    from crypto_agent_domain.report.tools.base import ToolResult
    from crypto_agent_domain.report.tools.core import BaseTool, ToolBudgetExceededError, ToolTimeoutError
    from crypto_agent_domain.report.tools.core.registry import ToolRegistry

    class Input(BaseModel):
        value: int

    class Output(BaseModel):
        value: int

    class SlowReadTool(BaseTool[Input, Output]):
        name = "slow_read"
        input_model = Input
        output_model = Output
        is_read_only = True
        is_concurrency_safe = True

        async def execute(self, args, context):
            await asyncio.sleep(0.05)
            return ToolResult(data=Output(value=args.value))

    async def run() -> None:
        registry = ToolRegistry()
        registry.register(SlowReadTool())
        executor = ToolExecutor(registry)
        with pytest.raises(ToolTimeoutError):
            await executor.execute(
                "slow_read",
                {"value": 1},
                ToolExecutionContext(thread_id="thread", tool_timeout_seconds=0.001),
            )
        with pytest.raises(ToolBudgetExceededError):
            await executor.execute(
                "slow_read",
                {"value": 2},
                ToolExecutionContext(thread_id="thread", max_tool_calls=1),
            )

    asyncio.run(run())


def test_executor_deduplicates_read_only_and_idempotent_write_calls() -> None:
    from pydantic import BaseModel

    from crypto_agent_domain.report.tools.base import ToolResult
    from crypto_agent_domain.report.tools.core import BaseTool
    from crypto_agent_domain.report.tools.core.registry import ToolRegistry

    class Input(BaseModel):
        value: int

    class Output(BaseModel):
        executions: int

    class CountingTool(BaseTool[Input, Output]):
        name = "counting"
        input_model = Input
        output_model = Output
        is_read_only = True
        is_concurrency_safe = True

        def __init__(self) -> None:
            self.executions = 0

        async def execute(self, args, context):
            self.executions += 1
            return ToolResult(data=Output(executions=self.executions))

    class WriteTool(CountingTool):
        name = "write_counting"
        is_read_only = False

    async def run() -> None:
        registry = ToolRegistry()
        read = CountingTool()
        write = WriteTool()
        registry.register(read)
        registry.register(write)
        executor = ToolExecutor(registry)
        context = ToolExecutionContext(tenant_id="tenant", user_id="user", thread_id="thread", version_id="v1")

        first = await executor.execute("counting", {"value": 1}, context)
        second = await executor.execute("counting", {"value": 1}, context)
        assert read.executions == 1
        assert first.metadata["cache_hit"] is False
        assert second.metadata["cache_hit"] is True

        await executor.execute("write_counting", {"value": 1}, context)
        await executor.execute("write_counting", {"value": 1}, context)
        assert write.executions == 2

        idempotent = context.model_copy(update={"idempotency_key": "operation-1"})
        await executor.execute("write_counting", {"value": 2}, idempotent)
        cached = await executor.execute("write_counting", {"value": 2}, idempotent)
        assert write.executions == 3
        assert cached.metadata["cache_hit"] is True

    asyncio.run(run())
