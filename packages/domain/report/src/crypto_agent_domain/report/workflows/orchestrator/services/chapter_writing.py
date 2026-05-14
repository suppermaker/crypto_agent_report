from __future__ import annotations

import asyncio
import inspect
import json
import logging
from typing import Any, Literal

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.utils.json import parse_json_markdown
from pydantic import BaseModel, ConfigDict, Field

from crypto_agent_domain.report.tools import (
    DependencyContextTool,
    ImageSessionReadTool,
    ScoreSummaryTool,
    ToolExecutionContext,
    ToolExecutor,
    WriterArtifactStoreTool,
    build_default_tool_registry,
)
from crypto_agent_domain.report.tools.runtime import retry_model_request
from crypto_agent_domain.report.tools.report_tools.report_prompt_loader import load_prompt
from crypto_agent_domain.report.tools.report_tools.score_summary_tool.writer_algorithms import (
    normalize_appendix_scores,
    post_process_overall_layer,
    post_process_section_6,
)

from ..lifecycle import ErrorCode, QualityGateResult, ReportSession, ServiceResult
from ..lifecycle.errors import sanitize_error_details
from .planning import ReportPlanningInput, ReportPlanningService, require_chapter_schema, slice_chapter_key_info


STRICT_JSON_SUFFIX = (
    "\n\n【重要指令】\n"
    "1. 请直接输出 JSON 字符串，不要包含 Markdown 标记。\n"
    "2. 不要输出解释、分析或思考过程。\n"
    "3. 确保 JSON 格式合法。"
)

DETERMINISTIC_CHAPTER_IDS = {
    "system_info_table",
    "section_5_2",
    "section_3_1_3",
    "section_7",
    "front_overall_3_1",
    "front_overall_3_10",
}
FRONTEND_MILESTONE_CONFIG = {
    "appendix_a_8": "附录 A 测评结果记录生成完毕",
    "section_4_2_4_2": "第四章 单元测评生成完毕",
    "section_5_2": "第五章 整体测评生成完毕",
    "section_6": "第六章 风险分析生成完毕",
    "section_7": "第七章 评估结论生成完毕",
    "section_1_4": "第一章 测评项目概述生成完毕",
    "section_2_7": "第二章 被测系统情况生成完毕",
    "section_3_3_2_1": "第三章 测评范围与方法生成完毕",
    "front_suggestions_4_8": "报告摘要与整改建议生成完毕",
}
LOGGER = logging.getLogger("crypto_agent.report.writer")
LOGGER.setLevel(logging.INFO)


class ChapterWritingError(RuntimeError):
    def __init__(
        self,
        section_id: str,
        message: str,
        *,
        chapter_title: str | None = None,
        prompt_name: str | None = None,
    ) -> None:
        super().__init__(message)
        self.section_id = section_id
        self.chapter_title = chapter_title
        self.prompt_name = prompt_name


class ChapterWritingInput(BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True)

    report_plan: list[dict[str, str]] | None = None
    dependency_map: dict[str, list[str]] | None = None
    context_state: dict[str, Any] = Field(default_factory=dict)
    initial_generated_data: dict[str, Any] = Field(default_factory=dict)
    generated_data_path: str | None = None
    writer_output_dir: str | None = None
    force_clear: bool = True
    generation_mode: Literal["deterministic_only", "with_llm"] = "deterministic_only"
    max_concurrency: int = Field(default=4, ge=1)
    writer_llm: Any = Field(default=None, exclude=True)
    session_store: Any = Field(default=None, exclude=True)
    progress_callback: Any = Field(default=None, exclude=True)


class ChapterWritingResult(BaseModel):
    report_plan: list[dict[str, str]]
    writer_batches: list[list[str]]
    generated_data_path: str
    generated_data: dict[str, Any]
    written_chapter_ids: list[str] = Field(default_factory=list)
    skipped_chapter_ids: list[str] = Field(default_factory=list)
    blocked_chapter_ids: list[str] = Field(default_factory=list)
    failed_chapters: list[dict[str, Any]] = Field(default_factory=list)


