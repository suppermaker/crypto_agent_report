from __future__ import annotations

import asyncio
import json
from pathlib import Path

from docx import Document

from crypto_agent_domain.report.workflows.report_lifecycle.lifecycle import (
    AuditResult,
    EvidenceItem,
    EvidenceSourceType,
    FileReportLifecycleStore,
    ReportSession,
)
from crypto_agent_domain.report.workflows.report_lifecycle.nodes import publish_nodes
from crypto_agent_domain.report.domain.report_memory import MemoryNamespace, ReportMemoryService
from crypto_agent_domain.report.workflows.report_lifecycle.runtime_config import _build_lifecycle_store
from crypto_agent_domain.report.workflows.report_lifecycle.services import (
    ReportPublishingInput,
    ReportPublishingService,
)


def _write_docx(path: Path, text: str) -> None:
    doc = Document()
    doc.add_paragraph(text)
    doc.save(path)


def test_report_publishing_service_publishes_active_artifact(tmp_path: Path) -> None:
    async def run() -> None:
        store = FileReportLifecycleStore.from_root(tmp_path / "lifecycle")
        session = await store.load_session("thread-phase4", "user-phase4")
        session.evidence_index = {
            evidence_id: EvidenceItem(
                evidence_id=evidence_id,
                source_type=EvidenceSourceType.UPLOADED_FILE,
                source_ref=f"{evidence_id}.docx",
                content_hash=f"hash-{evidence_id}",
                summary=evidence_id,
            )
            for evidence_id in ("ev-a", "ev-b")
        }
        final_report_path = tmp_path / "report.docx"
        generated_data_path = tmp_path / "generated.json"
        retrieval_manifest_path = tmp_path / "generated.evidence.json"
        _write_docx(final_report_path, "系统A 符合")
        generated_data_path.write_text(
            json.dumps({"section_1": {"system_name": "系统A"}}, ensure_ascii=False),
            encoding="utf-8",
        )
        retrieval_manifest_path.write_text('{"section_1": {"evidence_ids": ["ev-a", "ev-b"]}}', encoding="utf-8")

        result = await ReportPublishingService(lifecycle_store=store).publish(
            session,
            ReportPublishingInput(
                report_id="report_phase4",
                writer_artifact_ref="writer://phase4",
                generated_data_path=str(generated_data_path),
                generated_data_roots=[str(tmp_path)],
                report_draft_path=str(final_report_path),
                report_draft_roots=[str(tmp_path)],
                final_report_path=str(final_report_path),
                final_report_roots=[str(tmp_path)],
                audit_result=AuditResult(
                    passed=True,
                    integrity_passed=True,
                    consistency_passed=True,
                    audit_ref=str(final_report_path),
                ),
                material_corpus_id="corpus-phase4",
                section_evidence_map={"section_1": ["ev-a", "ev-b"]},
                retrieval_manifest_path=str(retrieval_manifest_path),
            ),
        )

        assert result.status == "succeeded"
        loaded = await store.load_session("thread-phase4", "user-phase4")
        assert loaded.active_report_id == "report_phase4"
        assert loaded.active_version_id == result.data["active_version_id"]
        artifact = await store.load_artifact_index(
            "thread-phase4",
            "user-phase4",
            "report_phase4",
            result.data["active_version_id"],
        )
        assert artifact.status.value == "published"
        assert artifact.audit_result and artifact.audit_result.passed is True
        assert artifact.section_index["section_1"].content_hash
        assert artifact.material_corpus_id == "corpus-phase4"
        assert artifact.section_index["section_1"].evidence_ids == ["ev-a", "ev-b"]
        assert artifact.retrieval_manifest_ref != str(retrieval_manifest_path)
        assert Path(artifact.retrieval_manifest_ref or "").read_text(encoding="utf-8") == retrieval_manifest_path.read_text(encoding="utf-8")

    asyncio.run(run())


