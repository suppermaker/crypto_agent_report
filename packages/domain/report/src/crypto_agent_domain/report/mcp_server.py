from __future__ import annotations

import hashlib
import os
from pathlib import Path
from typing import Any

from langchain_core.messages import HumanMessage
from mcp.server.fastmcp import FastMCP
from pydantic import BaseModel, Field

from crypto_agent_domain.report.workflows.report_lifecycle.graph_builder import orchestrator
from crypto_agent_domain.report.integrations.postgres_writer_store import WriterRunProgress, load_latest_writer_progress
from crypto_agent_domain.report.tools.sessions import physical_session_key
from crypto_agent_domain.report.workflows.report_lifecycle.lifecycle import (
    FileReportLifecycleStore,
    ReportSession,
    validate_thread_id,
    validate_user_id,
)
from crypto_agent_domain.report.workflows.report_lifecycle.runtime_config import (
    DEFAULT_RUNTIME_ROOT,
    _build_lifecycle_store,
    _lifecycle_runtime_config,
    _writer_database_url,
)

MCP_TENANT_ID_ENV = "CRYPTO_AGENT_MCP_TENANT_ID"
MCP_USER_ID_ENV = "CRYPTO_AGENT_MCP_USER_ID"
REPORT_RUNTIME_ROOT_ENV = "CRYPTO_AGENT_REPORT_RUNTIME_ROOT"

mcp = FastMCP(
    "crypto-agent-report",
    instructions=(
        "Manage report materials, generate a cryptographic assessment report, and inspect "
        "the current report lifecycle. Identity is injected by the server process and cannot "
        "be selected by tool arguments."
    ),
)


class ReportStatus(BaseModel):
    thread_id: str
    material_ready: bool
    material_revision_id: str | None = None
    evidence_count: int = 0
    active_report_id: str | None = None
    active_version_id: str | None = None
    writer_progress: WriterRunProgress | None = None
    report_generated: bool = False
    artifact_status: str | None = None
    pending_memory_sync_count: int = 0
    updated_at: str


class LifecycleResult(BaseModel):
    thread_id: str
    status: str
    message: str = ""
    material_revision_id: str | None = None
    evidence_count: int = 0
    active_report_id: str | None = None
    active_version_id: str | None = None
    report_generated: bool = False
    artifact_status: str | None = None
    download_ref: str | None = None
    error: dict[str, Any] = Field(default_factory=dict)


def _required_env(name: str) -> str:
    value = str(os.environ.get(name) or "").strip()
    if not value:
        raise RuntimeError(f"{name} is required for the report MCP server")
    return value


def _identity() -> tuple[str, str]:
    tenant_id = _required_env(MCP_TENANT_ID_ENV)
    user_id = validate_user_id(_required_env(MCP_USER_ID_ENV))
    return tenant_id, user_id

def _runtime_root() -> Path:
    return Path(os.environ.get(REPORT_RUNTIME_ROOT_ENV, str(DEFAULT_RUNTIME_ROOT))).expanduser().resolve()


def _store(tenant_id: str, user_id: str) -> FileReportLifecycleStore:
    runtime_root = _runtime_root()
    config = _lifecycle_runtime_config(
        {"report_runtime_root": str(runtime_root)},
        {
            "configurable": {
                "tenant_id": tenant_id,
                "user_id": user_id,
                "report_runtime_root": str(runtime_root),
                "lifecycle_physical_namespace": True,
            }
        },
    )
    return _build_lifecycle_store(config)


def _config(thread_id: str, tenant_id: str, user_id: str, *, intent_kind: str) -> dict[str, Any]:
    runtime_root = _runtime_root()
    digest = hashlib.sha256(f"{tenant_id}\0{user_id}\0{thread_id}".encode("utf-8")).hexdigest()[:20]
    return {
        "recursion_limit": 100,
        "configurable": {
            "tenant_id": tenant_id,
            "user_id": user_id,
            "thread_id": thread_id,
            "logical_thread_id": thread_id,
            "checkpoint_ns": "",
            "lifecycle_physical_namespace": True,
            "report_runtime_root": str(runtime_root),
            "report_id": f"report_{digest}",
            "intent_kind": intent_kind,
        },
    }


