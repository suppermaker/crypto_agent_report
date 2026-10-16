from __future__ import annotations

import inspect
import logging
from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from crypto_agent_domain.report.tools import (
    AttachmentInfoTool,
    StructuredInfoExtractTool,
    ToolExecutionContext,
    ToolExecutor,
    build_default_tool_registry,
)
from crypto_agent_domain.report.domain.material_extraction import FieldGroup, TextSource
from crypto_agent_domain.report.domain.pipeline_snapshot import build_pipeline_snapshot
from crypto_agent_domain.report.domain.material_extraction.quality import ExtractionQualityReport
from crypto_agent_domain.report.domain.report_preprocessor import info_json
from crypto_agent_domain.report.domain.report_memory import MemoryNamespace, ReportMemoryService
from crypto_agent_domain.report.domain.report_memory.material_facts import derive_field_provenance, plan_material_records
from crypto_agent_domain.report.domain.assessment_objects import build_assessment_objects

from ..lifecycle import (
    ErrorCode,
    EvidenceItem,
    EvidenceSourceType,
    FileReportLifecycleStore,
    MaterialRevision,
    QualityGateResult,
    ReportSession,
    ServiceResult,
    StructuredInfoSnapshot,
    compute_content_hash,
)
from ..lifecycle.types import utc_now_iso


LOGGER = logging.getLogger("crypto_agent.report.ingestion")
LOGGER.setLevel(logging.INFO)


class MaterialIngestionInput(BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True)

    messages: list[Any] = Field(default_factory=list, exclude=True)
    existing_files: list[dict[str, Any]] = Field(default_factory=list)
    current_files: list[dict[str, Any]] = Field(default_factory=list)
    attachment_parse_errors: list[str] = Field(default_factory=list)
    resolved_files: list[dict[str, Any]] = Field(default_factory=list)
    existing_vector_uris: list[str] = Field(default_factory=list)
    data_dir: str | None = None
    user_text: str = ""
    text_sources: list[TextSource] = Field(default_factory=list)
    extraction_groups: list[FieldGroup] | None = None
    extraction_config: dict[str, Any] = Field(default_factory=dict)
    structured_extraction_enabled: bool = True
    require_structured_extraction: bool = False
    allow_empty_revision: bool = False
    active_uploaded_refs: list[str] = Field(default_factory=list)
    context_state: dict[str, Any] = Field(default_factory=dict)
    runtime: Any = Field(default=None, exclude=True)
    progress_callback: Any = Field(default=None, exclude=True)


class MaterialIngestionResult(BaseModel):
    file_list: list[dict[str, Any]] = Field(default_factory=list)
    current_files: list[dict[str, Any]] = Field(default_factory=list)
    file_vector_uri: list[str] = Field(default_factory=list)
    material_corpus_id: str | None = None
    material_extraction_corpus_id: str | None = None
    material_revision_id: str | None = None
    material_evidence_ids: list[str] = Field(default_factory=list)
    evidence_ids: list[str] = Field(default_factory=list)
    duplicate_evidence_ids: list[str] = Field(default_factory=list)
    structured_snapshot: StructuredInfoSnapshot | None = None
    core_info: dict[str, Any] = Field(default_factory=dict)
    key_info: dict[str, Any] = Field(default_factory=dict)
    system_key_info_chapter2: dict[str, Any] = Field(default_factory=dict)
    assessment_object_registry: dict[str, Any] = Field(default_factory=dict)
    extracted_field_count: int = 0
    mapped_field_count: int = 0
    extraction_stats: dict[str, int] = Field(default_factory=dict)
    tool_issues: list[dict[str, Any]] = Field(default_factory=list)
    quality_report: ExtractionQualityReport | None = None


