from __future__ import annotations

import logging
from typing import Any

from langchain_core.messages import AIMessage
from langchain_core.runnables import RunnableConfig

from ..context import ReportState
from ..lifecycle import IntentKind, ReportSession, UserIntent
from crypto_agent_domain.report.domain.report_memory import MemoryNamespace, ReportMemoryService
from ..runtime_config import _build_lifecycle_store, _configurable, _lifecycle_runtime_config, _require_config_value
from ..routing import _plain_orchestrator_lifecycle_intent
from ..services.memory_sync import MaterialMemorySyncCoordinator
from .base import _emit_content

LOGGER = logging.getLogger("crypto_agent.report.session")

async def load_session_node(state: ReportState, config: RunnableConfig) -> dict[str, Any]:
    runtime_config = _lifecycle_runtime_config(state, config)
    try:
        store = _build_lifecycle_store(runtime_config)
        thread_id = _require_config_value(runtime_config, "thread_id")
        user_id = _require_config_value(runtime_config, "user_id")
        session = await store.load_session(thread_id, user_id)
        session = await MaterialMemorySyncCoordinator(
            store, _configurable(runtime_config)
        ).reconcile(session)
        await _repair_published_event(session, store, runtime_config)
        updates = {
            "thread_id": thread_id,
            "owner_user_id": user_id,
            "report_session": session,
            "active_report_id": session.active_report_id or "",
            "active_version_id": session.active_version_id or "",
            "report_generated": bool(session.active_report_id and session.active_version_id),
            "lifecycle_status": "",
            "lifecycle_error": {},
        }
        revision = session.active_material_revision
        if revision is not None:
            active_journal = session.memory_sync_journal.get(
                f"memory-sync-{revision.revision_id}"
            )
            if active_journal is None:
                LOGGER.warning(
                    "legacy active material revision has no memory sync journal thread_id=%s revision_id=%s",
                    thread_id,
                    revision.revision_id,
                )
            updates.update(
                {
                    "material_revision_id": revision.revision_id,
                    "material_corpus_id": revision.corpus_id,
                    "material_evidence_ids": [
                        evidence_id
                        for evidence_id in revision.evidence_ids
                        if session.evidence_index.get(evidence_id) is not None
                        and session.evidence_index[evidence_id].vector_ref
                    ],
                    "material_text_sources": [
                        source.model_dump(mode="json") for source in revision.sources
                    ],
                    "key_info": dict(revision.key_info),
                    "key_info_chapter": {},
                    "core_info": dict(revision.core_info),
                    "system_key_info_chapter2": dict(revision.system_key_info_chapter2),
                    "assessment_object_registry": dict(revision.assessment_object_registry),
                    "stale_memory_ids": (
                        list(active_journal.stale_memory_ids)
                        if active_journal is not None
                        else []
                    ),
                }
            )
        return updates
    except Exception as exc:
        LOGGER.exception(
            "report session initialization failed thread_id=%s user_id=%s",
            _configurable(runtime_config).get("thread_id"),
            _configurable(runtime_config).get("user_id"),
        )
        raise RuntimeError("report session initialization failed") from exc


async def _repair_published_event(
    session: ReportSession,
    store,
    config: RunnableConfig | dict[str, Any] | None,
) -> None:
    if not session.active_report_id or not session.active_version_id:
        return
    artifact = session.report_index.get(session.active_version_id)
    if artifact is None or artifact.report_id != session.active_report_id:
        raise ValueError("active report session points to a missing artifact")
    cfg = _configurable(config)
    namespace = MemoryNamespace(
        tenant_id=str(cfg.get("tenant_id") or "crypto_agent"),
        owner_user_id=str(cfg.get("user_id") or session.owner_user_id),
        thread_id=str(cfg.get("thread_id") or session.thread_id),
        report_id=artifact.report_id,
        version_id=artifact.version_id,
    )
    await ReportMemoryService(store.session_store).event_store.append(
            namespace,
            event_type="report_published",
            actor_type="system",
            summary="报告版本已通过门禁并完成发布",
            idempotency_key=f"report-published:{artifact.report_id}:{artifact.version_id}",
            report_id=artifact.report_id,
            version_id=artifact.version_id,
            material_revision_id=(
                session.active_material_revision.revision_id
                if session.active_material_revision is not None
                else None
            ),
            related_evidence_ids=sorted(session.evidence_index),
            payload={
                "artifact_status": artifact.status.value,
                "section_count": len(artifact.section_index),
                "evidence_count": len(session.evidence_index),
            },
        )


async def parse_intent_node(state: ReportState, config: RunnableConfig) -> dict[str, Any]:
    runtime_config = _lifecycle_runtime_config(state, config)
    try:
        raw_intent = (
            _configurable(runtime_config).get("intent_kind")
            or state.get("intent_kind")
            or _plain_orchestrator_lifecycle_intent(state)
        )
        if raw_intent is None:
            raise ValueError("intent_kind is required for lifecycle orchestrator.")
        intent = UserIntent(
            intent=IntentKind(str(raw_intent)),
            confidence_score=1.0,
            confidence_reason="explicit lifecycle intent",
            question=state.get("question"),
            target_sections=list(state.get("target_sections") or []),
        )
        return {"user_intent": intent}
    except Exception as exc:
        message = "报告生成未完成：没有获得明确的报告生命周期意图。"
        await _emit_content(message, config)
        return {
            "lifecycle_status": "failed",
            "lifecycle_error": {"error_class": type(exc).__name__, "gate": "intent"},
            "messages": [AIMessage(content=message)],
        }
