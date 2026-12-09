from __future__ import annotations

import logging
from typing import Any

from langchain_core.messages import AIMessage
from langchain_core.runnables import RunnableConfig

from ..context import ReportState
from crypto_agent_domain.report.domain.report_memory import MemoryNamespace, ReportMemoryService
from ..runtime_config import (
    DEFAULT_RUNTIME_ROOT,
    _register_download_ref,
    _build_lifecycle_store,
    _configurable,
    _lifecycle_runtime_config,
    _load_run_snapshot,
)
from ..services import ReportPublishingInput, ReportPublishingService
from ..services.output_retention import cleanup_output_retention
from .base import (
    _emit_content,
    _fail_lifecycle_stage,
    _intent_from_state,
    _session_from_state,
)

LOGGER = logging.getLogger("crypto_agent.report.publish")


async def publish_report_node(state: ReportState, config: RunnableConfig) -> dict[str, Any]:
    session = _session_from_state(state)
    runtime_config = _lifecycle_runtime_config(state, config)
    store = _build_lifecycle_store(runtime_config)
    cfg = _configurable(runtime_config)
    snapshot = await _load_run_snapshot(state, cfg, session)
    cfg["thread_id"] = str(cfg.get("thread_id") or session.thread_id)
    cfg["user_id"] = str(cfg.get("user_id") or session.owner_user_id)
    final_report_path = str(state.get("final_report_path") or state.get("report_draft_path"))
    download_ref = str(cfg.get("download_ref") or state.get("download_ref") or "") or None
    publishing_input = ReportPublishingInput(
        report_id=cfg.get("report_id") or state.get("report_id"),
        parent_version_id=cfg.get("parent_version_id") or state.get("parent_version_id"),
        writer_artifact_ref=(
            f"postgresql://report-writer/{state['writer_run_id']}" if snapshot is not None else state.get("generated_data_path")
        ),
        generated_data_path=None if snapshot is not None else state.get("generated_data_path"),
        writer_run_id=state.get("writer_run_id"),
        generated_data=snapshot.generated_data if snapshot is not None else None,
        generated_data_roots=list(cfg.get("generated_data_roots") or []),
        report_draft_path=state.get("report_draft_path"),
        report_draft_roots=list(cfg.get("report_draft_roots") or cfg.get("render_output_roots") or []),
        final_report_path=final_report_path,
        final_report_roots=list(cfg.get("final_report_roots") or cfg.get("report_draft_roots") or []),
        download_ref=download_ref,
        audit_result=state.get("audit_result"),
        user_intent=_intent_from_state(state),
        section_titles=dict(cfg.get("section_titles") or {}),
        material_corpus_id=state.get("material_corpus_id"),
        section_evidence_map=snapshot.section_evidence_map if snapshot is not None else dict(state.get("section_evidence_map") or {}),
        section_dependency_map=dict(state.get("section_dependency_map") or state.get("dependency_map") or {}),
        retrieval_manifest_path=state.get("retrieval_manifest_path"),
    )
    cfg_memory = _configurable(runtime_config)
    memory_namespace = MemoryNamespace(
        tenant_id=str(state.get("tenant_id") or cfg_memory.get("tenant_id") or "crypto_agent"),
        owner_user_id=str(state.get("owner_user_id") or cfg_memory.get("user_id") or session.owner_user_id),
        thread_id=str(state.get("thread_id") or cfg_memory.get("thread_id") or session.thread_id),
        report_id=publishing_input.report_id,
        version_id=publishing_input.parent_version_id,
    )
    memory_service = ReportMemoryService(store.session_store)
    memory_state = await memory_service.load_state(memory_namespace)
    disputed_memory = [
        record for record in memory_state.records.values()
        if record.status.value in {"disputed", "stale"}
        and record.report_id in {None, publishing_input.report_id}
    ]
    if disputed_memory:
        raise ValueError(
            f"cannot publish report with unresolved memories: {[record.memory_id for record in disputed_memory]}"
        )
    pending_syncs = await memory_service.pending_syncs(memory_namespace)
    if pending_syncs:
        raise ValueError(
            f"cannot publish report with incomplete memory syncs: {[item.operation_id for item in pending_syncs]}"
        )
    active_revision = session.active_material_revision
    if active_revision is not None:
        journal_id = f"memory-sync-{active_revision.revision_id}"
        lifecycle_entry = session.memory_sync_journal.get(journal_id)
        if lifecycle_entry is None or lifecycle_entry.status != "completed":
            raise ValueError(
                f"cannot publish report before lifecycle memory sync completes: {journal_id}"
            )
        if (
            lifecycle_entry.memory_sequence is None
            or lifecycle_entry.indexed_sequence != lifecycle_entry.memory_sequence
        ):
            raise ValueError(f"lifecycle memory sync sequence is inconsistent: {journal_id}")
    await _emit_content("正在发布报告版本...\n", config)
    result = await ReportPublishingService(lifecycle_store=store).publish(session, publishing_input)
    if result.status != "succeeded":
        return await _fail_lifecycle_stage(
            stage_label="报告发布",
            result=result,
            config=config,
        )

    loaded = await store.load_session(session.thread_id, session.owner_user_id)
    artifact = await store.load_artifact_index(
        loaded.thread_id,
        loaded.owner_user_id,
        loaded.active_report_id or "",
        loaded.active_version_id or "",
    )
    if not artifact.final_report_path:
        raise ValueError("published report artifact has no final report file")
    final_download_ref = await _register_download_ref(
        artifact.final_report_path,
        cfg,
        report_id=artifact.report_id,
        version_id=artifact.version_id,
    )
    event_memory_status = "completed"
    event_memory_error: dict[str, str] = {}
    try:
        await memory_service.event_store.append(
            memory_namespace,
            event_type="report_published",
            actor_type="system",
            summary="报告版本已通过门禁并完成发布",
            idempotency_key=f"report-published:{artifact.report_id}:{artifact.version_id}",
            report_id=artifact.report_id,
            version_id=artifact.version_id,
            material_revision_id=(active_revision.revision_id if active_revision is not None else None),
            related_evidence_ids=sorted(loaded.evidence_index),
            payload={
                "artifact_status": artifact.status.value,
                "section_count": len(artifact.section_index),
                "evidence_count": len(loaded.evidence_index),
            },
        )
    except Exception as exc:
        event_memory_status = "pending_repair"
        event_memory_error = {"error_class": type(exc).__name__}
        LOGGER.exception(
            "report published but event memory append failed report_id=%s version_id=%s",
            artifact.report_id,
            artifact.version_id,
        )
    cleanup_output_retention(cfg.get("report_runtime_root") or state.get("report_runtime_root") or DEFAULT_RUNTIME_ROOT)
    final_message = (
        "🎉 **报告生成与审核通过**\n"
        f"📥 **下载链接**: {final_download_ref}"
    )
    await _emit_content(final_message, config)
    return {
        "service_result": result,
        "report_session": loaded,
        "active_report_id": loaded.active_report_id,
        "active_version_id": loaded.active_version_id,
        "artifact_status": artifact.status.value,
        "section_count": len(artifact.section_index),
        "evidence_count": len(loaded.evidence_index),
        "final_report_path": artifact.final_report_path,
        "download_ref": final_download_ref,
        "final_message": final_message,
        "messages": [AIMessage(content=final_message)],
        "lifecycle_status": "passed",
        "process_logs_fold_open": False,
        "report_generated": True,
        "stale_memory_ids": [],
        "event_memory_status": event_memory_status,
        "event_memory_error": event_memory_error,
    }