def test_report_publishing_service_rejects_report_outside_allowed_roots(tmp_path: Path) -> None:
    async def run() -> None:
        store = FileReportLifecycleStore.from_root(tmp_path / "lifecycle")
        session = await store.load_session("thread-phase4-root", "user-phase4")
        final_report_path = tmp_path / "report.docx"
        _write_docx(final_report_path, "系统A 符合")
        allowed_root = tmp_path / "allowed"
        allowed_root.mkdir()

        result = await ReportPublishingService(lifecycle_store=store).publish(
            session,
            ReportPublishingInput(
                report_id="report_phase4",
                final_report_path=str(final_report_path),
                final_report_roots=[str(allowed_root)],
            ),
        )

        assert result.status == "failed"
        assert result.error_details == {"error_class": "ValueError", "gate": "publish"}

    asyncio.run(run())


def test_publish_report_node_emits_download_ref_like_revise_prompt_4a(tmp_path: Path, monkeypatch) -> None:
    async def run() -> None:
        monkeypatch.delenv("REPORT_BACKEND_BASE_API", raising=False)
        runtime_root = tmp_path / "output"
        render_dir = runtime_root / "render"
        writer_dir = runtime_root / "writer"
        render_dir.mkdir(parents=True)
        writer_dir.mkdir(parents=True)
        final_report_path = render_dir / "crypto_report.docx"
        generated_data_path = writer_dir / "generated.json"
        _write_docx(final_report_path, "报告内容")
        generated_data_path.write_text(json.dumps({"section_1": {"title": "ok"}}), encoding="utf-8")

        emitted: list[str] = []

        async def fake_emit_content(message, config) -> None:
            emitted.append(message)

        monkeypatch.setattr(publish_nodes, "_emit_content", fake_emit_content)
        result = await publish_nodes.publish_report_node(
            {
                "report_session": ReportSession(thread_id="thread-download", owner_user_id="user-download"),
                "user_intent": {
                    "intent": "generate_report",
                    "confidence_score": 1.0,
                    "confidence_reason": "test",
                },
                "report_id": "report_download",
                "generated_data_path": str(generated_data_path),
                "report_draft_path": str(final_report_path),
                "final_report_path": str(final_report_path),
                "audit_result": {
                    "passed": True,
                    "integrity_passed": True,
                    "consistency_passed": True,
                },
            },
            {
                "configurable": {
                    "report_runtime_root": str(runtime_root),
                    "lifecycle_root": str(runtime_root / "lifecycle"),
                    "writer_output_dir": str(writer_dir),
                    "render_output_dir": str(render_dir),
                }
            },
        )

        assert result["download_ref"].startswith("/v1/report/download?artifact_id=rpt_")
        assert "📥 **下载链接**: /v1/report/download?artifact_id=rpt_" in result["final_message"]
        assert emitted == ["正在发布报告版本...\n", result["final_message"]]
        assert emitted[-1] == result["final_message"]
        namespace = MemoryNamespace(
            tenant_id="crypto_agent",
            owner_user_id="user-download",
            thread_id="thread-download",
            report_id="report_download",
        )
        memory_service = ReportMemoryService(
            _build_lifecycle_store(
                {
                    "configurable": {
                        "report_runtime_root": str(runtime_root),
                        "lifecycle_root": str(runtime_root / "lifecycle"),
                        "lifecycle_root_roots": [str(runtime_root), str(runtime_root / "lifecycle")],
                        "tenant_id": "crypto_agent",
                        "user_id": "user-download",
                        "thread_id": "thread-download",
                    }
                }
            ).session_store
        )
        events = await memory_service.list_events(namespace)
        assert events[-1].event_type.value == "report_published"
        assert events[-1].report_id == "report_download"
        assert events[-1].version_id == result["active_version_id"]

    asyncio.run(run())


