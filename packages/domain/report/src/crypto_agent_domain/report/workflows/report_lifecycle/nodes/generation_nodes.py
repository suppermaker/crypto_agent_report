from __future__ import annotations

import re
from typing import Any

from langchain_core.messages import AIMessage
from langchain_core.runnables import RunnableConfig

from crypto_agent_domain.report.tools import build_default_report_client_provider

from ..context import ReportState
from ..runtime_config import _configurable, _lifecycle_runtime_config, _writer_max_concurrency
from ..services import (
    ChapterWritingInput,
    ChapterWritingService,
    DataCollectionService,
    ReportAuditingInput,
    ReportAuditingService,
    ReportPlanningInput,
    ReportPlanningService,
    ReportRenderingInput,
    ReportRenderingService,
)
from .base import (
    _emit_content,
    _emit_thinking_end,
    _emit_thinking_start,
    _fail_lifecycle_stage,
    _last_user_text,
    _session_from_state,
)
from .material_nodes import _data_collection_input

DOCX_PATH_PATTERN = re.compile(r"(?P<path>(?:[~./]|[A-Za-z0-9_\-\u4e00-\u9fff])[^\s，,；;。\n\r]*?\.docx)")

def _extract_docx_path_from_text(text: str) -> str | None:
    """从用户消息中提取显式 docx 模板路径。"""
    for match in DOCX_PATH_PATTERN.finditer(str(text or "")):
        path = match.group("path").strip().strip("`'\"")
        marker_indexes = [
            index
            for marker in ("packages/", "/home/", "/tmp/", "./", "../", "~/")
            if (index := path.find(marker)) >= 0
        ]
        if marker_indexes:
            path = path[min(marker_indexes) :]
        if path:
            return path
    return None


def _template_path_from_state_or_config(state: ReportState | dict[str, Any], cfg: dict[str, Any]) -> str | None:
    explicit = cfg.get("template_path") or state.get("template_file")
    if explicit:
        return str(explicit)
    return _extract_docx_path_from_text(_last_user_text(state.get("messages")))


def _chapter_generation_mode(state: ReportState | dict[str, Any], cfg: dict[str, Any]) -> str:
    explicit_mode = cfg.get("generation_mode") or state.get("generation_mode")
    if explicit_mode:
        return str(explicit_mode)
    if cfg.get("chapter_ids") or state.get("chapter_ids"):
        return "deterministic_only"
    return "with_llm"


async def missing_generation_context_node(state: ReportState, config: RunnableConfig) -> dict[str, Any]:
    _ = state
    message = "报告生成未开始：尚未找到已提取或已确认的报告数据。请先上传材料并完成信息提取。"
    await _emit_content(message, config)
    return {"lifecycle_status": "failed", "messages": [AIMessage(content=message)]}


async def prepare_generation_context_node(state: ReportState, config: RunnableConfig) -> dict[str, Any]:
    session = _session_from_state(state)
    cfg = _configurable(_lifecycle_runtime_config(state, config))
    await _emit_thinking_start(config)
    await _emit_content("正在读取已确认的报告数据...\n", config)
    result = await DataCollectionService().load_for_generation(session, _data_collection_input(state, cfg))
    if result.status != "succeeded":
        initial_generated_data = dict(state.get("initial_generated_data") or cfg.get("initial_generated_data") or {})
        if initial_generated_data:
            await _emit_content("使用请求中提供的初始报告数据继续生成。\n", config)
            return {
                "service_result": result,
                "key_info_chapter": dict(state.get("key_info_chapter") or cfg.get("key_info_chapter") or {}),
                "key_info": dict(state.get("key_info") or cfg.get("key_info") or {}),
                "core_info": dict(state.get("core_info") or cfg.get("core_info") or {}),
                "system_key_info_chapter2": dict(
                    state.get("system_key_info_chapter2") or cfg.get("system_key_info_chapter2") or {}
                ),
                "assessment_object_registry": dict(
                    state.get("assessment_object_registry") or cfg.get("assessment_object_registry") or {}
                ),
                "material_corpus_id": state.get("material_corpus_id") or cfg.get("material_corpus_id"),
                "material_evidence_ids": list(
                    state.get("material_evidence_ids") or cfg.get("material_evidence_ids") or []
                ),
                "collection_source": "initial_generated_data",
                "process_logs_fold_open": True,
            }
        await _emit_thinking_end(config)
        message = "报告生成未开始：尚未找到已提取或已确认的报告数据。请先提供材料完成信息提取。"
        await _emit_content(message, config)
        return {
            "service_result": result,
            "lifecycle_status": "failed",
            "process_logs_fold_open": False,
            "messages": [AIMessage(content=message)],
        }
    data = dict(result.data)
    source = data.get("collection_source") or "unknown"
    await _emit_content(f"已读取报告数据，来源：{source}。\n", config)
    return {
        "service_result": result,
        "key_info_chapter": data.get("key_info_chapter", {}),
        "key_info": data.get("key_info", {}),
        "core_info": data.get("core_info", {}),
        "system_key_info_chapter2": data.get("system_key_info_chapter2", {}),
        "assessment_object_registry": data.get("assessment_object_registry", {}),
        "material_corpus_id": data.get("material_corpus_id"),
        "material_evidence_ids": data.get("material_evidence_ids", []),
        "collection_source": data.get("collection_source"),
        "collection_url": data.get("collection_url"),
        "process_logs_fold_open": True,
    }


