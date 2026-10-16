from __future__ import annotations

import asyncio
import json
from pathlib import Path
from typing import Any

from langchain_core.messages import HumanMessage
from langchain_core.documents import Document

from crypto_agent_domain.report.capabilities import ChapterEvidenceRetrievalToolClass
from crypto_agent_domain.report.domain.material_extraction import TextSource, build_field_groups, content_hash
from crypto_agent_domain.report.tools import (
    AttachmentInfoTool,
    DocumentEmbeddingToolClass,
    StructuredInfoExtractToolClass,
    ToolExecutor,
)
from crypto_agent_domain.report.tools.core import ToolRegistry
from crypto_agent_domain.report.tools.core import ToolExecutionContext
from crypto_agent_domain.report.workflows.report_lifecycle.lifecycle import FileReportLifecycleStore, ReportSession
from crypto_agent_domain.report.workflows.report_lifecycle.services import MaterialIngestionInput, MaterialIngestionService
from crypto_agent_domain.report.workflows.report_lifecycle.writer.evidence_prefetch import WriterEvidencePrefetcher


def _source(text: str, *, source_ref: str = "file-a", source_type: str = "uploaded_file") -> TextSource:
    digest = content_hash(text)
    return TextSource(
        source_id=f"{source_type}:{source_ref}:{digest[:12]}",
        source_type=source_type,
        source_ref=source_ref,
        source_name=f"{source_ref}.txt",
        content_hash=digest,
        content=text,
    )


def _group(group_id: str):
    return next(item for item in build_field_groups() if item.group_id == group_id)


def _dense_search(segments, queries, limit, corpus_uri):
    _ = limit, corpus_uri
    ranking = [segment.segment_id for segment in segments]
    return {query: ranking for query in queries}


def _model(responses: dict[str, list[dict[str, Any]]] | None = None, raw: str | None = None):
    async def invoke(messages: list[Any]) -> str:
        if raw is not None:
            return raw
        system = str(messages[0].content)
        context = json.loads(str(messages[1].content))
        segment_id = context[0]["segment_id"]
        group_id = next(group_id for group_id in (responses or {}) if group_id in system)
        claims = []
        for item in (responses or {}).get(group_id, []):
            claim = dict(item)
            claim["evidence"] = [{"segment_id": segment_id, "quote": claim.pop("quote")}]
            claims.append(claim)
        return json.dumps({"group_id": group_id, "claims": claims}, ensure_ascii=False)

    return invoke


def _executor(model, embed=None, dense_search=_dense_search) -> ToolExecutor:
    def default_embed(uri: str, content: str) -> str:
        assert content
        return f"{uri}.db"

    registry = ToolRegistry()
    registry.register(AttachmentInfoTool)
    registry.register(DocumentEmbeddingToolClass(embedding_func=embed or default_embed))
    registry.register(StructuredInfoExtractToolClass(model_invoke=model, dense_search=dense_search))
    return ToolExecutor(registry)


def test_ingestion_creates_traceable_v2_snapshot_and_evidence(tmp_path: Path) -> None:
    text = "系统名称为测试系统。系统承载核心业务。"
    responses = {
        "general_overview": [{"field_path": "系统名称", "value": "测试系统", "quote": "测试系统"}],
        "system_overview": [
            {
                "field_path": "被测系统核心信息-aBusinessSituation",
                "value": "核心业务",
                "quote": "核心业务",
            }
        ],
    }

    async def run() -> None:
        store = FileReportLifecycleStore.from_root(tmp_path / "sessions")
        service = MaterialIngestionService(tool_executor=_executor(_model(responses)), lifecycle_store=store)
        source = _source(text)
        result = await service.ingest(
            ReportSession(thread_id="thread-a", owner_user_id="user-a"),
            MaterialIngestionInput(
                messages=[HumanMessage(content="材料")],
                current_files=[{"id": "file-a", "filename": "file-a.txt"}],
                resolved_files=[{"id": "file-a", "filename": "file-a.txt", "data": {"content": text}}],
                data_dir=str(tmp_path / "vectors"),
                text_sources=[source],
                extraction_groups=[_group("general_overview"), _group("system_overview")],
                extraction_config={
                    "segmentation": {"target_tokens": 120, "max_tokens": 160, "overlap_tokens": 20}
                },
                require_structured_extraction=True,
                context_state={"key_info": {"部署环境": "历史环境"}, "core_info": {}, "system_key_info_chapter2": {}},
            ),
        )
        assert result.status == "succeeded"
        assert result.data["key_info"]["系统名称"] == "测试系统"
        assert result.data["extracted_field_count"] == 2
        assert result.data["extraction_stats"]["model_call_count"] == 2
        snapshot = result.data["structured_snapshot"]
        assert snapshot["pipeline_version"] == "text-extraction/v2"
        assert snapshot["segmentation_config"] == {
            "target_tokens": 120,
            "max_tokens": 160,
            "overlap_tokens": 20,
            "version": "text-segmentation/v1",
        }
        assert "部署环境" not in snapshot["key_info"]
        assert snapshot["claims"][0]["anchors"]
        assert snapshot["retrieval_config"]["dense_top_k"] == 12
        assert result.data["quality_report"]["supported_field_count"] == 2
        loaded = await store.load_session("thread-a", "user-a")
        assert len(loaded.evidence_index) == 2
        persisted = await store.load_structured_snapshot("thread-a", "user-a", snapshot["snapshot_id"])
        assert persisted.claims[0].anchors
        assert persisted.pipeline_version == "text-extraction/v2"
        assert persisted.segmentation_config.target_tokens == 120
        assert loaded.active_material_revision.pipeline_snapshot is not None
        assert loaded.active_material_revision.pipeline_snapshot.fingerprint.startswith("pipeline_")

    asyncio.run(run())