def test_publish_report_node_does_not_emit_thinking_events_around_atomic_publish(tmp_path: Path, monkeypatch) -> None:
    async def run() -> None:
        monkeypatch.delenv("REPORT_BACKEND_BASE_API", raising=False)
        runtime_root = tmp_path / "output"
        render_dir = runtime_root / "render"
        writer_dir = runtime_root / "writer"
        render_dir.mkdir(parents=True)
        writer_dir.mkdir(parents=True)
        final_report_path = render_dir / "crypto_report.docx"
        generated_data_path = writer_dir / "generated.json"
        _write_docx(final_report_path, "报告内容")
        generated_data_path.write_text(json.dumps({"section_1": {"title": "ok"}}), encoding="utf-8")

        events: list[str] = []

        async def fake_emit_content(message, config) -> None:
            events.append(f"content:{message}")

        monkeypatch.setattr(publish_nodes, "_emit_content", fake_emit_content)
        result = await publish_nodes.publish_report_node(
            {
                "report_session": ReportSession(thread_id="thread-fold-close", owner_user_id="user-download"),
                "user_intent": {
                    "intent": "generate_report",
                    "confidence_score": 1.0,
                    "confidence_reason": "test",
                },
                "report_id": "report_download",
                "generated_data_path": str(generated_data_path),
                "report_draft_path": str(final_report_path),
                "final_report_path": str(final_report_path),
                "audit_result": {
                    "passed": True,
                    "integrity_passed": True,
                    "consistency_passed": True,
                },
                "process_logs_fold_open": True,
            },
            {
                "configurable": {
                    "report_runtime_root": str(runtime_root),
                    "lifecycle_root": str(runtime_root / "lifecycle"),
                    "writer_output_dir": str(writer_dir),
                    "render_output_dir": str(render_dir),
                }
            },
        )

        assert result["process_logs_fold_open"] is False
        assert events[0] == "content:正在发布报告版本...\n"
        assert events[1] == f"content:{result['final_message']}"

    asyncio.run(run())


def test_publish_gate_reads_physical_memory_scope(tmp_path: Path) -> None:
    async def run() -> None:
        runtime_root = tmp_path / "output"
        lifecycle_root = runtime_root / "lifecycle"
        config = {
            "configurable": {
                "report_runtime_root": str(runtime_root),
                "lifecycle_root": str(lifecycle_root),
                "lifecycle_root_roots": [str(runtime_root), str(lifecycle_root)],
                "lifecycle_physical_namespace": True,
                "tenant_id": "tenant",
                "user_id": "user",
                "thread_id": "thread",
            }
        }
        namespace = MemoryNamespace(
            tenant_id="tenant", owner_user_id="user", thread_id="thread", report_id="report",
        )
        service = ReportMemoryService(_build_lifecycle_store(config).session_store)
        await service.write(
            namespace, memory_id="m1", memory_type="fact", subject="s", predicate="p",
            value="a", content="a", evidence_ids=["e1"], report_id="report",
        )
        await service.write(
            namespace, memory_id="m2", memory_type="fact", subject="s", predicate="p",
            value="b", content="b", evidence_ids=["e2"], report_id="report",
        )

        try:
            await publish_nodes.publish_report_node(
                {
                    "tenant_id": "tenant",
                    "owner_user_id": "user",
                    "thread_id": "thread",
                    "report_session": ReportSession(thread_id="thread", owner_user_id="user"),
                    "user_intent": {
                        "intent": "generate_report", "confidence_score": 1.0,
                        "confidence_reason": "test",
                    },
                    "report_id": "report",
                },
                config,
            )
        except ValueError as exc:
            assert "unresolved memories" in str(exc)
        else:
            raise AssertionError("publish must reject disputed memory in the physical scope")

    asyncio.run(run())


def test_report_publishing_service_requires_passed_audit(tmp_path: Path) -> None:
    async def run() -> None:
        store = FileReportLifecycleStore.from_root(tmp_path / "lifecycle")
        session = await store.load_session("thread-audit-gate", "user-audit-gate")
        final_report_path = tmp_path / "report.docx"
        _write_docx(final_report_path, "\u7cfb\u7edfA \u7b26\u5408")

        missing = await ReportPublishingService(lifecycle_store=store).publish(
            session,
            ReportPublishingInput(
                report_id="report-audit-gate",
                final_report_path=str(final_report_path),
                final_report_roots=[str(tmp_path)],
            ),
        )
        assert missing.status == "failed"
        assert missing.error_details == {"error_class": "ValueError", "gate": "publish"}

        failed = await ReportPublishingService(lifecycle_store=store).publish(
            session,
            ReportPublishingInput(
                report_id="report-audit-gate",
                final_report_path=str(final_report_path),
                final_report_roots=[str(tmp_path)],
                audit_result=AuditResult(
                    passed=False,
                    integrity_passed=True,
                    consistency_passed=True,
                    evidence_passed=False,
                ),
            ),
        )
        assert failed.status == "failed"
        assert failed.error_details == {"error_class": "ValueError", "gate": "publish"}

    asyncio.run(run())