async def plan_report_node(state: ReportState, config: RunnableConfig) -> dict[str, Any]:
    cfg = _configurable(_lifecycle_runtime_config(state, config))
    chapter_ids = cfg.get("chapter_ids") or state.get("chapter_ids")
    await _emit_content("正在生成报告章节计划...\n", config)
    result = ReportPlanningService().load_plan(
        ReportPlanningInput(chapter_ids=list(chapter_ids) if chapter_ids else None)
    )
    if result.status != "succeeded":
        return await _fail_lifecycle_stage(
            stage_label="报告章节计划生成",
            result=result,
            config=config,
            close_process_logs=bool(state.get("process_logs_fold_open")),
        )
    await _emit_content(f"已生成报告章节计划，共 {len(result.data['report_plan'])} 个章节。\n", config)
    return {
        "service_result": result,
        "report_plan": result.data["report_plan"],
        "chapter_specs": result.data["chapter_specs"],
        "dependency_map": result.data["dependency_map"],
        "process_logs_fold_open": True,
    }


async def write_chapters_node(state: ReportState, config: RunnableConfig) -> dict[str, Any]:
    session = _session_from_state(state)
    cfg = _configurable(_lifecycle_runtime_config(state, config))
    generation_mode = _chapter_generation_mode(state, cfg)

    async def progress(message: str) -> None:
        await _emit_content(f"{message}\n", config)

    writer_llm = cfg.get("writer_llm")
    if generation_mode == "with_llm" and writer_llm is None:
        writer_llm = build_default_report_client_provider().build_writer_llm()
    await _emit_content("开始生成报告正文...\n", config)
    result = await ChapterWritingService().write(
        session,
        ChapterWritingInput(
            report_plan=list(state.get("report_plan") or []),
            dependency_map=dict(state.get("dependency_map") or {}),
            context_state=dict(state),
            initial_generated_data=dict(state.get("initial_generated_data") or cfg.get("initial_generated_data") or {}),
            writer_output_dir=cfg.get("writer_output_dir") or state.get("writer_output_dir"),
            generation_mode=generation_mode,
            max_concurrency=_writer_max_concurrency(state, cfg),
            writer_llm=writer_llm,
            session_store=cfg.get("image_session_store"),
            retrieval_runtime=cfg.get("retrieval_runtime"),
            progress_callback=progress,
        ),
    )
    if result.status != "succeeded":
        return await _fail_lifecycle_stage(
            stage_label="报告正文生成",
            result=result,
            config=config,
            close_process_logs=bool(state.get("process_logs_fold_open")),
        )
    await _emit_content(
        f"报告正文生成完成，已写入 {len(result.data['written_chapter_ids'])} 个章节。\n",
        config,
    )
    return {
        "service_result": result,
        "generated_data_path": result.data["generated_data_path"],
        "generated_content": result.data["generated_data"],
        "writer_batches": result.data["writer_batches"],
        "section_evidence_map": result.data.get("section_evidence_map", {}),
        "retrieval_manifest_path": result.data.get("retrieval_manifest_path"),
        "chapter_evidence_bundles": result.data.get("chapter_evidence_bundles", {}),
        "evidence_quality_reports": result.data.get("evidence_quality_reports", {}),
        "process_logs_fold_open": True,
    }


async def render_report_node(state: ReportState, config: RunnableConfig) -> dict[str, Any]:
    cfg = _configurable(_lifecycle_runtime_config(state, config))
    await _emit_content("\n内部处理逻辑已完成，准备渲染报告...\n", config)
    result = ReportRenderingService().render(
        ReportRenderingInput(
            generated_data_path=str(state.get("generated_data_path")),
            generated_data_roots=list(cfg.get("generated_data_roots") or []),
            template_path=_template_path_from_state_or_config(state, cfg),
            template_roots=list(cfg.get("template_roots") or []),
            output_dir=cfg.get("render_output_dir") or state.get("render_output_dir"),
            output_root=cfg.get("render_output_root") or state.get("render_output_root"),
            render_context=dict(cfg.get("render_context") or state.get("render_context") or {}),
        )
    )
    if result.status != "succeeded":
        return await _fail_lifecycle_stage(
            stage_label="报告模板渲染",
            result=result,
            config=config,
            close_process_logs=bool(state.get("process_logs_fold_open")),
        )
    await _emit_content("报告模板渲染完成。\n", config)
    return {
        "service_result": result,
        "report_draft_path": result.data["report_draft_path"],
        "process_logs_fold_open": True,
    }


async def audit_report_node(state: ReportState, config: RunnableConfig) -> dict[str, Any]:
    cfg = _configurable(_lifecycle_runtime_config(state, config))
    await _emit_content("正在审核报告完整性与一致性...\n", config)
    result = ReportAuditingService().audit(
        ReportAuditingInput(
            report_draft_path=str(state.get("report_draft_path")),
            report_draft_roots=list(cfg.get("report_draft_roots") or cfg.get("render_output_roots") or []),
            key_info={
                **dict(state.get("key_info") or cfg.get("key_info") or {}),
                **dict(state.get("generated_content") or {}),
            },
        )
    )
    if result.status != "succeeded":
        return await _fail_lifecycle_stage(
            stage_label="报告审核",
            result=result,
            config=config,
            close_process_logs=bool(state.get("process_logs_fold_open")),
        )
    await _emit_content("报告审核完成。\n", config)
    if state.get("process_logs_fold_open"):
        await _emit_thinking_end(config)
    return {
        "service_result": result,
        "audit_result": result.data["audit_result"],
        "final_report_path": state.get("report_draft_path"),
        "process_logs_fold_open": False,
    }
