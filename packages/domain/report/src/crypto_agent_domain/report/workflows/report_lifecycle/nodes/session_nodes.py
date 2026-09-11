from __future__ import annotations

from typing import Any

from langchain_core.messages import AIMessage
from langchain_core.runnables import RunnableConfig

from ..context import ReportState
from ..lifecycle import IntentKind, UserIntent
from ..runtime_config import _build_lifecycle_store, _configurable, _lifecycle_runtime_config, _require_config_value
from ..routing import _plain_orchestrator_lifecycle_intent
from .base import _emit_content

async def load_session_node(state: ReportState, config: RunnableConfig) -> dict[str, Any]:
    runtime_config = _lifecycle_runtime_config(state, config)
    try:
        store = _build_lifecycle_store(runtime_config)
        thread_id = _require_config_value(runtime_config, "thread_id")
        user_id = _require_config_value(runtime_config, "user_id")
        session = await store.load_session(thread_id, user_id)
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
                }
            )
        return updates
    except Exception as exc:
        message = "报告生成未完成：会话初始化失败，请确认请求 metadata 中包含有效的 chat_id 和 user_id。"
        await _emit_content(message, config)
        return {
            "lifecycle_status": "failed",
            "lifecycle_error": {"error_class": type(exc).__name__, "gate": "load_session"},
            "messages": [AIMessage(content=message)],
        }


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
