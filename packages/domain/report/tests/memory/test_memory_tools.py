from __future__ import annotations

import asyncio
from contextlib import contextmanager
from io import BytesIO

import pytest

from crypto_agent_domain.report.tools import ToolExecutionContext, ToolExecutor
from crypto_agent_domain.report.tools.registries import build_memory_tool_registry, build_orchestrator_public_tool_registry
from crypto_agent_domain.report.domain.report_memory import MemoryNamespace, ReportMemoryArtifactStore
from crypto_agent_domain.report.workflows.report_lifecycle.runtime_config import _build_lifecycle_store


def _context(tmp_path) -> ToolExecutionContext:
    return ToolExecutionContext(
        tenant_id="tenant",
        user_id="user",
        thread_id="thread",
        report_id="report",
        configurable={
            "lifecycle_root": str(tmp_path / "lifecycle"),
            "lifecycle_root_roots": [str(tmp_path)],
        },
    )


def test_memory_tools_execute_through_executor(tmp_path) -> None:
    async def run() -> None:
        executor = ToolExecutor(build_memory_tool_registry())
        context = _context(tmp_path)
        written = await executor.execute(
            "memory_write",
            {
                "memory_id": "m1", "memory_type": "fact", "subject": "system",
                "predicate": "level", "value": "3", "content": "system level is 3",
                "evidence_ids": ["e1"],
            },
            context,
        )
        assert written.result.data.record["memory_id"] == "m1"
        read = await executor.execute("memory_read", {"memory_id": "m1"}, context)
        assert read.result.data.record["value"] == "3"
        found = await executor.execute("memory_search", {"query": "level"}, context)
        assert [item["memory_id"] for item in found.result.data.records] == ["m1"]
        missing = await executor.execute("memory_search", {"query": "unrelated"}, context)
        assert missing.result.data.records == []

    asyncio.run(run())


def test_memory_write_requires_provenance(tmp_path) -> None:
    async def run() -> None:
        executor = ToolExecutor(build_memory_tool_registry())
        with pytest.raises(ValueError, match="requires source_refs or evidence_ids"):
            await executor.execute(
                "memory_write",
                {"memory_id": "m1", "memory_type": "fact", "subject": "s", "predicate": "p", "value": "v", "content": "c"},
                _context(tmp_path),
            )

    asyncio.run(run())


def test_memory_tools_require_trusted_identity_and_root(tmp_path) -> None:
    async def run() -> None:
        executor = ToolExecutor(build_memory_tool_registry())
        with pytest.raises(ValueError, match="trusted tenant_id"):
            await executor.execute("memory_search", {"query": "x"}, ToolExecutionContext())
        bad = _context(tmp_path)
        bad.configurable["lifecycle_root"] = str(tmp_path.parent / "outside")
        with pytest.raises(PermissionError, match="outside allowed roots"):
            await executor.execute("memory_search", {"query": "x"}, bad)

    asyncio.run(run())


def test_memory_tools_remain_internal_only() -> None:
    memory_registry = build_memory_tool_registry()
    assert all(tool.exposure.value == "INTERNAL_ONLY" for tool in memory_registry._tools.values())
    assert not {"memory_read", "memory_search", "memory_write"}.intersection(
        build_orchestrator_public_tool_registry()._tools
    )


def test_artifact_read_uses_physical_lifecycle_scope(tmp_path) -> None:
    class FakeObjectStore:
        default_bucket = "bucket"

        def __init__(self) -> None:
            self.objects = {}

        def put_object(self, object_name, data, content_type="application/octet-stream"):
            self.objects[object_name] = data
            return f"s3://bucket/{object_name}"

        @contextmanager
        def get_object_stream(self, object_name):
            yield BytesIO(self.objects[object_name])

    async def run() -> None:
        context = _context(tmp_path)
        context.configurable["lifecycle_physical_namespace"] = True
        context.configurable["tenant_id"] = context.tenant_id
        context.configurable["user_id"] = context.user_id
        context.configurable["thread_id"] = context.thread_id
        object_store = FakeObjectStore()
        context.configurable["memory_artifact_object_store"] = object_store
        namespace = MemoryNamespace(
            tenant_id="tenant", owner_user_id="user", thread_id="thread",
            report_id="report",
        )
        artifacts = ReportMemoryArtifactStore(object_store)
        reference = artifacts.put_json(namespace, "events", {"value": "scoped"})
        manifest = artifacts.build_manifest(namespace, "events", reference)
        scoped_store = _build_lifecycle_store(
            {"configurable": context.configurable}
        ).session_store
        await scoped_store.save(
            f"report_memory/{namespace.namespace_id}/artifacts/{manifest.artifact_id}",
            manifest.to_dict(),
        )

        result = await ToolExecutor(build_memory_tool_registry()).execute(
            "artifact_read", {"artifact_id": manifest.artifact_id}, context,
        )
        assert result.result.data.payload == {"value": "scoped"}

    asyncio.run(run())