class ChapterWritingService:
    def __init__(
        self,
        *,
        tool_executor: ToolExecutor | None = None,
        planning_service: ReportPlanningService | None = None,
    ) -> None:
        self.tool_executor = tool_executor or ToolExecutor(build_default_tool_registry())
        self.planning_service = planning_service or ReportPlanningService()

    async def write(
        self,
        session: ReportSession,
        payload: ChapterWritingInput,
    ) -> ServiceResult:
        try:
            return await self._write(session, payload)
        except Exception as exc:
            LOGGER.exception("[report_writer] chapter writing failed before service result was built")
            error_payload: dict[str, str] = {"error_class": type(exc).__name__}
            section_id = getattr(exc, "section_id", None)
            if isinstance(section_id, str) and section_id:
                error_payload["section_id"] = section_id
            return ServiceResult(
                status="failed",
                gate_results=[
                    QualityGateResult(
                        gate="writing",
                        passed=False,
                        message="chapter writing failed",
                        error_code=ErrorCode.TOOL_EXECUTION_FAILED,
                        error_details=sanitize_error_details(error_payload),
                    )
                ],
                error_code=ErrorCode.TOOL_EXECUTION_FAILED,
                error_details=sanitize_error_details(error_payload),
                message="chapter writing failed",
            )

    async def _write(
        self,
        session: ReportSession,
        payload: ChapterWritingInput,
    ) -> ServiceResult:
        plan_result = self._resolve_plan(payload)
        if plan_result.status != "succeeded":
            return plan_result

        report_plan = plan_result.data["report_plan"]
        chapter_titles = {item["id"]: item["title"] for item in report_plan}
        await _notify(payload.progress_callback, f"已加载报告章节计划，共 {len(report_plan)} 个章节。")
        dependency_map = payload.dependency_map or plan_result.data["dependency_map"]
        context = ToolExecutionContext(
            thread_id=session.thread_id,
            user_id=session.owner_user_id,
            state=payload.context_state,
            session_store=payload.session_store,
        )
        batches_result = await self.tool_executor.execute(
            DependencyContextTool.name,
            {
                "action": "build_batches",
                "report_plan": report_plan,
                "dependency_map": dependency_map,
            },
            context,
        )
        writer_batches = batches_result.result.data.batches
        await _notify(payload.progress_callback, f"已计算章节依赖批次，共 {len(writer_batches)} 批。")
        await _notify(payload.progress_callback, "正在初始化报告写作产物...")
        generated_data_path, generated_data = await self._initialize_artifact(session, payload, context)
        await _notify(payload.progress_callback, f"报告写作产物已初始化：{generated_data_path}")

        written_ids: list[str] = []
        skipped_ids: list[str] = []
        blocked_ids: list[str] = []
        failed_chapter_ids: set[str] = set()
        failed_chapters_all: list[dict[str, Any]] = []
        dependency_context_cache: dict[tuple[str, ...], str] = {}
        semaphore = asyncio.Semaphore(payload.max_concurrency)

        total_batches = len(writer_batches)
        for batch_index, batch in enumerate(writer_batches, start=1):
            batch_titles = "、".join(chapter_titles.get(chapter_id, chapter_id) for chapter_id in batch)
            await _notify(payload.progress_callback, f"第 {batch_index}/{total_batches} 批章节明细：{batch_titles}")
            await _notify(
                payload.progress_callback,
                f"正在生成报告正文：第 {batch_index}/{total_batches} 批章节...",
                frontend=True,
            )
            executable_batch: list[str] = []
            for chapter_id in batch:
                blocked_dependencies = sorted(
                    dep_id
                    for dep_id in _chapter_dependencies(chapter_id, dependency_map)
                    if dep_id in failed_chapter_ids
                )
                if blocked_dependencies:
                    blocked_ids.append(chapter_id)
                    failed_chapter_ids.add(chapter_id)
                    detail = {
                        "section_id": chapter_id,
                        "chapter_title": chapter_titles.get(chapter_id, chapter_id),
                        "error_class": "DependencyBlocked",
                        "message": f"dependency chapters failed: {', '.join(blocked_dependencies)}",
                        "blocked_dependencies": blocked_dependencies,
                    }
                    failed_chapters_all.append(detail)
                    await _notify(
                        payload.progress_callback,
                        f"章节因依赖失败未生成：{chapter_titles.get(chapter_id, chapter_id)}",
                    )
                    continue
                executable_batch.append(chapter_id)

            results = await asyncio.gather(
                *[
                    self._write_one_chapter(
                        chapter_id=chapter_id,
                        session=session,
                        state=payload.context_state,
                        all_data=generated_data,
                        generation_mode=payload.generation_mode,
                        writer_llm=payload.writer_llm,
                        dependency_context_cache=dependency_context_cache,
                        semaphore=semaphore,
                        tool_context=context,
                        chapter_title=chapter_titles.get(chapter_id, chapter_id),
                        progress_callback=payload.progress_callback,
                    )
                    for chapter_id in executable_batch
                ],
                return_exceptions=True,
            )
            batch_changed = False
            failed_chapters: list[dict[str, Any]] = []
            for item in results:
                if isinstance(item, BaseException):
                    detail = _chapter_failure_detail(item, chapter_titles)
                    failed_chapters.append(detail)
                    failed_chapters_all.append(detail)
                    if detail.get("section_id"):
                        failed_chapter_ids.add(str(detail["section_id"]))
                    LOGGER.error(
                        "[report_writer] chapter failed: %s",
                        detail,
                        exc_info=(type(item), item, item.__traceback__),
                    )
                    continue
                chapter_id, chapter_payload, skipped = item
                if skipped:
                    skipped_ids.append(chapter_id)
                    await _notify(payload.progress_callback, f"跳过章节：{chapter_titles.get(chapter_id, chapter_id)}")
                    continue
                generated_data[chapter_id] = chapter_payload
                written_ids.append(chapter_id)
                batch_changed = True
                milestone = FRONTEND_MILESTONE_CONFIG.get(chapter_id)
                if milestone:
                    await _notify(payload.progress_callback, milestone, frontend=True)
            if batch_changed:
                await self.tool_executor.execute(
                    WriterArtifactStoreTool.name,
                    {"action": "save", "path": generated_data_path, "payload": generated_data},
                    context,
                )
            await _notify(payload.progress_callback, f"第 {batch_index}/{total_batches} 批章节处理完成。")
            await _notify(
                payload.progress_callback,
                f"第 {batch_index}/{total_batches} 批章节生成完成，累计完成 {len(written_ids)} 个章节。",
                frontend=True,
            )
            if failed_chapters:
                await _notify(
                    payload.progress_callback,
                    f"第 {batch_index}/{total_batches} 批有 {len(failed_chapters)} 个章节失败，已保存已完成章节，将继续生成不依赖失败章节的后续章节。",
                    frontend=True,
                )

        if failed_chapters_all:
            first_failure = failed_chapters_all[0]
            safe_error_details = sanitize_error_details(
                {
                    "error_class": str(first_failure.get("error_class") or "ChapterWritingError"),
                    "section_id": str(first_failure.get("section_id") or ""),
                    "resource_ref": generated_data_path,
                }
            )
            await _notify(
                payload.progress_callback,
                (
                    f"报告正文生成完成但存在失败章节：成功 {len(written_ids)} 个，"
                    f"失败 {len(failed_chapters_all)} 个，依赖阻塞 {len(blocked_ids)} 个。"
                ),
                frontend=True,
            )
            result = ChapterWritingResult(
                report_plan=report_plan,
                writer_batches=writer_batches,
                generated_data_path=generated_data_path,
                generated_data=generated_data,
                written_chapter_ids=written_ids,
                skipped_chapter_ids=skipped_ids,
                blocked_chapter_ids=blocked_ids,
                failed_chapters=failed_chapters_all,
            )
            return ServiceResult(
                status="failed",
                gate_results=[
                    QualityGateResult(
                        gate="writing",
                        passed=False,
                        message="chapter writing failed",
                        error_code=ErrorCode.TOOL_EXECUTION_FAILED,
                        error_details=safe_error_details,
                    )
                ],
                error_code=ErrorCode.TOOL_EXECUTION_FAILED,
                error_details=safe_error_details,
                message="chapter writing failed",
                data=result.model_dump(mode="json"),
            )

        result = ChapterWritingResult(
            report_plan=report_plan,
            writer_batches=writer_batches,
            generated_data_path=generated_data_path,
            generated_data=generated_data,
            written_chapter_ids=written_ids,
            skipped_chapter_ids=skipped_ids,
            blocked_chapter_ids=blocked_ids,
        )
        return ServiceResult(status="succeeded", data=result.model_dump(mode="json"))

    def _resolve_plan(self, payload: ChapterWritingInput) -> ServiceResult:
        if payload.report_plan is not None:
            return self.planning_service.load_plan(
                ReportPlanningInput(chapter_ids=[item["id"] for item in payload.report_plan])
            )
        return self.planning_service.load_plan()

    async def _initialize_artifact(
        self,
        session: ReportSession,
        payload: ChapterWritingInput,
        context: ToolExecutionContext,
    ) -> tuple[str, dict[str, Any]]:
        if payload.generated_data_path:
            load_result = await self.tool_executor.execute(
                WriterArtifactStoreTool.name,
                {"action": "load", "path": payload.generated_data_path},
                context,
            )
            generated_data_path = load_result.result.data.path
            generated_data = dict(load_result.result.data.payload)
        else:
            init_result = await self.tool_executor.execute(
                WriterArtifactStoreTool.name,
                {
                    "action": "init",
                    "thread_id": session.thread_id,
                    "output_dir": payload.writer_output_dir,
                    "force_clear": payload.force_clear,
                },
                context,
            )
            generated_data_path = init_result.result.data.path
            generated_data = dict(init_result.result.data.payload)

        if payload.initial_generated_data:
            generated_data.update(payload.initial_generated_data)
            await self.tool_executor.execute(
                WriterArtifactStoreTool.name,
                {"action": "save", "path": generated_data_path, "payload": generated_data},
                context,
            )
        return generated_data_path, generated_data

    async def _write_one_chapter(
        self,
        *,
        chapter_id: str,
        session: ReportSession,
        state: dict[str, Any],
        all_data: dict[str, Any],
        generation_mode: Literal["deterministic_only", "with_llm"],
        writer_llm: Any,
        dependency_context_cache: dict[tuple[str, ...], str],
        semaphore: asyncio.Semaphore,
        tool_context: ToolExecutionContext,
        chapter_title: str,
        progress_callback: Any,
    ) -> tuple[str, dict[str, Any], bool]:
        async with semaphore:
            await _notify(progress_callback, f"正在生成章节：{chapter_title}")
            if chapter_id in DETERMINISTIC_CHAPTER_IDS:
                result = await self._calculate_deterministic_chapter(chapter_id, state, all_data, tool_context)
                await _notify(progress_callback, f"已完成章节：{chapter_title}")
                return chapter_id, result, False
            if generation_mode == "deterministic_only":
                await _notify(progress_callback, f"章节无需模型生成：{chapter_title}")
                return chapter_id, {}, True
            if writer_llm is None:
                raise ValueError("writer_llm is required when generation_mode='with_llm'.")
            result = await self._generate_llm_chapter(
                chapter_id=chapter_id,
                session=session,
                state=state,
                all_data=all_data,
                writer_llm=writer_llm,
                dependency_context_cache=dependency_context_cache,
                tool_context=tool_context,
                chapter_title=chapter_title,
                progress_callback=progress_callback,
            )
            await _notify(progress_callback, f"已完成章节：{chapter_title}")
            return chapter_id, result, False

    async def _calculate_deterministic_chapter(
        self,
        chapter_id: str,
        state: dict[str, Any],
        all_data: dict[str, Any],
        tool_context: ToolExecutionContext,
    ) -> dict[str, Any]:
        state_info = slice_chapter_key_info(state, chapter_id)
        if chapter_id == "system_info_table" and not _has_present_value(state_info):
            state_info = _system_info_source_from_state(state)
        result = await self.tool_executor.execute(
            ScoreSummaryTool.name,
            {"chapter_id": chapter_id, "all_data": all_data, "state_info": state_info},
            tool_context,
        )
        return result.result.data.payload

    async def _generate_llm_chapter(
        self,
        *,
        chapter_id: str,
        session: ReportSession,
        state: dict[str, Any],
        all_data: dict[str, Any],
        writer_llm: Any,
        dependency_context_cache: dict[tuple[str, ...], str],
        tool_context: ToolExecutionContext,
        chapter_title: str,
        progress_callback: Any,
    ) -> dict[str, Any]:
        schema = require_chapter_schema(chapter_id)
        if not schema.prompts:
            return {}

        context_text = await self._build_llm_context(
            chapter_id=chapter_id,
            session=session,
            state=state,
            all_data=all_data,
            dependency_context_cache=dependency_context_cache,
            tool_context=tool_context,
        )
        chapter_payload: dict[str, Any] = {}
        for prompt_name in schema.prompts:
            await _notify(progress_callback, f"正在调用模型生成章节“{chapter_title}”：{prompt_name}")
            messages = [
                SystemMessage(content=load_prompt(prompt_name) + STRICT_JSON_SUFFIX),
                HumanMessage(content=context_text),
            ]

            async def on_retry(attempt: int, exc: BaseException, delay: float) -> None:
                await _notify(
                    progress_callback,
                    (
                        f"章节“{chapter_title}”模型请求暂未返回，等待 {delay:g} 秒后重试"
                        f"（第 {attempt} 次失败，{exc.__class__.__name__}）：{prompt_name}"
                    ),
                    frontend=True,
                )

            response = await retry_model_request(
                lambda: writer_llm.ainvoke(messages, config={"callbacks": []}),
                operation_name=f"chapter_writer:{chapter_id}:{prompt_name}",
                logger=LOGGER,
                on_retry=on_retry,
            )
            try:
                parsed = parse_json_markdown(str(response.content).strip())
            except Exception as exc:
                raise ChapterWritingError(
                    chapter_id,
                    "writer response must be valid JSON.",
                    chapter_title=chapter_title,
                    prompt_name=prompt_name,
                ) from exc
            if not isinstance(parsed, dict):
                raise ChapterWritingError(
                    chapter_id,
                    "writer response must be a JSON object.",
                    chapter_title=chapter_title,
                    prompt_name=prompt_name,
                )
            chapter_payload.update(parsed)
            chapter_payload = _post_process_chapter_payload(chapter_id, chapter_payload, all_data)
        return chapter_payload

    async def _build_llm_context(
        self,
        *,
        chapter_id: str,
        session: ReportSession,
        state: dict[str, Any],
        all_data: dict[str, Any],
        dependency_context_cache: dict[tuple[str, ...], str],
        tool_context: ToolExecutionContext,
    ) -> str:
        schema = require_chapter_schema(chapter_id)
        sliced_info = slice_chapter_key_info(state, chapter_id)
        context_parts = [f"【基本信息】\n{json.dumps(sliced_info, ensure_ascii=False)}\n"]

        if schema.dep_chapters:
            cache_key = tuple(schema.dep_chapters)
            dependency_text = dependency_context_cache.get(cache_key)
            if dependency_text is None:
                dependency_result = await self.tool_executor.execute(
                    DependencyContextTool.name,
                    {
                        "action": "format_context",
                        "generated_data": all_data,
                        "dependency_ids": list(schema.dep_chapters),
                    },
                    tool_context,
                )
                dependency_text = dependency_result.result.data.context_text
                dependency_context_cache[cache_key] = dependency_text
            if dependency_text:
                context_parts.append(dependency_text)

        if schema.dep_pictures:
            picture_result = await self.tool_executor.execute(
                ImageSessionReadTool.name,
                {"thread_id": session.thread_id, "picture_vars": list(schema.dep_pictures)},
                tool_context,
            )
            picture_context = picture_result.result.data.context_text
            if picture_context:
                context_parts.append("\n【图片证据说明】\n" + picture_context + "\n")
        return "".join(context_parts)


