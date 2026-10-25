from __future__ import annotations

import asyncio
from pathlib import Path

import pytest

from crypto_agent_domain.report import mcp_server
from crypto_agent_domain.report.workflows.report_lifecycle.lifecycle import (
    ArtifactStatus,
    MaterialRevision,
    ReportArtifact,
    ReportSession,
)


def _set_identity(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.setenv(mcp_server.MCP_TENANT_ID_ENV, "tenant-a")
    monkeypatch.setenv(mcp_server.MCP_USER_ID_ENV, "user-a")
    monkeypatch.setenv(mcp_server.REPORT_RUNTIME_ROOT_ENV, str(tmp_path))


def test_mcp_server_requires_process_identity(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv(mcp_server.MCP_TENANT_ID_ENV, raising=False)
    monkeypatch.delenv(mcp_server.MCP_USER_ID_ENV, raising=False)

    with pytest.raises(RuntimeError, match=mcp_server.MCP_TENANT_ID_ENV):
        mcp_server._identity()


def test_mcp_server_registers_report_tools_and_resource() -> None:
    async def run() -> None:
        tools = await mcp_server.mcp.list_tools()
        assert {tool.name for tool in tools} == {
            "generate_report",
            "get_report_status",
            "submit_report_materials",
        }
        templates = await mcp_server.mcp.list_resource_templates()
        assert {template.uriTemplate for template in templates} == {"report://{thread_id}/status"}

    asyncio.run(run())


def test_status_uses_identity_scoped_lifecycle_store(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    async def run() -> None:
        _set_identity(monkeypatch, tmp_path)
        store = mcp_server._store("tenant-a", "user-a")
        session = ReportSession(
            thread_id="thread-a",
            owner_user_id="user-a",
            active_report_id="report-a",
            active_version_id="version-a",
            active_material_revision=MaterialRevision(revision_id="revision-a"),
            report_index={
                "version-a": ReportArtifact(
                    report_id="report-a",
                    version_id="version-a",
                    status=ArtifactStatus.PUBLISHED,
                )
            },
        )
        await store.save_session(session, expected_sequence=0)

        status = await mcp_server._load_status("thread-a")

        assert status.thread_id == "thread-a"
        assert status.material_ready is True
        assert status.material_revision_id == "revision-a"
        assert status.active_report_id == "report-a"
        assert status.active_version_id == "version-a"
        assert status.artifact_status == "published"
        assert status.report_generated is True

    asyncio.run(run())


def test_lifecycle_tool_injects_identity_and_returns_safe_summary(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    class FakeGraph:
        def __init__(self) -> None:
            self.state = None
            self.config = None

        async def ainvoke(self, state, config):  # noqa: ANN001
            self.state = state
            self.config = config
            return {
                "lifecycle_status": "passed",
                "material_revision_id": "revision-a",
                "material_evidence_ids": ["ev-a"],
                "active_report_id": "report-a",
                "active_version_id": "version-a",
                "artifact_status": "published",
                "download_ref": "/v1/report/download?artifact_id=opaque",
                "final_report_path": "/private/server/report.docx",
                "final_message": "报告已生成",
                "report_generated": True,
            }

    async def run() -> None:
        _set_identity(monkeypatch, tmp_path)
        graph = FakeGraph()
        monkeypatch.setattr(mcp_server, "orchestrator", graph)

        result = await mcp_server._run_lifecycle("thread-a", "确认生成报告", "generate_report")

        assert graph.state["tenant_id"] == "tenant-a"
        assert graph.state["owner_user_id"] == "user-a"
        assert graph.state["thread_id"] == "thread-a"
        assert graph.state["intent_kind"] == "generate_report"
        assert graph.config["configurable"]["lifecycle_physical_namespace"] is True
        assert result.status == "passed"
        assert result.download_ref.endswith("artifact_id=opaque")
        assert "final_report_path" not in result.model_dump()

    asyncio.run(run())


def test_lifecycle_tool_rejects_empty_material(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    async def run() -> None:
        _set_identity(monkeypatch, tmp_path)
        with pytest.raises(ValueError, match="text must not be empty"):
            await mcp_server._run_lifecycle("thread-a", "   ", "manage_materials")

    asyncio.run(run())