class MaterialIngestionService:
    def __init__(
        self,
        *,
        tool_executor: ToolExecutor | None = None,
        lifecycle_store: FileReportLifecycleStore,
    ) -> None:
        self.tool_executor = tool_executor or ToolExecutor(build_default_tool_registry())
        self.lifecycle_store = lifecycle_store

    async def ingest(
        self,
        session: ReportSession,
        payload: MaterialIngestionInput,
    ) -> ServiceResult:
        payload.text_sources = sorted(
            payload.text_sources, key=lambda item: (item.source_id, item.content_hash)
        )
        context = ToolExecutionContext(
            thread_id=session.thread_id,
            user_id=session.owner_user_id,
            state=payload.context_state,
            runtime=payload.runtime,
        )
        material_corpus_id: str | None = None
        await _notify(payload.progress_callback, "正在解析报告材料...", frontend=True)
        if payload.current_files or payload.existing_files:
            file_list = list(payload.existing_files)
            current_files = list(payload.current_files)
            attachment_parse_errors = list(payload.attachment_parse_errors)
        else:
            attachment_result = await self.tool_executor.execute(
                AttachmentInfoTool.name,
                {"messages": payload.messages, "existing_files": payload.existing_files},
                context,
            )
            attachment_payload = attachment_result.result.data
            file_list = list(attachment_payload.file_list)
            current_files = list(attachment_payload.current_files)
            attachment_parse_errors = list(attachment_payload.parse_errors)
        await _notify(payload.progress_callback, f"已解析附件信息，当前消息文件 {len(current_files)} 个。")

        vector_uris: list[str] = []
        vector_ref: str | None = None
        structured_snapshot = None
        extract_payload = None
        core_info: dict[str, Any] = {}
        key_info = _initialized_key_info(None)
        system_key_info_chapter2: dict[str, Any] = {}
        extracted_field_count = 0
        mapped_field_count = 0
        extraction_issues: list[dict[str, Any]] = []
        extraction_stats: dict[str, int] = {}
        extraction_corpus_id: str | None = None
        pipeline_snapshot = None
        if payload.text_sources and payload.structured_extraction_enabled:
            await _notify(
                payload.progress_callback,
                "正在执行结构化字段抽取...",
                frontend=True,
            )
            await _notify(
                payload.progress_callback,
                f"结构化字段抽取输入：来源 {len(payload.text_sources)} 个，按业务字段组召回。",
            )
            try:
                extract_result = await self.tool_executor.execute(
                    StructuredInfoExtractTool.name,
                    {
                        "sources": [source.model_dump(mode="json") for source in payload.text_sources],
                        "data_dir": payload.data_dir or "./material-extraction",
                        **(
                            {"groups": [group.model_dump(mode="json") for group in payload.extraction_groups]}
                            if payload.extraction_groups is not None
                            else {}
                        ),
                        **({"config": payload.extraction_config} if payload.extraction_config else {}),
                    },
                    context,
                )
            except Exception as exc:
                LOGGER.exception("[report_ingestion] structured extraction tool failed")
                extraction_issues = [
                    _tool_issue(
                        "structured_extract",
                        f"tool_execution_failed:{exc.__class__.__name__}",
                        {"error_class": exc.__class__.__name__, "message": str(exc)[:300]},
                    )
                ]
                projection = None
            else:
                extract_payload = extract_result.result.data
                extraction_issues = [
                    _tool_issue("structured_extract", issue.message, issue.model_dump(mode="json"))
                    for issue in extract_payload.issues
                ]
                projection = extract_payload.projection
                extraction_corpus_id = extract_payload.extraction_corpus_id
                material_corpus_id = extraction_corpus_id
                vector_ref = extract_payload.vector_ref
                vector_uris = [vector_ref]
                extraction_stats = {
                    "candidate_claim_count": extract_payload.candidate_claim_count,
                    "validated_claim_count": extract_payload.validated_claim_count,
                    "accepted_claim_count": extract_payload.accepted_claim_count,
                    "accepted_mapped_claim_count": extract_payload.accepted_mapped_claim_count,
                    "conflicted_claim_count": extract_payload.conflicted_claim_count,
                    "model_call_count": extract_payload.model_call_count,
                    "segment_count": extract_payload.segment_count,
                }
            if projection is not None:
                key_info.update(projection.key_info)
                core_info.update(projection.core_info)
                for chapter_id, values in projection.system_key_info_chapter2.items():
                    system_key_info_chapter2.setdefault(chapter_id, {}).update(values)
                extracted_field_count = extraction_stats.get("accepted_mapped_claim_count", 0)
                mapped_field_count = extracted_field_count

            fatal_extraction_issues = [
                issue for issue in (extract_payload.issues if extract_payload is not None else ())
                if getattr(issue, "fatal", True)
            ]
            if extract_payload is not None and not fatal_extraction_issues:
                runtime_config = dict(extract_payload.runtime_config)
                pipeline_snapshot = build_pipeline_snapshot(
                    sources=payload.text_sources,
                    pipeline_version=extract_payload.pipeline_version,
                    schema_version=extract_payload.schema_version,
                    prompt_version=extract_payload.prompt_version,
                    model_name=extract_payload.model_name,
                    embedding_model=extract_payload.embedding_model,
                    sparse_tokenizer_version=extract_payload.sparse_tokenizer_version,
                    index_version=extract_payload.index_version,
                    segmentation_version=extract_payload.segmentation_version,
                    segmentation_config=extract_payload.segmentation_config.model_dump(mode="json"),
                    retrieval_config={
                        key: runtime_config[key]
                        for key in ("dense_top_k", "sparse_top_k", "field_fused_top_k", "rrf_rank_constant")
                        if key in runtime_config
                    },
                    extraction_config={
                        key: runtime_config[key]
                        for key in ("group_context_token_budget",)
                        if key in runtime_config
                    },
                )
                snapshot_core_info = dict(extract_payload.projection.core_info)
                snapshot_key_info = dict(extract_payload.projection.key_info)
                snapshot_chapter2 = dict(extract_payload.projection.system_key_info_chapter2)
                snapshot_hash = compute_content_hash(
                    {
                        "source_ids": [source.source_id for source in payload.text_sources],
                        "core_info": snapshot_core_info,
                        "key_info": snapshot_key_info,
                        "system_key_info_chapter2": snapshot_chapter2,
                        "claims": [claim.model_dump(mode="json") for claim in extract_payload.claims],
                        "extraction_corpus_id": extraction_corpus_id,
                        "extraction_stats": extraction_stats,
                        "pipeline_identity": {
                            "pipeline_version": extract_payload.pipeline_version,
                            "schema_version": extract_payload.schema_version,
                            "prompt_version": extract_payload.prompt_version,
                            "model_name": extract_payload.model_name,
                            "embedding_model": extract_payload.embedding_model,
                            "sparse_tokenizer_version": extract_payload.sparse_tokenizer_version,
                            "index_version": extract_payload.index_version,
                            "segmentation_version": extract_payload.segmentation_version,
                            "segmentation_config": extract_payload.segmentation_config.model_dump(mode="json"),
                            "pipeline_snapshot": pipeline_snapshot.model_dump(mode="json"),
                        },
                    }
                )
                structured_snapshot = StructuredInfoSnapshot(
                    snapshot_id=f"structured_{snapshot_hash[:16]}",
                    evidence_ids=[],
                    corpus_id=str(extraction_corpus_id),
                    source_ids=tuple(source.source_id for source in payload.text_sources),
                    core_info=snapshot_core_info,
                    key_info=snapshot_key_info,
                    system_key_info_chapter2=snapshot_chapter2,
                    pipeline_version=extract_payload.pipeline_version,
                    schema_version=extract_payload.schema_version,
                    prompt_version=extract_payload.prompt_version,
                    model_name=extract_payload.model_name,
                    embedding_model=extract_payload.embedding_model,
                    sparse_tokenizer_version=extract_payload.sparse_tokenizer_version,
                    index_version=extract_payload.index_version,
                    segmentation_version=extract_payload.segmentation_version,
                    segmentation_config=extract_payload.segmentation_config,
                    retrieval_config=dict(pipeline_snapshot.retrieval_config),
                    extraction_config=dict(pipeline_snapshot.extraction_config),
                    claims=extract_payload.claims,
                    issues=[
                        {
                            "code": issue.stage,
                            "message": issue.message,
                            "field_path": issue.field_path,
                        }
                        for issue in extract_payload.issues
                    ],
                    candidate_claim_count=extract_payload.candidate_claim_count,
                    validated_claim_count=extract_payload.validated_claim_count,
                    accepted_claim_count=extract_payload.accepted_claim_count,
                    accepted_mapped_claim_count=extract_payload.accepted_mapped_claim_count,
                    content_hash=snapshot_hash,
                )

        fatal_issues = [
            issue for issue in extraction_issues if bool((issue.get("details") or {}).get("fatal", True))
        ]
        has_persistable_conflict = bool(
            extract_payload is not None
            and extract_payload.conflicted_claim_count > 0
            and structured_snapshot is not None
        )
        if fatal_issues or (
            payload.require_structured_extraction
            and extracted_field_count == 0
            and not has_persistable_conflict
            and not payload.allow_empty_revision
        ):
            failure_message = _structured_extraction_failure_message(fatal_issues or extraction_issues)
            await _notify(payload.progress_callback, failure_message, frontend=True)
            return ServiceResult(
                status="failed",
                gate_results=[
                    QualityGateResult(
                        gate="evidence",
                        passed=False,
                        message=failure_message,
                        error_code=ErrorCode.TOOL_EXECUTION_FAILED,
                        error_details={
                            "stage": "structured_extract",
                            "issue_count": len(extraction_issues),
                        },
                    )
                ],
                error_code=ErrorCode.TOOL_EXECUTION_FAILED,
                message=failure_message,
                data={
                    "tool_issues": extraction_issues,
                    "extracted_field_count": extracted_field_count,
                    "mapped_field_count": mapped_field_count,
                },
            )

        material_evidence = self._material_evidence_items(
            sources=payload.text_sources,
            vector_ref=vector_ref,
            material_corpus_id=material_corpus_id,
        )
        material_ids = [item.evidence_id for item in material_evidence]
        if structured_snapshot is not None:
            structured_snapshot.evidence_ids = material_ids
        evidence_batch = list(material_evidence)
        if structured_snapshot is not None:
            evidence_batch.append(
                EvidenceItem(
                    evidence_id=f"ev_structured_{structured_snapshot.content_hash[:16]}",
                    source_type=EvidenceSourceType.STRUCTURED_EXTRACT,
                    source_ref=structured_snapshot.snapshot_id,
                    content_hash=structured_snapshot.content_hash,
                    structured_ref=structured_snapshot.snapshot_id,
                    summary=f"structured_fields={extracted_field_count}",
                )
            )
        registry_state = {
            **payload.context_state,
            "core_info": core_info,
            "key_info": key_info,
            "system_key_info_chapter2": system_key_info_chapter2,
        }
        assessment_object_registry: dict[str, Any] = {}
        if _has_application_source(registry_state):
            assessment_object_registry = build_assessment_objects(registry_state)["assessment_objects"]

        revision_hash = compute_content_hash(
            {
                "source_ids": [source.source_id for source in payload.text_sources],
                "active_uploaded_refs": sorted(payload.active_uploaded_refs),
                "corpus_id": material_corpus_id,
                "snapshot_id": structured_snapshot.snapshot_id if structured_snapshot is not None else None,
                "evidence_ids": [item.evidence_id for item in evidence_batch],
                "core_info": core_info,
                "key_info": key_info,
                "system_key_info_chapter2": system_key_info_chapter2,
                "assessment_object_registry": assessment_object_registry,
            }
        )
        revision = MaterialRevision(
            revision_id=f"material_{revision_hash[:20]}",
            corpus_id=material_corpus_id,
            evidence_ids=[item.evidence_id for item in evidence_batch],
            structured_snapshot_id=(structured_snapshot.snapshot_id if structured_snapshot is not None else None),
            source_ids=[source.source_id for source in payload.text_sources],
            sources=list(payload.text_sources),
            active_uploaded_refs=sorted(payload.active_uploaded_refs),
            core_info=core_info,
            key_info=key_info,
            system_key_info_chapter2=system_key_info_chapter2,
            assessment_object_registry=assessment_object_registry,
            pipeline_snapshot=pipeline_snapshot,
        )
        result = MaterialIngestionResult(
            file_list=file_list,
            current_files=current_files,
            file_vector_uri=vector_uris,
            material_corpus_id=material_corpus_id,
            material_extraction_corpus_id=extraction_corpus_id,
            material_revision_id=revision.revision_id,
            material_evidence_ids=sorted(material_ids),
            evidence_ids=[],
            duplicate_evidence_ids=[],
            structured_snapshot=structured_snapshot,
            core_info=core_info,
            key_info=key_info,
            system_key_info_chapter2=system_key_info_chapter2,
            assessment_object_registry=assessment_object_registry,
            extracted_field_count=extracted_field_count,
            mapped_field_count=mapped_field_count,
            extraction_stats=extraction_stats,
            tool_issues=[
                *(_tool_issue("attachment", err) for err in attachment_parse_errors),
                *extraction_issues,
            ],
            quality_report=(extract_payload.quality_report if extract_payload is not None else None),
        )
        result.model_dump(mode="json")
        memory_namespace = MemoryNamespace(
            tenant_id=str(payload.context_state.get("tenant_id") or "crypto_agent"),
            owner_user_id=session.owner_user_id,
            thread_id=session.thread_id,
            report_id=session.active_report_id,
            version_id=session.active_version_id,
        )
        memory_service = ReportMemoryService(self.lifecycle_store.session_store)
        planned_records = plan_material_records(
            memory_service,
            memory_namespace,
            {
                "key_info": key_info,
                "core_info": core_info,
                "system_key_info_chapter2": system_key_info_chapter2,
                "assessment_object_registry": assessment_object_registry,
            },
            source_refs=sorted({source.source_ref for source in payload.text_sources}),
            evidence_ids=[item.evidence_id for item in evidence_batch],
            field_provenance=derive_field_provenance(
                {
                    "key_info": key_info,
                    "core_info": core_info,
                    "system_key_info_chapter2": system_key_info_chapter2,
                    "assessment_object_registry": assessment_object_registry,
                },
                structured_snapshot.model_dump(mode="json") if structured_snapshot is not None else None,
                [source.model_dump(mode="json") for source in payload.text_sources],
                [item.model_dump(mode="json") for item in evidence_batch],
            ),
        )
        await _notify(payload.progress_callback, "正在原子登记材料版本...")
        evidence_ids, duplicate_ids, updated_session = await self.lifecycle_store.atomic_upsert_evidence_batch(
            session,
            revision,
            evidence_batch,
            structured_snapshot,
            expected_memory_ids=[record.memory_id for record in planned_records],
            memory_sync_scope={
                "tenant_id": str(payload.context_state.get("tenant_id") or "crypto_agent"),
                "owner_user_id": session.owner_user_id,
                "thread_id": session.thread_id,
                "report_id": session.active_report_id,
                "version_id": session.active_version_id,
            },
        )
        session.evidence_index = updated_session.evidence_index
        session.active_material_revision = updated_session.active_material_revision
        session.memory_sync_journal = updated_session.memory_sync_journal
        session.sequence_number = updated_session.sequence_number
        session.updated_at = updated_session.updated_at
        result.evidence_ids = evidence_ids
        result.duplicate_evidence_ids = duplicate_ids
        await _notify(payload.progress_callback, f"已登记材料版本，新增 {len(evidence_ids)} 条，重复 {len(duplicate_ids)} 条。")
        return ServiceResult(status="succeeded", data=result.model_dump(mode="json"))

    @staticmethod
    def _material_evidence_items(
        *,
        sources: list[TextSource],
        vector_ref: str | None,
        material_corpus_id: str | None,
    ) -> list[EvidenceItem]:
        evidence_items: list[EvidenceItem] = []
        for source in sources:
            source_type = (
                EvidenceSourceType.UPLOADED_FILE
                if source.source_type == "uploaded_file"
                else EvidenceSourceType.USER_TEXT
            )
            identity_hash = compute_content_hash(
                {
                    "source_type": source_type.value,
                    "source_ref": source.source_ref,
                    "content_hash": source.content_hash,
                    "corpus_id": material_corpus_id,
                }
            )
            evidence_items.append(EvidenceItem(
                evidence_id=f"ev_source_{identity_hash[:20]}",
                source_id=source.source_id,
                source_type=source_type,
                source_ref=source.source_ref,
                source_name=source.source_name,
                content_hash=source.content_hash,
                extracted_text_ref=(
                    f"file_content/{source.source_ref}"
                    if source.source_type == "uploaded_file"
                    else f"message_content/{source.source_ref}"
                ),
                vector_ref=vector_ref,
                corpus_id=material_corpus_id,
                summary=_summarize_text(source.content),
            ))
        return evidence_items


