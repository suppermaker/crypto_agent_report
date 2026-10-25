from __future__ import annotations

import asyncio
import hashlib
import uuid
import json
import os
from pathlib import Path
from typing import Any

from langchain_core.messages import AIMessage
from langchain_core.runnables import RunnableConfig

from crypto_agent_domain.report.domain.material_extraction import TextSource, content_hash
from crypto_agent_domain.report.domain.report_memory import (
    MemoryNamespace,
    ReportMemoryService,
    ReportMemoryVectorIndex,
)
from crypto_agent_domain.report.domain.report_memory.material_facts import derive_field_provenance, plan_material_records
from crypto_agent_domain.report.integrations import build_default_report_client_provider
from crypto_agent_domain.report.domain.material_source import (
    material_source_ref,
    parse_openwebui_file_manifest,
    strip_openwebui_file_protocol,
)

from ..context import ReportState
from ..lifecycle import ErrorCode, FileReportLifecycleStore, IntentKind, QualityGateResult, ReportSession, ServiceResult
from ..runtime_config import _build_lifecycle_store, _configurable, _lifecycle_runtime_config
from ..services import (
    DataCollectionInput,
    DataCollectionService,
    MaterialIngestionInput,
    MaterialIngestionService,
    UploadedFileResolutionInput,
    UploadedFileResolutionService,
    collect_report_material_sources,
    normalized_file_descriptors_from_sources,
    resolved_files_from_sources,
)
from .base import _emit_content, _fold_process_logs, _intent_from_state, _last_user_text, _session_from_state

def _extract_resolved_file_text(file_info: Any) -> str:
    if not isinstance(file_info, dict):
        return ""
    data = file_info.get("data")
    if isinstance(data, dict) and data.get("content") is not None:
        return str(data.get("content"))
    if file_info.get("content") is not None:
        return str(file_info.get("content"))
    return ""


def _last_message_id(messages: Any) -> str | None:
    if not isinstance(messages, list):
        return None
    for message in reversed(messages):
        message_id = message.get("id") if isinstance(message, dict) else getattr(message, "id", None)
        if message_id is not None and str(message_id).strip():
            return str(message_id)
    return None


def _ordered_material_sources(state: ReportState | dict[str, Any]) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    messages = list(state.get("messages") or [])
    latest = collect_report_material_sources({"messages": messages[-1:]})
    historical_state = dict(state)
    historical_state["messages"] = messages[:-1]
    return latest, [*latest, *collect_report_material_sources(historical_state)]


def _latest_message_declares_file_set(messages: Any) -> bool:
    if not isinstance(messages, list) or not messages:
        return False
    message = messages[-1]
    content = message.get("content") if isinstance(message, dict) else getattr(message, "content", None)
    if parse_openwebui_file_manifest(content) is not None:
        return True
    if isinstance(message, dict):
        if "files" in message or "attachments" in message:
            return True
        metadata = message.get("metadata")
        return isinstance(metadata, dict) and ("files" in metadata or "attachments" in metadata)
    if getattr(message, "files", None) is not None or getattr(message, "attachments", None) is not None:
        return True
    metadata = getattr(message, "metadata", None)
    return isinstance(metadata, dict) and ("files" in metadata or "attachments" in metadata)


def _is_explicit_empty_attachment_revision(
    latest_declares_file_set: bool, active_uploaded_refs: set[str]
) -> bool:
    return latest_declares_file_set and not active_uploaded_refs


