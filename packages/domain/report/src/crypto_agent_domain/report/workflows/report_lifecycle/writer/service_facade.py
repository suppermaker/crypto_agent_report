from __future__ import annotations

import logging
import json
from pathlib import Path
from typing import Any

from crypto_agent_domain.report.tools import DependencyContextTool, ToolExecutionContext, ToolExecutor, build_writer_tool_registry
from crypto_agent_domain.report.domain.score_summary.algorithms import (
    normalize_appendix_scores,
    post_process_overall_layer,
    post_process_section_6,
)
from crypto_agent_domain.report.domain.score_summary.section_6_risk import assemble_section_6_from_texts
from crypto_agent_domain.report.domain.assessment_objects.validation import (
    AssessmentObjectConsistencyError,
    validate_assessment_object_consistency,
)
from crypto_agent_domain.report.integrations.usage import ModelUsageBudget
from crypto_agent_domain.report.domain.report_retrieval import (
    ChapterEvidenceBundle,
    build_chapter_evidence_quality_report,
)

from ..lifecycle import ErrorCode, QualityGateResult, ReportSession, ServiceResult
from ..lifecycle.errors import sanitize_error_details
from ..services.planning import ReportPlanningInput, ReportPlanningService, require_chapter_schema, slice_chapter_key_info
from .artifact_repository import WriterArtifactRepository
from .context_builder import WriterContextBuilder
from .deterministic import DeterministicChapterWriter
from .errors import ChapterWritingError
from .evidence_prefetch import WriterEvidencePrefetcher
from .llm_generator import LLMChapterGenerator
from .progress import milestone_for, notify
from .scheduler import WriterScheduler

LOGGER = logging.getLogger("crypto_agent.report.writer")
LOGGER.setLevel(logging.INFO)


