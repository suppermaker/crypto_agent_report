from __future__ import annotations

from typing import Any

from langchain_core.messages import AIMessage
from langchain_core.runnables import RunnableConfig

from ..context import ReportState
from ..runtime_config import (
    DEFAULT_RUNTIME_ROOT,
    _build_download_ref,
    _build_lifecycle_store,
    _configurable,
    _lifecycle_runtime_config,
)
from ..services import ReportPublishingInput, ReportPublishingService
from ..services.output_retention import cleanup_output_retention
from .base import (
    _emit_content,
    _fail_lifecycle_stage,
    _intent_from_state,
    _session_from_state,
)

async def publish_report_node(state: ReportState, config: RunnableConfig) -> dict[str, Any]:
    session = _session_from_state(state)
    runtime_config = _lifecycle_runtime_config(state, config)
    store = _build_lifecycle_store(runtime_config)
    cfg = _configurable(runtime_config)
    final_report_path = str(state.get("final_report_path") or state.get("report_draft_path"))
    download_ref = str(cfg.get("download_ref") or state.get("download_ref") or _build_download_ref(final_report_path, cfg))
    publishing_input = ReportPublishingInput(
        report_id=cfg.get("report_id") or state.get("report_id"),
        parent_version_id=cfg.get("parent_version_id") or state.get("parent_version_id"),
        writer_artifact_ref=state.get("generated_data_path"),
        generated_data_path=state.get("generated_data_path"),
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
        section_evidence_map=dict(state.get("section_evidence_map") or {}),
        retrieval_manifest_path=state.get("retrieval_manifest_path"),
    )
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
    final_download_ref = (
        _build_download_ref(artifact.final_report_path, cfg)
        if artifact.final_report_path
        else artifact.download_ref or download_ref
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
    }