def _status_from_session(session: ReportSession) -> ReportStatus:
    revision = session.active_material_revision
    artifact = session.report_index.get(session.active_version_id or "")
    return ReportStatus(
        thread_id=session.thread_id,
        material_ready=revision is not None,
        material_revision_id=revision.revision_id if revision is not None else None,
        evidence_count=len(session.evidence_index),
        active_report_id=session.active_report_id,
        active_version_id=session.active_version_id,
        report_generated=bool(session.active_report_id and session.active_version_id),
        artifact_status=artifact.status.value if artifact is not None else None,
        pending_memory_sync_count=sum(
            1 for entry in session.memory_sync_journal.values() if entry.status != "completed"
        ),
        updated_at=session.updated_at,
    )


def _last_message_text(result: dict[str, Any]) -> str:
    final_message = result.get("final_message")
    if isinstance(final_message, str) and final_message.strip():
        return final_message
    messages = result.get("messages") or []
    if messages:
        content = getattr(messages[-1], "content", "")
        if isinstance(content, str):
            return content
    service_result = result.get("service_result")
    message = getattr(service_result, "message", "")
    return message if isinstance(message, str) else ""


def _result_summary(thread_id: str, result: dict[str, Any]) -> LifecycleResult:
    error = result.get("lifecycle_error")
    return LifecycleResult(
        thread_id=thread_id,
        status=str(result.get("lifecycle_status") or "completed"),
        message=_last_message_text(result),
        material_revision_id=result.get("material_revision_id"),
        evidence_count=int(result.get("evidence_count") or len(result.get("material_evidence_ids") or [])),
        active_report_id=result.get("active_report_id"),
        active_version_id=result.get("active_version_id"),
        report_generated=bool(result.get("report_generated")),
        artifact_status=result.get("artifact_status"),
        download_ref=result.get("download_ref"),
        error=dict(error) if isinstance(error, dict) else {},
    )


async def _load_status(thread_id: str) -> ReportStatus:
    safe_thread_id = validate_thread_id(thread_id)
    tenant_id, user_id = _identity()
    session = await _store(tenant_id, user_id).load_session(safe_thread_id, user_id)
    status = _status_from_session(session)
    dsn = _writer_database_url()
    if dsn is not None:
        namespace = physical_session_key("report-writer", tenant_id, user_id, safe_thread_id)
        status.writer_progress = await load_latest_writer_progress(dsn, namespace)
    return status


async def _run_lifecycle(thread_id: str, text: str, intent_kind: str) -> LifecycleResult:
    safe_thread_id = validate_thread_id(thread_id)
    if not text.strip():
        raise ValueError("text must not be empty")
    tenant_id, user_id = _identity()
    state = {
        "messages": [HumanMessage(content=text)],
        "tenant_id": tenant_id,
        "thread_id": safe_thread_id,
        "owner_user_id": user_id,
        "user_text": text,
        "orchestrator_lifecycle": True,
        "intent_kind": intent_kind,
    }
    result = await orchestrator.ainvoke(
        state,
        config=_config(safe_thread_id, tenant_id, user_id, intent_kind=intent_kind),
    )
    return _result_summary(safe_thread_id, result)


@mcp.tool()
async def get_report_status(thread_id: str) -> ReportStatus:
    """Return material, writer progress, and the published-report status for one thread."""
    return await _load_status(thread_id)


@mcp.tool()
async def submit_report_materials(
    thread_id: str,
    material_text: str = Field(
        min_length=1,
        description="Report material supplied by the authenticated user for extraction and indexing.",
    ),
) -> LifecycleResult:
    """Extract, validate, index, and persist report material using the existing lifecycle graph."""
    return await _run_lifecycle(thread_id, material_text, "manage_materials")


@mcp.tool()
async def generate_report(
    thread_id: str,
    instruction: str = Field(
        default="确认生成密测报告正文",
        min_length=1,
        description="Generation instruction. The active material revision remains authoritative.",
    ),
) -> LifecycleResult:
    """Generate, audit, render, and publish a report from the active material revision."""
    return await _run_lifecycle(thread_id, instruction, "generate_report")


@mcp.resource("report://{thread_id}/status")
async def report_status_resource(thread_id: str) -> str:
    """Read-only JSON status resource for an authenticated report thread."""
    return (await _load_status(thread_id)).model_dump_json()


def main() -> None:
    _identity()
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
