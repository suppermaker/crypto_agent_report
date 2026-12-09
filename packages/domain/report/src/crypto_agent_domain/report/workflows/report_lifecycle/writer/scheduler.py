from __future__ import annotations

import asyncio
import logging
from typing import Any, Awaitable, Callable, NamedTuple

from crypto_agent_domain.report.tools import ToolExecutionContext
from crypto_agent_domain.report.integrations.postgres_writer_store import PostgresWriterRun
from crypto_agent_domain.report.integrations.usage import ModelBudgetExceeded, ModelUsageBudget
from crypto_agent_domain.report.domain.report_retrieval import ChapterEvidenceBundle

from ..lifecycle import ReportSession
from .deterministic import DeterministicChapterWriter
from .errors import ChapterWritingError, chapter_failure_detail
from .evidence_prefetch import WriterEvidencePrefetcher
from .llm_generator import LLMChapterGenerator

LOGGER = logging.getLogger("crypto_agent.report.writer")


class ChapterWriteOutcome(NamedTuple):
    chapter_id: str
    payload: dict[str, Any]
    skipped: bool
    evidence_ids: list[str]


class WriterBatchResult(NamedTuple):
    generated_data: dict[str, Any]
    written_ids: list[str]
    skipped_ids: list[str]
    blocked_ids: list[str]
    failed_chapters: list[dict[str, Any]]
    section_evidence_map: dict[str, list[str]]
    chapter_evidence_bundles: dict[str, dict[str, Any]]