def _material_text_sources(
    user_text: str,
    resolved_files: list[dict[str, Any]],
    *,
    user_message_ref: str | None = None,
    supersedes_by_ref: dict[str, str] | None = None,
    previous_sources: list[dict[str, Any]] | None = None,
    active_uploaded_refs: set[str] | None = None,
) -> list[TextSource]:
    previous = [TextSource.model_validate(item) for item in (previous_sources or [])]
    resolved_refs = {
        material_source_ref(file_info)
        for index, file_info in enumerate(resolved_files)
        if _extract_resolved_file_text(file_info).strip()
    }
    active_refs = resolved_refs if active_uploaded_refs is None else {str(item) for item in active_uploaded_refs}
    message_ref = str(user_message_ref or "")
    sources = [
        source
        for source in previous
        if source.source_type == "user_message" and (not message_ref or source.source_ref != message_ref)
    ]
    existing_source_ids = {source.source_id for source in sources}
    for index, file_info in enumerate(resolved_files):
        text = _extract_resolved_file_text(file_info)
        if not text.strip():
            continue
        file_id = material_source_ref(file_info)
        if file_id not in active_refs:
            continue
        name = str(file_info.get("filename") or file_info.get("name") or file_id)
        digest = content_hash(text)
        source = TextSource(
                source_id=f"file:{file_id}:{digest[:16]}",
                source_type="uploaded_file",
                source_ref=file_id,
                source_name=name,
                content_hash=digest,
                content=text,
            )
        if source.source_id not in existing_source_ids:
            sources.append(source)
            existing_source_ids.add(source.source_id)
    current_uploaded_refs = {source.source_ref for source in sources if source.source_type == "uploaded_file"}
    for source in previous:
        if (
            source.source_type == "uploaded_file"
            and source.source_ref in active_refs
            and source.source_ref not in current_uploaded_refs
        ):
            sources.append(source)
            existing_source_ids.add(source.source_id)
            current_uploaded_refs.add(source.source_ref)
    message_text = strip_openwebui_file_protocol(user_text)
    if message_text:
        digest = content_hash(message_text)
        message_ref = str(user_message_ref or f"message:{digest[:20]}")
        source = TextSource(
                source_id=f"message:{message_ref}:{digest[:16]}",
                source_type="user_message",
                source_ref=message_ref,
                source_name="用户补充信息",
                content_hash=digest,
                content=message_text,
            )
        if source.source_id not in existing_source_ids:
            sources.append(source)
    if supersedes_by_ref:
        ids_by_ref = {source.source_ref: source.source_id for source in sources}
        unknown_refs = (set(supersedes_by_ref) | set(supersedes_by_ref.values())) - set(ids_by_ref)
        if unknown_refs:
            raise ValueError("material supersession references unknown sources: " + ", ".join(sorted(unknown_refs)))
        sources = [
            source.model_copy(
                update={
                    "supersedes_source_id": ids_by_ref[supersedes_by_ref[source.source_ref]]
                    if source.source_ref in supersedes_by_ref
                    else source.supersedes_source_id
                }
            )
            for source in sources
        ]
    return sources


def _data_collection_input(state: ReportState | dict[str, Any], cfg: dict[str, Any]) -> DataCollectionInput:
    online_edit_base_api = (
        cfg["online_edit_base_api"] if "online_edit_base_api" in cfg else os.environ.get("ONLINE_EDIT_BASE_API")
    )
    user_jump_url = cfg["user_jump_url"] if "user_jump_url" in cfg else os.environ.get("USER_JUMP_URL")
    return DataCollectionInput(
        key_info=dict(state.get("key_info") or cfg.get("key_info") or {}),
        core_info=dict(state.get("core_info") or cfg.get("core_info") or {}),
        system_key_info_chapter2=dict(
            state.get("system_key_info_chapter2") or cfg.get("system_key_info_chapter2") or {}
        ),
        assessment_object_registry=dict(
            state.get("assessment_object_registry") or cfg.get("assessment_object_registry") or {}
        ),
        key_info_chapter=dict(state.get("key_info_chapter") or cfg.get("key_info_chapter") or {}),
        material_corpus_id=(
            state.get("material_corpus_id")
            if "material_corpus_id" in state
            else cfg.get("material_corpus_id")
        ),
        material_evidence_ids=list(
            state.get("material_evidence_ids")
            if "material_evidence_ids" in state
            else cfg.get("material_evidence_ids") or []
        ),
        material_revision_id=(
            state.get("material_revision_id")
            if "material_revision_id" in state
            else cfg.get("material_revision_id")
        ),
        online_edit_base_api=online_edit_base_api,
        atomic_save_path=str(cfg.get("data_collection_atomic_save_path") or "/collection/saveAtomic"),
        user_jump_url=user_jump_url,
        project_id=str(cfg.get("project_id") or "3"),
        file_id=str(cfg.get("file_id") or "1"),
        version_id=str(cfg.get("version_id") or "1"),
    )