class ChapterWritingServiceFacade:
    def __init__(
        self,
        *,
        result_model: type[Any],
        tool_executor: ToolExecutor | None = None,
        planning_service: ReportPlanningService | None = None,
    ) -> None:
        self.result_model = result_model
        self.tool_executor = tool_executor or ToolExecutor(build_writer_tool_registry())
        self.planning_service = planning_service or ReportPlanningService()
        self.artifacts = WriterArtifactRepository(self.tool_executor)
        self.deterministic_writer = DeterministicChapterWriter(self.tool_executor, _resolve_state_info)
        self.context_builder = WriterContextBuilder(self.tool_executor)
        self.evidence_prefetcher = WriterEvidencePrefetcher(self.tool_executor)
        self.llm_generator = LLMChapterGenerator(self.context_builder, _post_process_chapter_payload, notify)

    async def write(self, session: ReportSession, payload: Any) -> ServiceResult:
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

    async def _write(self, session: ReportSession, payload: Any) -> ServiceResult:
        plan_result = self._resolve_plan(payload)
        if plan_result.status != "succeeded":
            return plan_result

        report_plan = plan_result.data["report_plan"]
        chapter_titles = {item["id"]: item["title"] for item in report_plan}
        await notify(payload.progress_callback, f"已加载报告章节计划，共 {len(report_plan)} 个章节。")
        dependency_map = payload.dependency_map or plan_result.data["dependency_map"]
        generated_data_path = payload.generated_data_path
        initial_generated_data = dict(payload.initial_generated_data)
        active_artifact = None
        if generated_data_path is not None:
            if payload.target_chapter_ids is None or not session.active_version_id:
                raise ValueError("generated_data_path is accepted only for an incremental active-version rewrite")
            active_artifact = session.report_index.get(session.active_version_id)
            if active_artifact is None or not active_artifact.generated_data_path:
                raise ValueError("incremental writer requires an authoritative active artifact")
            requested = Path(generated_data_path).expanduser().resolve()
            authoritative = Path(active_artifact.generated_data_path).expanduser().resolve()
            if requested != authoritative:
                raise PermissionError("generated_data_path does not match the authoritative active artifact")
            loaded = json.loads(authoritative.read_text(encoding="utf-8"))
            if not isinstance(loaded, dict):
                raise ValueError("authoritative generated_data_path must contain a JSON object")
            targets = set(payload.target_chapter_ids)
            target_overrides = {
                chapter_id: chapter_payload
                for chapter_id, chapter_payload in initial_generated_data.items()
                if chapter_id in targets
            }
            initial_generated_data = {**loaded, **target_overrides}
            # Never mutate the immutable published-version snapshot in place.
            generated_data_path = None
        context = ToolExecutionContext(
            tenant_id=str(payload.context_state.get("tenant_id") or "crypto_agent").strip(),
            thread_id=session.thread_id,
            user_id=session.owner_user_id,
            state=payload.context_state,
            session_store=payload.session_store,
            runtime=payload.retrieval_runtime,
            allowed_roots=[payload.writer_output_dir] if payload.writer_output_dir else [],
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
        if payload.target_chapter_ids is not None:
            targets = set(payload.target_chapter_ids)
            unknown_targets = targets.difference(chapter_titles)
            if unknown_targets:
                raise ValueError(f"incremental writer targets are outside the report plan: {sorted(unknown_targets)}")
            writer_batches = [
                [chapter_id for chapter_id in batch if chapter_id in targets]
                for batch in writer_batches
            ]
            writer_batches = [batch for batch in writer_batches if batch]
            if not writer_batches:
                raise ValueError("incremental writer has no impacted chapters")
        await notify(payload.progress_callback, f"已计算章节依赖批次，共 {len(writer_batches)} 批。")
        await notify(payload.progress_callback, "正在初始化报告写作产物...")
        generated_data_path, generated_data = await self.artifacts.initialize(
            session=session,
            generated_data_path=generated_data_path,
            writer_output_dir=payload.writer_output_dir,
            force_clear=payload.force_clear,
            initial_generated_data=initial_generated_data,
            context=context,
        )
        await notify(payload.progress_callback, f"报告写作产物已初始化：{generated_data_path}")

        async def save_artifact(data: dict[str, Any]) -> None:
            await self.artifacts.save(path=generated_data_path, payload=data, context=context)

        usage_budget = ModelUsageBudget(
            max_calls=payload.max_model_calls,
            max_total_tokens=payload.max_total_tokens,
        )
        scheduler = WriterScheduler(
            deterministic_writer=self.deterministic_writer,
            llm_generator=self.llm_generator,
            save_artifact=save_artifact,
            chapter_dependencies=lambda chapter_id: _chapter_dependencies(chapter_id, dependency_map),
            milestone_for=milestone_for,
            notifier=notify,
            evidence_prefetcher=self.evidence_prefetcher,
        )
        scheduled = await scheduler.run(
            writer_batches=writer_batches,
            generated_data=generated_data,
            chapter_titles=chapter_titles,
            max_concurrency=payload.max_concurrency,
            session=session,
            state=payload.context_state,
            generation_mode=payload.generation_mode,
            writer_llm=payload.writer_llm,
            writer_llm_routes=payload.writer_llm_routes,
            tool_context=context,
            progress_callback=payload.progress_callback,
            usage_budget=usage_budget,
        )
        inherited_section_evidence = {}
        inherited_evidence_bundles: dict[str, dict[str, Any]] = {}
        if payload.target_chapter_ids is not None and session.active_version_id:
            active_artifact = session.report_index.get(session.active_version_id)
            if active_artifact is None:
                raise ValueError("incremental writer requires the active report artifact")
            inherited_section_evidence = {
                chapter_id: list(section.evidence_ids)
                for chapter_id, section in active_artifact.section_index.items()
                if chapter_id not in set(payload.target_chapter_ids)
            }
            if active_artifact.retrieval_manifest_ref:
                manifest_path = Path(active_artifact.retrieval_manifest_ref).expanduser().resolve()
                manifest_payload = json.loads(manifest_path.read_text(encoding="utf-8"))
                if not isinstance(manifest_payload, dict):
                    raise ValueError("active retrieval manifest must contain a JSON object")
                inherited_evidence_bundles = {
                    chapter_id: bundle
                    for chapter_id, bundle in manifest_payload.items()
                    if chapter_id not in set(payload.target_chapter_ids)
                }
        complete_section_evidence = {**inherited_section_evidence, **scheduled.section_evidence_map}
        complete_evidence_bundles = {**inherited_evidence_bundles, **scheduled.chapter_evidence_bundles}

        if scheduled.failed_chapters:
            await notify(
                payload.progress_callback,
                (
                    f"报告正文生成完成但存在失败章节：成功 {len(scheduled.written_ids)} 个，"
                    f"失败 {len(scheduled.failed_chapters)} 个，依赖阻塞 {len(scheduled.blocked_ids)} 个。"
                ),
                frontend=True,
            )

        retrieval_manifest_path = str(Path(generated_data_path).with_suffix(".evidence.json"))
        await self.artifacts.save(
            path=retrieval_manifest_path,
            payload=complete_evidence_bundles,
            context=context,
        )

        result = self.result_model(
            report_plan=report_plan,
            writer_batches=writer_batches,
            generated_data_path=generated_data_path,
            generated_data=scheduled.generated_data,
            written_chapter_ids=scheduled.written_ids,
            skipped_chapter_ids=scheduled.skipped_ids,
            blocked_chapter_ids=scheduled.blocked_ids,
            failed_chapters=scheduled.failed_chapters,
            section_evidence_map=complete_section_evidence,
            retrieval_manifest_path=retrieval_manifest_path,
            chapter_evidence_bundles=complete_evidence_bundles,
            evidence_quality_reports={
                chapter_id: build_chapter_evidence_quality_report(
                    ChapterEvidenceBundle.model_validate(bundle)
                ).model_dump(mode="json")
                for chapter_id, bundle in complete_evidence_bundles.items()
            },
            model_usage=usage_budget.events,
            model_calls=usage_budget.calls,
            accounted_tokens=usage_budget.total_tokens,
        )
        if scheduled.failed_chapters:
            return ServiceResult(
                status="failed",
                gate_results=[
                    QualityGateResult(
                        gate="writing",
                        passed=False,
                        message="one or more required report chapters failed",
                        error_code=ErrorCode.TOOL_EXECUTION_FAILED,
                        error_details={"failure_count": len(scheduled.failed_chapters)},
                    )
                ],
                error_code=ErrorCode.TOOL_EXECUTION_FAILED,
                message="one or more required report chapters failed",
                data=result.model_dump(mode="json"),
            )
        return ServiceResult(
            status="succeeded",
            gate_results=[QualityGateResult(gate="writing", passed=True, message="report writing completed")],
            data=result.model_dump(mode="json"),
        )

    def _resolve_plan(self, payload: Any) -> ServiceResult:
        if payload.report_plan is not None:
            return self.planning_service.load_plan(
                ReportPlanningInput(chapter_ids=[item["id"] for item in payload.report_plan])
            )
        return self.planning_service.load_plan()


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
    processed = chapter_payload
    if chapter_id.startswith("appendix_a_"):
        processed = normalize_appendix_scores(
            chapter_id=chapter_id,
            chapter_payload=chapter_payload,
            generated_data=all_data,
        )
    elif chapter_id == "section_6":
        if "risk_texts" in chapter_payload:
            try:
                processed = assemble_section_6_from_texts(chapter_payload, all_data)
            except ValueError as exc:
                raise ChapterWritingError(chapter_id, str(exc)) from exc
        else:
            processed = post_process_section_6(chapter_payload, all_data)
    elif chapter_id.startswith("front_overall_3_"):
        processed = post_process_overall_layer(chapter_id, chapter_payload, all_data)

    try:
        validate_assessment_object_consistency(chapter_id, processed, all_data)
    except AssessmentObjectConsistencyError as exc:
        raise ChapterWritingError(chapter_id, str(exc)) from exc
    return processed


def _resolve_state_info(state: dict[str, Any], chapter_id: str) -> dict[str, Any]:
    state_info = slice_chapter_key_info(state, chapter_id)
    if chapter_id == "system_info_table" and not _has_present_value(state_info):
        state_info = _system_info_source_from_state(state)
    return state_info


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