def test_conflicting_candidate_values_and_evidence_survive_snapshot_persistence(tmp_path: Path) -> None:
    text = "材料甲称系统A，材料乙称系统B。"
    responses = {
        "general_overview": [
            {"field_path": "系统名称", "value": "系统A", "quote": "系统A"},
            {"field_path": "系统名称", "value": "系统B", "quote": "系统B"},
        ]
    }

    async def run() -> None:
        store = FileReportLifecycleStore.from_root(tmp_path / "sessions")
        service = MaterialIngestionService(tool_executor=_executor(_model(responses)), lifecycle_store=store)
        result = await service.ingest(
            ReportSession(thread_id="thread-conflict", owner_user_id="user-a"),
            MaterialIngestionInput(
                text_sources=[_source(text)],
                extraction_groups=[_group("general_overview")],
                data_dir=str(tmp_path / "vectors"),
                require_structured_extraction=True,
                context_state={"key_info": {}},
            ),
        )

        assert result.status == "succeeded"
        snapshot = result.data["structured_snapshot"]
        persisted = await store.load_structured_snapshot(
            "thread-conflict", "user-a", snapshot["snapshot_id"]
        )
        conflict = persisted.claims[0]
        assert conflict.status == "conflicted"
        assert conflict.value is None
        assert {candidate.value for candidate in conflict.candidate_claims} == {"系统A", "系统B"}
        assert {anchor.quote for candidate in conflict.candidate_claims for anchor in candidate.anchors} == {
            "系统A",
            "系统B",
        }

    asyncio.run(run())


def test_invalid_group_output_fails_without_activating_evidence(tmp_path: Path) -> None:
    async def run() -> None:
        store = FileReportLifecycleStore.from_root(tmp_path / "sessions")
        service = MaterialIngestionService(tool_executor=_executor(_model(raw="not-json")), lifecycle_store=store)
        result = await service.ingest(
            ReportSession(thread_id="thread-invalid", owner_user_id="user-a"),
            MaterialIngestionInput(
                text_sources=[_source("没有可抽取字段")],
                extraction_groups=[_group("general_overview")],
                data_dir=str(tmp_path / "vectors"),
                require_structured_extraction=True,
                context_state={"key_info": {}},
            ),
        )
        assert result.status == "failed"
        loaded = await store.load_session("thread-invalid", "user-a")
        assert loaded.evidence_index == {}

    asyncio.run(run())


def test_unknown_field_cannot_open_success_gate(tmp_path: Path) -> None:
    responses = {
        "general_overview": [
            {"field_path": "fake", "value": "unsupported", "quote": "材料"}
        ]
    }

    async def run() -> None:
        store = FileReportLifecycleStore.from_root(tmp_path / "sessions")
        service = MaterialIngestionService(tool_executor=_executor(_model(responses)), lifecycle_store=store)
        result = await service.ingest(
            ReportSession(thread_id="thread-unknown", owner_user_id="user-a"),
            MaterialIngestionInput(
                text_sources=[_source("材料")],
                extraction_groups=[_group("general_overview")],
                data_dir=str(tmp_path / "vectors"),
                require_structured_extraction=True,
                context_state={"key_info": {}},
            ),
        )
        assert result.status == "failed"
        assert result.data["extracted_field_count"] == 0

    asyncio.run(run())