def _collection_snapshot_from_data(data: dict[str, Any], revision_id: str | None) -> dict[str, Any]:
    return {
        "collection_source": data.get("collection_source") or "session_snapshot",
        "key_info_chapter": dict(data.get("key_info_chapter") or {}),
        "key_info": dict(data.get("key_info") or {}),
        "core_info": dict(data.get("core_info") or {}),
        "system_key_info_chapter2": dict(data.get("system_key_info_chapter2") or {}),
        "assessment_object_registry": dict(data.get("assessment_object_registry") or {}),
        "material_corpus_id": data.get("material_corpus_id"),
        "material_evidence_ids": list(data.get("material_evidence_ids") or []),
        "collection_url": data.get("collection_url"),
        "material_revision_id": revision_id,
    }


async def _persist_collection_snapshot(
    store: FileReportLifecycleStore,
    session: ReportSession,
    data: dict[str, Any],
) -> ReportSession:
    current_session = await store.load_session(session.thread_id, session.owner_user_id)
    revision = current_session.active_material_revision
    current_session.collection_snapshot = _collection_snapshot_from_data(
        data, revision.revision_id if revision is not None else None
    )
    await store.save_session(current_session, expected_sequence=current_session.sequence_number)
    return current_session


async def _persist_material_memories(
    state: ReportState | dict[str, Any],
    cfg: dict[str, Any],
    data: dict[str, Any],
    text_sources: list[TextSource],
    lifecycle_store: FileReportLifecycleStore,
    lifecycle_session: ReportSession,
) -> tuple[list[str], list[str]]:
    namespace = MemoryNamespace(
        tenant_id=str(state.get("tenant_id") or cfg.get("tenant_id") or "crypto_agent"),
        owner_user_id=str(state.get("owner_user_id") or cfg.get("user_id") or ""),
        thread_id=str(state.get("thread_id") or cfg.get("thread_id") or ""),
        report_id=state.get("active_report_id"),
        version_id=state.get("active_version_id"),
    )
    # Reuse the physically scoped lifecycle store; rebuilding from the config
    # root would bypass tenant/user isolation in production.
    service = ReportMemoryService(lifecycle_store.session_store)
    previous_sources = {
        str(item.get("source_ref")): str(item.get("content_hash"))
        for item in state.get("material_text_sources") or []
        if isinstance(item, dict) and item.get("source_ref")
    }
    current_sources = {source.source_ref: source.content_hash for source in text_sources}
    changed_refs = {
        source_ref
        for source_ref, old_hash in previous_sources.items()
        if source_ref not in current_sources or current_sources[source_ref] != old_hash
    }
    stale_memory_ids: list[str] = []
    material_revision_id = str(data.get("material_revision_id") or "material-ingestion")
    lifecycle_journal_id = f"memory-sync-{material_revision_id}"
    pre_sync_session = await lifecycle_store.load_session(
        lifecycle_session.thread_id, lifecycle_session.owner_user_id
    )
    pre_sync_entry = pre_sync_session.memory_sync_journal.get(lifecycle_journal_id)
    if pre_sync_entry is not None and pre_sync_entry.stale_memory_ids:
        stale_memory_ids = list(pre_sync_entry.stale_memory_ids)
    if changed_refs:
        current_memory_state = await service.load_state(namespace)
        has_matching_memory = any(
            changed_refs.intersection(record.source_refs)
            for record in current_memory_state.records.values()
        )
        if has_matching_memory and not stale_memory_ids:
            stale_memory_ids = await service.mark_stale_by_source(
                namespace,
                changed_refs,
                source_event_ids=[str(data.get("material_revision_id") or "material-change")],
            )
    persisted_bundle = await lifecycle_store.load_material_revision_bundle(
        lifecycle_session.thread_id,
        lifecycle_session.owner_user_id,
        material_revision_id,
    )
    persisted_revision = persisted_bundle["revision"]
    source_refs = sorted(
        str(item.get("source_ref"))
        for item in persisted_revision.get("sources") or []
        if isinstance(item, dict) and item.get("source_ref")
    )
    evidence_ids = [str(item) for item in persisted_revision.get("evidence_ids") or []]
    if not source_refs and not evidence_ids:
        raise ValueError("material facts require source or evidence references")
    roots = {
        "key_info": data.get("key_info") or {},
        "core_info": data.get("core_info") or {},
        "system_key_info_chapter2": data.get("system_key_info_chapter2") or {},
        "assessment_object_registry": data.get("assessment_object_registry") or {},
    }
    records = plan_material_records(
        service,
        namespace,
        roots,
        source_refs=source_refs,
        evidence_ids=evidence_ids,
        field_provenance=derive_field_provenance(
            roots,
            persisted_bundle.get("structured_snapshot"),
            persisted_revision.get("sources") or [],
            persisted_bundle.get("evidence") or [],
        ),
    )
    operation_id = "memory-sync-" + hashlib.sha256(
        f"{namespace.namespace_id}:{material_revision_id}".encode("utf-8")
    ).hexdigest()[:24]
    expected_ids = [record.memory_id for record in records]
    await service.begin_sync(
        namespace,
        operation_id=operation_id,
        material_revision_id=material_revision_id,
        expected_memory_ids=expected_ids,
    )
    loaded_session = await lifecycle_store.load_session(
        lifecycle_session.thread_id, lifecycle_session.owner_user_id
    )
    if lifecycle_journal_id not in loaded_session.memory_sync_journal:
        raise ValueError(f"lifecycle memory sync journal is missing: {lifecycle_journal_id}")
    lifecycle_entry = loaded_session.memory_sync_journal[lifecycle_journal_id]
    if lifecycle_entry.status == "completed":
        if lifecycle_entry.expected_memory_ids != expected_ids:
            raise ValueError("completed lifecycle journal has different expected memory IDs")
        await service.event_store.append(
            namespace,
            event_type="material_revision_activated",
            actor_type="system",
            summary="材料版本及其事实记忆已完成激活",
            idempotency_key=f"material-revision-activated:{material_revision_id}",
            operation_id=operation_id,
            material_revision_id=material_revision_id,
            related_fact_ids=expected_ids,
            related_evidence_ids=evidence_ids,
            source_event_ids=[material_revision_id],
            payload={
                "memory_count": len(expected_ids),
                "stale_memory_ids": sorted(lifecycle_entry.stale_memory_ids),
            },
        )
        return expected_ids, list(lifecycle_entry.stale_memory_ids)
    lease_id = f"ingest-{uuid.uuid4().hex}"
    claimed_entry = await lifecycle_store.claim_memory_sync_journal(
        lifecycle_session.thread_id,
        lifecycle_session.owner_user_id,
        lifecycle_journal_id,
        lease_id=lease_id,
    )
    if claimed_entry is None:
        raise RuntimeError(f"memory sync journal is already being reconciled: {lifecycle_journal_id}")
    await lifecycle_store.update_memory_sync_journal(
        lifecycle_session.thread_id,
        lifecycle_session.owner_user_id,
        lifecycle_journal_id,
        status="pending",
        expected_memory_ids=expected_ids,
        stale_memory_ids=stale_memory_ids,
        lease_id=lease_id,
    )
    try:
        written = await service.write_batch(
            namespace,
            records,
            source_event_ids=[material_revision_id],
        )
        memory_state = await service.load_state(namespace)
        await service.advance_sync(
            namespace,
            operation_id,
            "memory_committed",
            memory_sequence=memory_state.sequence_number,
        )
        await lifecycle_store.update_memory_sync_journal(
            lifecycle_session.thread_id,
            lifecycle_session.owner_user_id,
            lifecycle_journal_id,
            status="memory_committed",
            expected_memory_ids=expected_ids,
            stale_memory_ids=stale_memory_ids,
            memory_sequence=memory_state.sequence_number,
            lease_id=lease_id,
        )
        vector_runtime = cfg.get("memory_vector_runtime")
        provider = cfg.get("report_client_provider") or build_default_report_client_provider()
        if vector_runtime is None and provider is not None:
            vector_runtime = provider.build_memory_vector_store_runtime()
        if vector_runtime is None:
            vector_runtime = provider.build_memory_vector_store_runtime()
        vector_index = ReportMemoryVectorIndex(
            vector_runtime,
            Path(lifecycle_store.session_store.root_dir) / "vectors" / "memory",
        )
        revision_id = f"memory-seq-{memory_state.sequence_number}-{lease_id}"
        vector_uri = await asyncio.to_thread(
            vector_index.rebuild,
            namespace,
            list(memory_state.records.values()),
            revision_id,
        )
        state_after_index = await service.load_state(namespace)
        if state_after_index.sequence_number != memory_state.sequence_number:
            raise RuntimeError("memory state changed while rebuilding vector index")
        renewed = await lifecycle_store.claim_memory_sync_journal(
            lifecycle_session.thread_id,
            lifecycle_session.owner_user_id,
            lifecycle_journal_id,
            lease_id=lease_id,
        )
        if renewed is None:
            raise RuntimeError(f"memory sync lease was lost: {lifecycle_journal_id}")
        await service.advance_sync(
            namespace,
            operation_id,
            "indexed",
            memory_sequence=memory_state.sequence_number,
            indexed_sequence=memory_state.sequence_number,
            vector_uri=vector_uri,
        )
        await lifecycle_store.update_memory_sync_journal(
            lifecycle_session.thread_id,
            lifecycle_session.owner_user_id,
            lifecycle_journal_id,
            status="indexed",
            expected_memory_ids=expected_ids,
            stale_memory_ids=stale_memory_ids,
            memory_sequence=memory_state.sequence_number,
            indexed_sequence=memory_state.sequence_number,
            vector_uri=vector_uri,
            lease_id=lease_id,
        )
        await service.advance_sync(
            namespace,
            operation_id,
            "completed",
            memory_sequence=memory_state.sequence_number,
            indexed_sequence=memory_state.sequence_number,
            vector_uri=vector_uri,
        )
        await service.event_store.append(
            namespace,
            event_type="material_revision_activated",
            actor_type="system",
            summary="材料版本及其事实记忆已完成激活",
            idempotency_key=f"material-revision-activated:{material_revision_id}",
            operation_id=operation_id,
            material_revision_id=material_revision_id,
            related_fact_ids=[record.memory_id for record in written],
            related_evidence_ids=evidence_ids,
            source_event_ids=[material_revision_id],
            payload={
                "memory_count": len(written),
                "stale_memory_ids": sorted(stale_memory_ids),
            },
        )
        await lifecycle_store.update_memory_sync_journal(
            lifecycle_session.thread_id,
            lifecycle_session.owner_user_id,
            lifecycle_journal_id,
            status="completed",
            expected_memory_ids=expected_ids,
            stale_memory_ids=stale_memory_ids,
            memory_sequence=memory_state.sequence_number,
            indexed_sequence=memory_state.sequence_number,
            vector_uri=vector_uri,
            lease_id=lease_id,
        )
    except Exception as exc:
        memory_state = await service.load_state(namespace)
        operation = memory_state.sync_operations[operation_id]
        retained = await lifecycle_store.claim_memory_sync_journal(
            lifecycle_session.thread_id,
            lifecycle_session.owner_user_id,
            lifecycle_journal_id,
            lease_id=lease_id,
        )
        if retained is None:
            raise RuntimeError(
                f"memory sync failed after lease ownership was lost: {lifecycle_journal_id}"
            ) from exc
        if operation.status != "completed":
            await service.fail_sync(namespace, operation_id, str(exc))
        latest_session = await lifecycle_store.load_session(
            lifecycle_session.thread_id, lifecycle_session.owner_user_id
        )
        latest_entry = latest_session.memory_sync_journal[lifecycle_journal_id]
        await lifecycle_store.update_memory_sync_journal(
            lifecycle_session.thread_id,
            lifecycle_session.owner_user_id,
            lifecycle_journal_id,
            status="failed",
            expected_memory_ids=expected_ids,
            stale_memory_ids=stale_memory_ids,
            memory_sequence=latest_entry.memory_sequence,
            indexed_sequence=latest_entry.indexed_sequence,
            vector_uri=latest_entry.vector_uri,
            last_error=str(exc),
            lease_id=lease_id,
        )
        raise
    return [record.memory_id for record in written], stale_memory_ids