def _normalize_info_key(key: str) -> str:
    return str(key).replace(",", "，").replace("(", "（").replace(")", "）").replace(" ", "")


def _strip_core_info_prefix(key: str) -> str:
    return key.removeprefix("核心信息表-")


def _core_info_keys() -> set[str]:
    from crypto_agent_domain.report.domain.report_preprocessor import schema

    core_schema = schema.get("核心信息表", {})
    return {_normalize_info_key(str(key)) for key in core_schema} if isinstance(core_schema, dict) else set()


_CORE_INFO_KEYS = _core_info_keys()


def _initialized_key_info(existing: Any) -> dict[str, Any]:
    output: dict[str, Any] = {}
    for fields in info_json.values():
        for field in fields:
            output.setdefault(str(field), None)
    if isinstance(existing, dict):
        for key, value in existing.items():
            output[_normalize_info_key(str(key))] = value
    return output


def _is_present(value: Any) -> bool:
    if value is None:
        return False
    if isinstance(value, str) and not value.strip():
        return False
    if isinstance(value, (list, tuple, set, dict)) and not value:
        return False
    return True


def _present_values(values: dict[str, Any]) -> dict[str, Any]:
    return {key: value for key, value in values.items() if _is_present(value)}


def _extract_file_text(file_info: dict[str, Any]) -> str:
    data = file_info.get("data")
    if isinstance(data, dict) and data.get("content") is not None:
        return str(data.get("content"))
    if file_info.get("content") is not None:
        return str(file_info.get("content"))
    return ""