def test_unprefixed_core_fields_project_to_core_info(tmp_path: Path) -> None:
    text = "被测单位A负责系统建设。"
    responses = {
        "core_unit": [
            {"field_path": "核心信息表-aUnitName", "value": "被测单位A", "quote": "被测单位A"}
        ]
    }

    async def run() -> None:
        store = FileReportLifecycleStore.from_root(tmp_path / "sessions")
        service = MaterialIngestionService(tool_executor=_executor(_model(responses)), lifecycle_store=store)
        result = await service.ingest(
            ReportSession(thread_id="thread-core", owner_user_id="user-a"),
            MaterialIngestionInput(
                text_sources=[_source(text)],
                extraction_groups=[_group("core_unit")],
                data_dir=str(tmp_path / "vectors"),
                require_structured_extraction=True,
                context_state={"key_info": {}, "core_info": {}},
            ),
        )
        assert result.status == "succeeded"
        assert result.data["core_info"] == {"aUnitName": "被测单位A"}

    asyncio.run(run())


def test_vector_index_failure_stops_before_extraction(tmp_path: Path) -> None:
    def fail_dense(segments, queries, limit, corpus_uri):
        raise RuntimeError(f"vector unavailable: {corpus_uri}:{len(segments)}:{len(queries)}:{limit}")

    async def run() -> None:
        store = FileReportLifecycleStore.from_root(tmp_path / "sessions")
        service = MaterialIngestionService(
            tool_executor=_executor(_model({}), dense_search=fail_dense),
            lifecycle_store=store,
        )
        result = await service.ingest(
            ReportSession(thread_id="thread-vector", owner_user_id="user-a"),
            MaterialIngestionInput(
                current_files=[{"id": "file-a", "filename": "a.txt"}],
                resolved_files=[{"id": "file-a", "filename": "a.txt", "data": {"content": "正文"}}],
                data_dir=str(tmp_path / "vectors"),
                text_sources=[_source("正文")],
                extraction_groups=[_group("general_overview")],
            ),
        )
        assert result.status == "failed"
        assert result.error_code == "tool_execution_failed"

    asyncio.run(run())


def test_same_source_material_is_deduplicated(tmp_path: Path) -> None:
    async def run() -> None:
        store = FileReportLifecycleStore.from_root(tmp_path / "sessions")
        service = MaterialIngestionService(
            tool_executor=_executor(_model({"general_overview": []})),
            lifecycle_store=store,
        )
        source = _source("重复材料", source_ref="message-a", source_type="user_message")
        session = ReportSession(thread_id="thread-dedupe", owner_user_id="user-a")
        payload = MaterialIngestionInput(
            text_sources=[source],
            extraction_groups=[_group("general_overview")],
            data_dir=str(tmp_path / "vectors"),
            context_state={"key_info": {}},
        )
        first = await service.ingest(session, payload)
        second = await service.ingest(session, payload)
        assert first.status == second.status == "succeeded"
        assert len(first.data["evidence_ids"]) == 2
        assert second.data["evidence_ids"] == []
        assert second.data["duplicate_evidence_ids"] == first.data["evidence_ids"]

    asyncio.run(run())


def test_user_message_evidence_uses_unified_writer_vector_index(tmp_path: Path) -> None:
    text = "用户补充：系统名称为消息系统。"
    responses = {
        "general_overview": [
            {"field_path": "系统名称", "value": "消息系统", "quote": "消息系统"}
        ]
    }

    async def run() -> None:
        store = FileReportLifecycleStore.from_root(tmp_path / "sessions")
        service = MaterialIngestionService(tool_executor=_executor(_model(responses)), lifecycle_store=store)
        source = _source(text, source_ref="message-1", source_type="user_message")
        result = await service.ingest(
            ReportSession(thread_id="thread-message", owner_user_id="user-a"),
            MaterialIngestionInput(
                text_sources=[source],
                extraction_groups=[_group("general_overview")],
                data_dir=str(tmp_path / "vectors"),
                require_structured_extraction=True,
                context_state={"key_info": {}},
            ),
        )
        loaded = await store.load_session("thread-message", "user-a")
        evidence = next(item for item in loaded.evidence_index.values() if item.source_type.value == "user_text")
        assert result.status == "succeeded"
        assert evidence.source_id == source.source_id
        assert evidence.vector_ref == result.data["file_vector_uri"][0]

    asyncio.run(run())