class WriterScheduler:
    def __init__(
        self,
        *,
        deterministic_writer: DeterministicChapterWriter,
        llm_generator: LLMChapterGenerator,
        save_artifact: Callable[[dict[str, Any]], Awaitable[None]],
        chapter_dependencies: Callable[[str], list[str]],
        milestone_for: Callable[[str], str | None],
        notifier: Callable[..., Awaitable[None]],
        evidence_prefetcher: WriterEvidencePrefetcher,
    ) -> None:
        self.deterministic_writer = deterministic_writer
        self.llm_generator = llm_generator
        self.save_artifact = save_artifact
        self.chapter_dependencies = chapter_dependencies
        self.milestone_for = milestone_for
        self.notify = notifier
        self.evidence_prefetcher = evidence_prefetcher

    async def run(
        self,
        *,
        writer_batches: list[list[str]],
        generated_data: dict[str, Any],
        chapter_titles: dict[str, str],
        max_concurrency: int,
        session: ReportSession,
        state: dict[str, Any],
        generation_mode: str,
        writer_llm: Any,
        writer_llm_routes: dict[str, Any],
        tool_context: ToolExecutionContext,
        progress_callback: Any,
        usage_budget: ModelUsageBudget,
        progress_store: PostgresWriterRun | None = None,
    ) -> WriterBatchResult:
        written_ids: list[str] = []
        skipped_ids: list[str] = []
        blocked_ids: list[str] = []
        failed_chapter_ids: set[str] = set()
        failed_chapters_all: list[dict[str, Any]] = []
        section_evidence_map: dict[str, list[str]] = {}
        chapter_evidence_bundles: dict[str, dict[str, Any]] = {}
        dependency_context_cache: dict[tuple[str, ...], str] = {}
        semaphore = asyncio.Semaphore(max_concurrency)
        completed = (
            {chapter_id: (content, evidence) for chapter_id, content, evidence in await progress_store.completed_chapters()}
            if progress_store is not None else {}
        )

        total_batches = len(writer_batches)
        for batch_index, batch in enumerate(writer_batches, start=1):
            batch_titles = "、".join(chapter_titles.get(chapter_id, chapter_id) for chapter_id in batch)
            await self.notify(progress_callback, f"第 {batch_index}/{total_batches} 批章节明细：{batch_titles}")
            await self.notify(
                progress_callback,
                f"正在生成报告正文：第 {batch_index}/{total_batches} 批章节...",
                frontend=True,
            )
            executable_batch: list[str] = []
            for chapter_id in batch:
                if chapter_id in completed:
                    content, evidence = completed[chapter_id]
                    generated_data[chapter_id] = content
                    written_ids.append(chapter_id)
                    section_evidence_map[chapter_id] = []
                    if evidence is not None:
                        bundle = ChapterEvidenceBundle.model_validate(evidence)
                        section_evidence_map[chapter_id] = list(bundle.evidence_ids)
                        chapter_evidence_bundles[chapter_id] = evidence
                    continue
                blocked_dependencies = sorted(
                    dep_id for dep_id in self.chapter_dependencies(chapter_id) if dep_id in failed_chapter_ids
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
                    if progress_store is not None:
                        await progress_store.record_chapter_status(chapter_id, "blocked", "DependencyBlocked")
                    await self.notify(
                        progress_callback,
                        f"章节因依赖失败未生成：{chapter_titles.get(chapter_id, chapter_id)}",
                    )
                    continue
                executable_batch.append(chapter_id)

            retrieval_batch = (
                [chapter_id for chapter_id in executable_batch if not self.deterministic_writer.supports(chapter_id)]
                if generation_mode == "with_llm"
                else []
            )
            evidence_bundles = await self.evidence_prefetcher.prefetch_batch(
                chapter_ids=retrieval_batch,
                chapter_titles=chapter_titles,
                session=session,
                state=state,
                tool_context=tool_context,
            )
            chapter_evidence_bundles.update(
                {chapter_id: bundle.model_dump(mode="json") for chapter_id, bundle in evidence_bundles.items()}
            )
            results = await asyncio.gather(
                *[
                    self._write_recorded_chapter(
                        chapter_id=chapter_id,
                        progress_store=progress_store,
                        session=session,
                        state=state,
                        all_data=generated_data,
                        generation_mode=generation_mode,
                        writer_llm=writer_llm_routes.get(chapter_id, writer_llm),
                        dependency_context_cache=dependency_context_cache,
                        semaphore=semaphore,
                        tool_context=tool_context,
                        chapter_title=chapter_titles.get(chapter_id, chapter_id),
                        progress_callback=progress_callback,
                        evidence_bundle=evidence_bundles.get(chapter_id),
                        usage_budget=usage_budget,
                    )
                    for chapter_id in executable_batch
                ],
                return_exceptions=True,
            )
            batch_changed = False
            failed_chapters: list[dict[str, Any]] = []
            for chapter_id, item in zip(executable_batch, results, strict=True):
                if isinstance(item, ModelBudgetExceeded):
                    raise item
                if isinstance(item, BaseException):
                    detail = chapter_failure_detail(item, chapter_titles)
                    detail.setdefault("section_id", chapter_id)
                    detail.setdefault("chapter_title", chapter_titles.get(chapter_id, chapter_id))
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
                chapter_id, chapter_payload, skipped, evidence_ids = item
                if skipped:
                    skipped_ids.append(chapter_id)
                    await self.notify(progress_callback, f"跳过章节：{chapter_titles.get(chapter_id, chapter_id)}")
                    continue
                generated_data[chapter_id] = chapter_payload
                section_evidence_map[chapter_id] = evidence_ids
                written_ids.append(chapter_id)
                batch_changed = True
                milestone = self.milestone_for(chapter_id)
                if milestone:
                    await self.notify(progress_callback, milestone, frontend=True)
            if batch_changed:
                await self.save_artifact(generated_data)
            await self.notify(progress_callback, f"第 {batch_index}/{total_batches} 批章节处理完成。")
            await self.notify(
                progress_callback,
                f"第 {batch_index}/{total_batches} 批章节生成完成，累计完成 {len(written_ids)} 个章节。",
                frontend=True,
            )
            if failed_chapters:
                await self.notify(
                    progress_callback,
                    f"第 {batch_index}/{total_batches} 批有 {len(failed_chapters)} 个章节失败，已保存已完成章节，将继续生成不依赖失败章节的后续章节。",
                    frontend=True,
                )

        return WriterBatchResult(
            generated_data,
            written_ids,
            skipped_ids,
            blocked_ids,
            failed_chapters_all,
            section_evidence_map,
            chapter_evidence_bundles,
        )

    async def _write_recorded_chapter(
        self,
        *,
        chapter_id: str,
        progress_store: PostgresWriterRun | None,
        evidence_bundle: ChapterEvidenceBundle | None,
        **arguments: Any,
    ) -> ChapterWriteOutcome:
        if progress_store is None:
            return await self._write_one_chapter(chapter_id=chapter_id, evidence_bundle=evidence_bundle, **arguments)
        await progress_store.start_chapter(chapter_id)
        try:
            outcome = await self._write_one_chapter(chapter_id=chapter_id, evidence_bundle=evidence_bundle, **arguments)
        except Exception as exc:
            await progress_store.record_chapter_status(chapter_id, "failed", type(exc).__name__)
            raise
        if outcome.skipped:
            await progress_store.record_chapter_status(chapter_id, "skipped")
        else:
            await progress_store.complete_chapter(
                chapter_id, outcome.payload, evidence_bundle.model_dump(mode="json") if evidence_bundle else None,
            )
        return outcome

    async def _write_one_chapter(
        self,
        *,
        chapter_id: str,
        session: ReportSession,
        state: dict[str, Any],
        all_data: dict[str, Any],
        generation_mode: str,
        writer_llm: Any,
        dependency_context_cache: dict[tuple[str, ...], str],
        semaphore: asyncio.Semaphore,
        tool_context: ToolExecutionContext,
        chapter_title: str,
        progress_callback: Any,
        evidence_bundle: ChapterEvidenceBundle | None = None,
        usage_budget: ModelUsageBudget,
    ) -> ChapterWriteOutcome:
        async with semaphore:
            await self.notify(progress_callback, f"正在生成章节：{chapter_title}")
            if self.deterministic_writer.supports(chapter_id):
                try:
                    result = await self.deterministic_writer.write(
                        chapter_id=chapter_id,
                        state=state,
                        all_data=all_data,
                        tool_context=tool_context,
                    )
                except ChapterWritingError:
                    raise
                except Exception as exc:
                    raise ChapterWritingError(chapter_id, str(exc), chapter_title=chapter_title) from exc
                await self.notify(progress_callback, f"已完成章节：{chapter_title}")
                return ChapterWriteOutcome(chapter_id, result, False, [])
            if generation_mode == "deterministic_only":
                await self.notify(progress_callback, f"章节无需模型生成：{chapter_title}")
                return ChapterWriteOutcome(chapter_id, {}, True, [])
            if writer_llm is None:
                raise ValueError("writer_llm is required when generation_mode='with_llm'.")
            result = await self.llm_generator.generate(
                chapter_id=chapter_id,
                session=session,
                state=state,
                all_data=all_data,
                writer_llm=writer_llm,
                dependency_context_cache=dependency_context_cache,
                tool_context=tool_context,
                chapter_title=chapter_title,
                progress_callback=progress_callback,
                evidence_bundle=evidence_bundle,
                usage_budget=usage_budget,
            )
            await self.notify(progress_callback, f"已完成章节：{chapter_title}")
            return ChapterWriteOutcome(
                chapter_id,
                result,
                False,
                list(evidence_bundle.evidence_ids) if evidence_bundle is not None else [],
            )
