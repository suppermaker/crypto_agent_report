from __future__ import annotations

import argparse
import asyncio
import json
import os
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

from langchain_core.messages import HumanMessage

from crypto_agent_domain.report.tools import (
    AttachmentInfoTool,
    DependencyContextTool,
    ImageSessionReadTool,
    ScoreSummaryTool,
    StructuredInfoExtractTool,
    ToolExecutionContext,
    ToolExecutor,
    WriterArtifactStoreTool,
    build_default_report_client_provider,
    build_default_tool_registry,
)
from crypto_agent_domain.report.tools.sessions import (
    FileSessionStore,
    image_session_key,
)
from crypto_agent_domain.report.workflows.report_lifecycle.context import (
    build_ctx_buffer,
    build_snapshot,
    clamp_summaries,
)
from crypto_agent_domain.report.capabilities.dependency_context_tool import build_execution_batches
from crypto_agent_domain.report.domain.report_schema import REPORT_STRUCTURE
from crypto_agent_domain.report.domain.material_extraction import TextSource, build_field_groups, content_hash


@dataclass
class SmokeStep:
    name: str
    status: str
    detail: str = ""
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class SmokeReport:
    status: str
    input_path: str
    thread_id: str
    steps: list[SmokeStep]


def _status_from_steps(steps: list[SmokeStep]) -> str:
    if any(step.status == "failed" for step in steps):
        return "failed"
    if any(step.status == "blocked" for step in steps):
        return "blocked"
    return "passed"


def _read_text_preview(path: Path, max_chars: int = 12_000) -> str:
    """Read supported smoke input as text or fail without substituting metadata."""
    suffix = path.suffix.lower()
    if suffix in {".txt", ".md", ".json", ".csv"}:
        return path.read_text(encoding="utf-8", errors="ignore")[:max_chars]

    if suffix == ".pdf":
        import fitz  # type: ignore

        doc = fitz.open(path)
        try:
            text = "\n".join(page.get_text("text") for page in doc)
        finally:
            doc.close()
        if not text.strip():
            raise ValueError("PDF contains no extractable text")
        return text[:max_chars]

    if suffix == ".docx":
        from docx import Document

        document = Document(str(path))
        lines = [paragraph.text for paragraph in document.paragraphs]
        lines.extend(
            " | ".join(cell.text for cell in row.cells)
            for table in document.tables
            for row in table.rows
        )
        text = "\n".join(lines)
        if not text.strip():
            raise ValueError("DOCX contains no extractable text")
        return text[:max_chars]

    raise ValueError(f"unsupported smoke input type: {suffix or '<none>'}")


def _extraction_step_status(output: Any) -> str:
    return (
        "passed"
        if not output.issues and output.accepted_mapped_claim_count > 0
        else "failed"
    )