def test_empty_revision_revokes_active_material_and_derived_fields(tmp_path: Path) -> None:
    async def run() -> None:
        store = FileReportLifecycleStore.from_root(tmp_path / "sessions")
        service = MaterialIngestionService(
            tool_executor=_executor(_model({"general_overview": []})), lifecycle_store=store
        )
        session = ReportSession(thread_id="thread-empty", owner_user_id="user-a")
        first = await service.ingest(
            session,
            MaterialIngestionInput(
                text_sources=[_source("系统材料A")],
                extraction_groups=[_group("general_overview")],
                data_dir=str(tmp_path / "vectors"),
                context_state={"key_info": {"系统名称": "旧系统"}},
            ),
        )
        assert first.status == "succeeded"

        empty = await service.ingest(
            session,
            MaterialIngestionInput(
                text_sources=[],
                allow_empty_revision=True,
                require_structured_extraction=True,
                context_state={"key_info": first.data["key_info"]},
            ),
        )
        assert empty.status == "succeeded"
        assert empty.data["material_corpus_id"] is None
        assert empty.data["material_evidence_ids"] == []
        assert not any(value for value in empty.data["key_info"].values())
        loaded = await store.load_session("thread-empty", "user-a")
        assert loaded.active_material_revision is not None
        assert loaded.active_material_revision.evidence_ids == []
        assert loaded.evidence_index

    asyncio.run(run())


def test_second_ingestion_activates_corpus_scoped_evidence_for_writer(tmp_path: Path) -> None:
    class FakeWriterVectorRuntime:
        def embed_query(self, query: str):
            assert query
            return [0.1]

        def query_by_vector(self, uri: str, query_vector: list[float], k: int):
            assert uri == second_vector_ref
            assert query_vector == [0.1]
            assert k > 0
            return [
                (
                    Document(
                        page_content=source.content,
                        metadata={"source_id": source.source_id, "segment_id": f"seg-{index}"},
                    ),
                    0.9,
                )
                for index, source in enumerate(second_sources)
            ]

    class FakeWriterProvider:
        def build_document_vector_store_runtime(self):
            return FakeWriterVectorRuntime()

    async def run() -> None:
        nonlocal second_vector_ref
        store = FileReportLifecycleStore.from_root(tmp_path / "sessions")
        service = MaterialIngestionService(
            tool_executor=_executor(_model({"general_overview": []})),
            lifecycle_store=store,
        )
        first_source = _source("系统材料A", source_ref="file-a")
        added_source = _source("密码产品材料B", source_ref="file-b")
        session = ReportSession(thread_id="thread-revision", owner_user_id="user-a")

        first = await service.ingest(
            session,
            MaterialIngestionInput(
                text_sources=[first_source],
                extraction_groups=[_group("general_overview")],
                data_dir=str(tmp_path / "vectors"),
            ),
        )
        second = await service.ingest(
            session,
            MaterialIngestionInput(
                text_sources=second_sources,
                extraction_groups=[_group("general_overview")],
                data_dir=str(tmp_path / "vectors"),
            ),
        )
        assert first.status == second.status == "succeeded"
        assert first.data["material_corpus_id"] != second.data["material_corpus_id"]
        assert not set(first.data["material_evidence_ids"]) & set(second.data["material_evidence_ids"])

        second_vector_ref = second.data["file_vector_uri"][0]
        loaded = await store.load_session("thread-revision", "user-a")
        active = [loaded.evidence_index[item] for item in second.data["material_evidence_ids"]]
        assert len(active) == 2
        assert {item.corpus_id for item in active} == {second.data["material_corpus_id"]}
        assert {item.vector_ref for item in active} == {second_vector_ref}

        registry = ToolRegistry()
        registry.register(ChapterEvidenceRetrievalToolClass())
        bundles = await WriterEvidencePrefetcher(ToolExecutor(registry)).prefetch_batch(
            chapter_ids=["section_2_4_3"],
            chapter_titles={"section_2_4_3": "密码产品"},
            session=loaded,
            state={
                "material_corpus_id": second.data["material_corpus_id"],
                "material_evidence_ids": second.data["material_evidence_ids"],
                "chapter_retrieval_mode": "vector",
            },
            tool_context=ToolExecutionContext(runtime=FakeWriterProvider()),
        )
        assert set(bundles["section_2_4_3"].evidence_ids) == set(second.data["material_evidence_ids"])

    second_sources = [
        _source("系统材料A", source_ref="file-a"),
        _source("密码产品材料B", source_ref="file-b"),
    ]
    second_vector_ref = ""
    asyncio.run(run())