def _chapter_failure_detail(exc: BaseException, chapter_titles: dict[str, str]) -> dict[str, Any]:
    section_id = str(getattr(exc, "section_id", "") or "")
    chapter_title = str(getattr(exc, "chapter_title", "") or chapter_titles.get(section_id, section_id) or "")
    detail: dict[str, Any] = {
        "section_id": section_id,
        "chapter_title": chapter_title,
        "error_class": type(exc).__name__,
        "message": str(exc),
    }
    prompt_name = getattr(exc, "prompt_name", None)
    if isinstance(prompt_name, str) and prompt_name:
        detail["prompt_name"] = prompt_name
    return detail


def _chapter_dependencies(chapter_id: str, dependency_map: dict[str, list[str]]) -> list[str]:
    dep_chapters = dependency_map.get(chapter_id)
    if dep_chapters is None:
        dep_chapters = list(getattr(require_chapter_schema(chapter_id), "dep_chapters", []) or [])
    return [str(dep_id) for dep_id in dep_chapters]


def _post_process_chapter_payload(
    chapter_id: str,
    chapter_payload: dict[str, Any],
    all_data: dict[str, Any],
) -> dict[str, Any]:
    if chapter_id.startswith("appendix_a_"):
        return normalize_appendix_scores(
            chapter_id=chapter_id,
            chapter_payload=chapter_payload,
            generated_data=all_data,
        )
    if chapter_id == "section_6":
        return post_process_section_6(chapter_payload)
    if chapter_id.startswith("front_overall_3_"):
        return post_process_overall_layer(chapter_id, chapter_payload, all_data)
    return chapter_payload