async def _run_smoke(input_path: Path, thread_id: str, *, skip_external: bool) -> SmokeReport:
    steps: list[SmokeStep] = []
    registry = build_default_tool_registry()
    executor = ToolExecutor(registry)

    if not input_path.exists() or not input_path.is_file():
        steps.append(SmokeStep("input_file", "failed", f"输入文件不存在或不是普通文件: {input_path}"))
        return SmokeReport(status="failed", input_path=str(input_path), thread_id=thread_id, steps=steps)

    try:
        preview = _read_text_preview(input_path)
    except Exception as exc:
        steps.append(
            SmokeStep(
                "input_file",
                "failed",
                str(exc),
                {"name": input_path.name, "bytes": input_path.stat().st_size, "type": type(exc).__name__},
            )
        )
        return SmokeReport(status="failed", input_path=str(input_path), thread_id=thread_id, steps=steps)
    steps.append(
        SmokeStep(
            "input_file",
            "passed",
            "真实输入文件已读取",
            {"name": input_path.name, "bytes": input_path.stat().st_size, "preview_chars": len(preview)},
        )
    )

    descriptor = {
        "id": input_path.stem[:64],
        "name": input_path.name,
        "filename": input_path.name,
        "path": str(input_path),
        "type": "file",
    }
    message = HumanMessage(content=f"<openwebui_files>{json.dumps({'files': [descriptor]}, ensure_ascii=False)}</openwebui_files>")
    attachment = await executor.execute(
        AttachmentInfoTool.name,
        {"messages": [message], "existing_files": []},
        ToolExecutionContext(),
    )
    steps.append(
        SmokeStep(
            "attachment_info",
            "passed" if attachment.result.data.current_files else "failed",
            "附件解析完成",
            {"file_count": len(attachment.result.data.file_list), "parse_errors": attachment.result.data.parse_errors},
        )
    )

    if skip_external:
        steps.append(SmokeStep("material_extraction_v2", "blocked", "按参数跳过外部 embedding 与字段抽取"))
    else:
        try:
            data_dir = Path(__file__).resolve().parents[1] / "output" / "preprocessor" / "data"
            digest = content_hash(preview)
            extraction = await executor.execute(
                StructuredInfoExtractTool.name,
                {
                    "sources": [
                        TextSource(
                            source_id=f"smoke:{digest[:16]}",
                            source_type="uploaded_file",
                            source_ref=str(descriptor["id"]),
                            source_name=input_path.name,
                            content_hash=digest,
                            content=preview,
                        ).model_dump(mode="json")
                    ],
                    "groups": [build_field_groups()[0].model_dump(mode="json")],
                    "data_dir": str(data_dir),
                },
                ToolExecutionContext(runtime=build_default_report_client_provider()),
            )
            output = extraction.result.data
            steps.append(
                SmokeStep(
                    "material_extraction_v2",
                    _extraction_step_status(output),
                    "统一索引与分组字段抽取执行完成",
                    {
                        "corpus_id": output.extraction_corpus_id,
                        "segment_count": output.segment_count,
                        "model_call_count": output.model_call_count,
                        "accepted_mapped_claim_count": output.accepted_mapped_claim_count,
                        "issues": [issue.model_dump() for issue in output.issues],
                    },
                )
            )
        except Exception as exc:
            steps.append(SmokeStep("material_extraction_v2", "failed", str(exc), {"type": type(exc).__name__}))

    image_store = FileSessionStore(Path("/tmp") / f"report-smoke-image-session-{thread_id}")
    await image_store.save(
        image_session_key(thread_id),
        {"var_A_1_images": [{"display_title": "图A.1-1 smoke 图片证据"}]},
    )
    image_read = await executor.execute(
        ImageSessionReadTool.name,
        {"thread_id": thread_id, "picture_vars": ["var_A_1_images"]},
        ToolExecutionContext(session_store=image_store),
    )
    steps.append(
        SmokeStep(
            "image_session_read",
            "passed" if "图A.1-1" in image_read.result.data.context_text else "failed",
            "图片 session 读取完成",
            {"matched_vars": image_read.result.data.matched_vars},
        )
    )

    report_plan = [{"id": "section_5_2", "title": "5.2 smoke"}, {"id": "section_7", "title": "7 smoke"}]
    batches = await executor.execute(
        DependencyContextTool.name,
        {"action": "build_batches", "report_plan": report_plan, "dependency_map": {"section_5_2": [], "section_7": ["section_5_2"]}},
        ToolExecutionContext(),
    )
    steps.append(SmokeStep("writer_batches", "passed", "Writer 批次构造完成", {"batches": batches.result.data.batches}))

    artifact = await executor.execute(
        WriterArtifactStoreTool.name,
        {"action": "init", "thread_id": thread_id, "output_dir": str(Path("/tmp") / "report-smoke-writer"), "force_clear": True},
        ToolExecutionContext(),
    )
    score = await executor.execute(
        ScoreSummaryTool.name,
        {
            "chapter_id": "section_7",
            "all_data": {
                "section_5_2": {"var_5_2_table_1": {"v5": 88}},
                "section_6": {"var_6_content_1": {"v1": 0, "v2": 0, "v3": 0}},
            },
            "state_info": {"委托单位": "smoke 委托方", "系统名称": "smoke 系统"},
        },
        ToolExecutionContext(),
    )
    await executor.execute(
        WriterArtifactStoreTool.name,
        {"action": "save", "path": artifact.result.data.path, "payload": {"section_7": score.result.data.payload}},
        ToolExecutionContext(),
    )
    loaded = await executor.execute(
        WriterArtifactStoreTool.name,
        {"action": "load", "path": artifact.result.data.path},
        ToolExecutionContext(),
    )
    steps.append(
        SmokeStep(
            "writer_artifact_score",
            "passed" if "section_7" in loaded.result.data.payload else "failed",
            "Writer 确定性产物读写与分值汇总完成",
            {"path": artifact.result.data.path},
        )
    )

    snapshot = build_snapshot(str(input_path.parent), metrics_extractor=lambda _: f"smoke 输入：{input_path.name}")
    summaries = clamp_summaries({"section_0": "摘要" * 1000})
    ctx_buffer = build_ctx_buffer(
        {"snapshot": snapshot, "summaries": summaries, "ctx_artifacts": {}},
        {"chapter_id": "section_7", "prompt": "基于 smoke 数据生成结论"},
        prev_chapter_id="section_0",
    )
    steps.append(
        SmokeStep(
            "context_engineering",
            "passed" if len(ctx_buffer) <= 9000 and len(next(iter(summaries.values()))) <= 500 else "failed",
            "snapshot / summaries / ctx_buffer 预算链路完成",
            {"ctx_buffer_chars": len(ctx_buffer), "summary_chars": len(next(iter(summaries.values())))},
        )
    )

    plan = REPORT_STRUCTURE
    steps.append(SmokeStep("planner_plan", "passed" if plan else "failed", "默认报告计划可加载", {"chapter_count": len(plan)}))

    return SmokeReport(
        status=_status_from_steps(steps),
        input_path=str(input_path),
        thread_id=thread_id,
        steps=steps,
    )


def main() -> int:
    parser = argparse.ArgumentParser(description="Run orchestrator real-input smoke checks.")
    parser.add_argument("--input-path", default="word/1689639379401088.pdf")
    parser.add_argument("--thread-id", default="report_smoke_real_input")
    parser.add_argument("--skip-external", action="store_true", help="Skip external DashScope/Milvus embedding.")
    parser.add_argument("--output-json", default="")
    args = parser.parse_args()

    report = asyncio.run(_run_smoke(Path(args.input_path).expanduser().resolve(), args.thread_id, skip_external=args.skip_external))
    payload = asdict(report)
    rendered = json.dumps(payload, ensure_ascii=False, indent=2)
    print(rendered)
    if args.output_json:
        Path(args.output_json).write_text(rendered, encoding="utf-8")
    return 0 if report.status == "passed" else 2


if __name__ == "__main__":
    raise SystemExit(main())