async def ingest_materials_node(state: ReportState, config: RunnableConfig) -> dict[str, Any]:
    runtime_config = _lifecycle_runtime_config(state, config)
    session = _session_from_state(state)
    store = _build_lifecycle_store(runtime_config)
    cfg = _configurable(runtime_config)
    user_text = str(state.get("user_text") or cfg.get("user_text") or _last_user_text(state.get("messages")) or "")
    latest_message_sources, material_sources = _ordered_material_sources(state)
    source_file_descriptors = normalized_file_descriptors_from_sources(material_sources)
    source_resolved_files = resolved_files_from_sources(material_sources)
    explicit_file_list = source_file_descriptors or list(state.get("file_list") or cfg.get("file_list") or [])
    explicit_current_files = source_file_descriptors or list(state.get("current_files") or cfg.get("current_files") or [])
    explicit_resolved_files = source_resolved_files or list(state.get("resolved_files") or cfg.get("resolved_files") or [])
    file_resolution = await UploadedFileResolutionService().resolve(
        UploadedFileResolutionInput(
            messages=list(state.get("messages") or []),
            file_list=explicit_file_list,
            current_files=explicit_current_files,
            existing_files=explicit_file_list or list(state.get("file_list") or cfg.get("existing_files") or cfg.get("file_list") or []),
            existing_resolved_files=explicit_resolved_files,
            openwebui_base_api=cfg.get("openwebui_base_api") or os.environ.get("OPENWEBUI_BASE_API"),
            agent_secret=cfg.get("crypto_agent_secret") or os.environ.get("CRYPTO_AGENT_SECRET"),
            http_client=cfg.get("report_http_client"),
        )
    )
    runtime_state = {
        **state,
        "file_list": file_resolution.file_list,
        "current_files": file_resolution.current_files,
        "resolved_files": file_resolution.resolved_files,
    }
    try:
        latest_declares_file_set = _latest_message_declares_file_set(state.get("messages"))
    except ValueError as exc:
        message = f"附件清单格式无效，材料版本未更新：{exc}"
        await _emit_content(message, config)
        return {
            "service_result": ServiceResult(
                status="failed",
                error_code=ErrorCode.TOOL_EXECUTION_FAILED,
                message=str(exc),
                error_details={"stage": "attachment_manifest"},
            ),
            "lifecycle_status": "failed",
            "messages": [AIMessage(content=message)],
        }
    if "active_material_file_ids" in cfg:
        active_uploaded_refs = {str(item) for item in cfg.get("active_material_file_ids") or []}
    elif latest_message_sources or latest_declares_file_set:
        active_uploaded_refs = {material_source_ref(source) for source in latest_message_sources}
    elif session.active_material_revision is not None:
        active_uploaded_refs = set(session.active_material_revision.active_uploaded_refs)
    else:
        active_uploaded_refs = {
            source.source_ref
            for source in (TextSource.model_validate(item) for item in state.get("material_text_sources") or [])
            if source.source_type == "uploaded_file"
        } | {
            material_source_ref(file_info)
            for file_info in file_resolution.current_files
            if isinstance(file_info, dict)
        }
    text_sources = _material_text_sources(
        user_text,
        file_resolution.resolved_files,
        user_message_ref=cfg.get("user_message_id") or _last_message_id(state.get("messages")),
        supersedes_by_ref=dict(cfg.get("material_source_supersedes") or {}),
        previous_sources=list(state.get("material_text_sources") or []),
        active_uploaded_refs=active_uploaded_refs,
    )
    active_current_files = [
        item for item in file_resolution.current_files if material_source_ref(item) in active_uploaded_refs
    ]
    active_file_list = [item for item in file_resolution.file_list if material_source_ref(item) in active_uploaded_refs]
    extraction_enabled = cfg.get("structured_extract_enabled") is not False
    require_structured_extraction = _intent_from_state(state).intent == IntentKind.MANAGE_MATERIALS
    explicit_empty_revision = _is_explicit_empty_attachment_revision(
        latest_declares_file_set, active_uploaded_refs
    )
    if require_structured_extraction and not explicit_empty_revision and file_resolution.current_files and not any(
        _extract_resolved_file_text(file_info).strip() for file_info in file_resolution.resolved_files
    ):
        message = "附件正文读取失败，无法进行结构化信息提取。请确认上传文件已完成文本解析，且文件接口返回 data.content。"
        await _emit_content(message, config)
        return {
            "service_result": ServiceResult(
                status="failed",
                gate_results=[
                    QualityGateResult(
                        gate="evidence",
                        passed=False,
                        message="uploaded file content is empty",
                        error_code=ErrorCode.TOOL_EXECUTION_FAILED,
                        error_details={"stage": "file_resolution"},
                    )
                ],
                error_code=ErrorCode.TOOL_EXECUTION_FAILED,
                message="uploaded file content is empty",
                data={"tool_issues": file_resolution.issues},
            ),
            "lifecycle_status": "failed",
            "messages": [AIMessage(content=message)],
        }
    if require_structured_extraction and not text_sources and not explicit_empty_revision:
        message = "结构化信息提取未启动，未进入数据收集系统：没有收到可用于提取的材料正文。"
        await _emit_content(message, config)
        return {
            "service_result": ServiceResult(
                status="failed",
                gate_results=[
                    QualityGateResult(
                        gate="evidence",
                        passed=False,
                        message="structured extraction input is empty",
                        error_code=ErrorCode.TOOL_EXECUTION_FAILED,
                        error_details={"stage": "structured_extract"},
                    )
                ],
                error_code=ErrorCode.TOOL_EXECUTION_FAILED,
                message="structured extraction input is empty",
            ),
            "lifecycle_status": "failed",
            "messages": [AIMessage(content=message)],
        }
    if require_structured_extraction and not extraction_enabled and not explicit_empty_revision:
        message = "结构化信息提取未启动，未进入数据收集系统：结构化抽取提示未启用。"
        await _emit_content(message, config)
        return {
            "service_result": ServiceResult(
                status="failed",
                gate_results=[
                    QualityGateResult(
                        gate="evidence",
                        passed=False,
                        message="structured extraction is disabled",
                        error_code=ErrorCode.TOOL_EXECUTION_FAILED,
                        error_details={"stage": "structured_extract"},
                    )
                ],
                error_code=ErrorCode.TOOL_EXECUTION_FAILED,
                message="structured extraction is disabled",
            ),
            "lifecycle_status": "failed",
            "messages": [AIMessage(content=message)],
        }
    async def progress(message: str) -> None:
        await _emit_content(f"{message}\n", config)

    payload = MaterialIngestionInput(
        messages=list(state.get("messages") or []),
        existing_files=active_file_list,
        current_files=active_current_files,
        attachment_parse_errors=[str(issue.get("message") or issue) for issue in file_resolution.issues],
        resolved_files=file_resolution.resolved_files,
        existing_vector_uris=list(state.get("file_vector_uri") or cfg.get("existing_vector_uris") or []),
        data_dir=cfg.get("data_dir") or state.get("data_dir"),
        user_text=user_text,
        text_sources=text_sources,
        structured_extraction_enabled=extraction_enabled,
        extraction_config=dict(cfg.get("material_extraction_config") or {}),
        require_structured_extraction=require_structured_extraction,
        allow_empty_revision=explicit_empty_revision,
        active_uploaded_refs=sorted(active_uploaded_refs),
        context_state=dict(runtime_state),
        progress_callback=progress,
    )
    async with _fold_process_logs(config):
        if text_sources:
            await _emit_content("正在检索证据并提取结构化信息...\n", config)
        result = await MaterialIngestionService(lifecycle_store=store).ingest(session, payload)
    if result.status != "succeeded":
        reason = str(result.message or "").strip()
        if result.error_code == ErrorCode.EXTERNAL_SERVICE_FAILED:
            message = "报告材料向量索引失败，未进入数据收集系统。请检查向量模型和存储服务。"
        elif reason:
            if "结构化信息提取失败" in reason:
                message = reason
            else:
                message = f"结构化信息提取失败，未进入数据收集系统：{reason}"
        else:
            message = "结构化信息提取失败，未进入数据收集系统。请检查输入材料或抽取模型输出。"
        await _emit_content(message, config)
        return {
            "service_result": result,
            "lifecycle_status": "failed",
            "messages": [AIMessage(content=message)],
        }
    data = dict(result.data)
    memory_ids, stale_memory_ids = await _persist_material_memories(state, cfg, data, text_sources, store, session)
    session = await store.load_session(session.thread_id, session.owner_user_id)
    data["memory_ids"] = memory_ids
    updates = {
        "service_result": result,
        "material_ingestion_result": data,
        "report_session": session,
        "material_text_sources": [source.model_dump(mode="json") for source in text_sources],
        "file_list": data.get("file_list", []),
        "current_files": data.get("current_files", []),
        "resolved_files": [
            item for item in file_resolution.resolved_files if material_source_ref(item) in active_uploaded_refs
        ],
        "file_vector_uri": data.get("file_vector_uri", []),
        "material_corpus_id": data.get("material_corpus_id"),
        "material_extraction_corpus_id": data.get("material_extraction_corpus_id"),
        "material_revision_id": data.get("material_revision_id"),
        "material_evidence_ids": data.get("material_evidence_ids", []),
        "stale_memory_ids": stale_memory_ids,
        "key_info": data.get("key_info", {}),
        "core_info": data.get("core_info", {}),
        "system_key_info_chapter2": data.get("system_key_info_chapter2", {}),
        "assessment_object_registry": data.get("assessment_object_registry", {}),
        "extraction_quality_report": data.get("quality_report") or {},
    }
    return updates