def _summarize_text(value: str, limit: int = 160) -> str:
    normalized = " ".join(str(value).split())
    return normalized[:limit]


def _tool_issue(stage: str, message: str, details: dict[str, Any] | None = None) -> dict[str, Any]:
    return {"stage": stage, "message": message, "details": details or {}}


def _structured_extraction_failure_message(extraction_issues: list[dict[str, Any]]) -> str:
    if not extraction_issues:
        return "结构化信息提取失败：模型未返回可用字段。"
    first_issue = extraction_issues[0]
    details = first_issue.get("details") if isinstance(first_issue, dict) else {}
    prompt_path = ""
    if isinstance(details, dict):
        prompt_path = str(details.get("prompt_path") or "").strip()
    reason = str(first_issue.get("message") or "unknown").strip()
    if prompt_path:
        return f"结构化信息提取失败：{prompt_path} 返回失败（{reason}）。"
    return f"结构化信息提取失败：{reason}。"


async def _notify(progress_callback: Any, message: str, *, frontend: bool = False) -> None:
    LOGGER.info("[report_ingestion] %s", message)
    if progress_callback is None or not frontend:
        return
    result = progress_callback(message)
    if inspect.isawaitable(result):
        await result


def _has_application_source(state: dict[str, Any]) -> bool:
    for payload in (state.get("core_info"), state.get("key_info")):
        if not isinstance(payload, dict):
            continue
        if payload.get("dSystemAssetCriticalBusinessApplications") or payload.get("bSystemName") or payload.get("系统名称"):
            return True
    return False