def _system_info_source_from_state(state: dict[str, Any]) -> dict[str, Any]:
    core_info = state.get("core_info")
    if isinstance(core_info, dict) and _has_present_value(core_info):
        return dict(core_info)

    key_info = state.get("key_info")
    if isinstance(key_info, dict) and _has_present_value(key_info):
        return _core_info_from_key_info(key_info)

    key_info_chapter = state.get("key_info_chapter")
    if isinstance(key_info_chapter, dict):
        system_info = key_info_chapter.get("system_info_table")
        if isinstance(system_info, dict) and _has_present_value(system_info):
            return dict(system_info)
    return {}


def _core_info_from_key_info(key_info: dict[str, Any]) -> dict[str, Any]:
    core_info: dict[str, Any] = {}
    for key, value in key_info.items():
        normalized_key = str(key)
        if normalized_key.startswith("核心信息表-"):
            normalized_key = normalized_key.removeprefix("核心信息表-")
        core_info[normalized_key] = value
    return core_info


def _has_present_value(payload: dict[str, Any]) -> bool:
    for value in payload.values():
        if isinstance(value, dict):
            if _has_present_value(value):
                return True
            continue
        if value is None:
            continue
        if isinstance(value, str) and not value.strip():
            continue
        if isinstance(value, (list, tuple, set)) and not value:
            continue
        return True
    return False


async def _notify(progress_callback: Any, message: str, *, frontend: bool = False) -> None:
    LOGGER.info("[report_writer] %s", message)
    if progress_callback is None or not frontend:
        return
    result = progress_callback(message)
    if inspect.isawaitable(result):
        await result