async def sync_collected_info_node(state: ReportState, config: RunnableConfig) -> dict[str, Any]:
    session = _session_from_state(state)
    runtime_config = _lifecycle_runtime_config(state, config)
    cfg = _configurable(runtime_config)
    store = _build_lifecycle_store(runtime_config)
    collection_input = _data_collection_input(state, cfg)
    result = await DataCollectionService().save_extracted(session, collection_input)
    if result.status != "succeeded":
        local_input = collection_input.model_copy(update={"online_edit_base_api": None, "user_jump_url": None})
        local_result = await DataCollectionService().save_extracted(session, local_input)
        if local_result.status != "succeeded":
            message = "报告材料已提取，但同步数据收集系统失败，请检查在线数据收集系统配置。"
            await _emit_content(message, config)
            return {"service_result": result, "lifecycle_status": "failed", "messages": [AIMessage(content=message)]}
        data = dict(local_result.data)
        persisted_session = await _persist_collection_snapshot(store, session, data)
        extraction_count = int((state.get("material_ingestion_result") or {}).get("extracted_field_count") or 0)
        message = (
            f"已完成结构化信息提取，共提取 {extraction_count} 个字段。"
            "在线数据收集系统同步失败，已保留本次提取结果，可直接回复“确认生成密测报告正文”继续生成。"
        )
        await _emit_content(message, config)
        service_result = local_result.model_copy(
            update={
                "message": "data collection kept in session after online sync failed",
                "data": {
                    **data,
                    "online_sync_status": "failed",
                    "online_sync_error_code": str(result.error_code or ""),
                },
            }
        )
        return {
            "service_result": service_result,
            "report_session": persisted_session,
            "key_info_chapter": data.get("key_info_chapter", {}),
            "key_info": data.get("key_info", {}),
            "core_info": data.get("core_info", {}),
            "system_key_info_chapter2": data.get("system_key_info_chapter2", {}),
            "assessment_object_registry": data.get("assessment_object_registry", {}),
            "collection_url": None,
            "final_message": message,
            "messages": [AIMessage(content=message)],
            "lifecycle_status": "passed",
            "report_generated": False,
        }
    data = dict(result.data)
    persisted_session = await _persist_collection_snapshot(store, session, data)
    collection_url = data.get("collection_url")
    if collection_url:
        extraction_count = int((state.get("material_ingestion_result") or {}).get("extracted_field_count") or 0)
        message = (
            f"已完成结构化信息提取，共提取 {extraction_count} 个字段，并已写入数据收集系统。\n"
            f"🔗 请[点击此处]({collection_url})查看和补充系统信息。\n"
            "✅ 信息确认无误后，回复“确认生成密测报告正文”。"
        )
    else:
        extraction_count = int((state.get("material_ingestion_result") or {}).get("extracted_field_count") or 0)
        message = (
            f"已完成结构化信息提取，共提取 {extraction_count} 个字段。"
            "被测系统信息已经准备好为您生成报告。信息确认无误后，回复“确认生成密测报告正文”。"
        )
    await _emit_content(message, config)
    return {
        "service_result": result,
        "report_session": persisted_session,
        "key_info_chapter": data.get("key_info_chapter", {}),
        "key_info": data.get("key_info", {}),
        "core_info": data.get("core_info", {}),
        "system_key_info_chapter2": data.get("system_key_info_chapter2", {}),
        "assessment_object_registry": data.get("assessment_object_registry", {}),
        "collection_url": collection_url,
        "final_message": message,
        "messages": [AIMessage(content=message)],
        "lifecycle_status": "passed",
        "report_generated": False,
    }
