from __future__ import annotations

import asyncio
import hashlib
import json
from typing import Any

from crypto_agent_domain.report.domain.report_retrieval import (
    ChapterEvidenceBundle,
    RequirementEvidenceResult,
    RetrievedEvidenceChunk,
    build_requirement_query,
)
from crypto_agent_domain.report.integrations import LegacyMaterialIndexError, build_default_report_client_provider
from crypto_agent_domain.report.tools.base import ToolResult
from crypto_agent_domain.report.tools.core.base import BaseTool
from crypto_agent_domain.report.tools.core.context import ToolExecutionContext
from crypto_agent_domain.report.tools.core.enums import ToolExposure

from .types import ChapterEvidenceRetrievalInput, ChapterEvidenceRetrievalOutput


class ChapterEvidenceRetrievalToolImpl(
    BaseTool[ChapterEvidenceRetrievalInput, ChapterEvidenceRetrievalOutput]
):
    name = "chapter_evidence_retrieval"
    description = "Retrieve report material evidence for a batch of report chapters."
    input_model = ChapterEvidenceRetrievalInput
    output_model = ChapterEvidenceRetrievalOutput
    exposure = ToolExposure.INTERNAL_ONLY
    is_read_only = True
    is_concurrency_safe = True
    is_destructive = False

    async def execute(
        self,
        args: ChapterEvidenceRetrievalInput,
        context: ToolExecutionContext,
    ) -> ToolResult[ChapterEvidenceRetrievalOutput, ToolExecutionContext]:
        vector_runtime = None
        if args.sources:
            runtime_provider = context.runtime or build_default_report_client_provider()
            vector_runtime = runtime_provider.build_document_vector_store_runtime()
        search_semaphore = asyncio.Semaphore(8)
        pending = []
        for chapter in args.chapters:
            for requirement in chapter.requirements:
                pending.append(
                    (
                        chapter,
                        requirement,
                        _retrieve_requirement(
                            vector_runtime=vector_runtime,
                            sources=args.sources,
                            query=build_requirement_query(
                                chapter_id=chapter.chapter_id,
                                chapter_title=chapter.chapter_title,
                                requirement=requirement,
                                chapter_info=chapter.chapter_info,
                            ),
                            requirement_id=requirement.requirement_id,
                            retrieval_limit=requirement.retrieval_limit,
                            output_limit=requirement.output_limit,
                            min_relevance_score=requirement.min_relevance_score,
                            semaphore=search_semaphore,
                        ),
                    )
                )
        retrieved = await asyncio.gather(*(item[2] for item in pending))
        by_chapter: dict[str, list[tuple[Any, list[RetrievedEvidenceChunk]]]] = {}
        for (chapter, requirement, _), selected in zip(pending, retrieved):
            by_chapter.setdefault(chapter.chapter_id, []).append((requirement, selected))

        bundles: dict[str, ChapterEvidenceBundle] = {}
        for chapter in args.chapters:
            requirement_results: list[RequirementEvidenceResult] = []
            evidence_ids: set[str] = set()
            missing_required: list[str] = []
            for requirement, selected in by_chapter.get(chapter.chapter_id, []):
                status = "satisfied" if selected else "not_found"
                if requirement.required and not selected:
                    missing_required.append(requirement.requirement_id)
                evidence_ids.update(item.evidence_id for item in selected)
                requirement_results.append(
                    RequirementEvidenceResult(
                        requirement_id=requirement.requirement_id,
                        required=requirement.required,
                        status=status,
                        chunks=selected,
                    )
                )
            bundles[chapter.chapter_id] = ChapterEvidenceBundle(
                chapter_id=chapter.chapter_id,
                corpus_id=args.corpus_id,
                query_fingerprint=chapter.query_fingerprint,
                requirements=requirement_results,
                evidence_ids=sorted(evidence_ids),
                missing_required_requirements=missing_required,
            )
        return ToolResult(data=ChapterEvidenceRetrievalOutput(bundles=bundles))

    def format_result(
        self,
        args: ChapterEvidenceRetrievalInput,
        result: ToolResult[ChapterEvidenceRetrievalOutput, ToolExecutionContext],
        context: ToolExecutionContext,
    ) -> str:
        _ = args
        _ = context
        return f"chapter_count={len(result.data.bundles)}"


def _document_text(document: Any) -> str:
    page_content = getattr(document, "page_content", None)
    return str(page_content if page_content is not None else document)


async def _retrieve_requirement(
    *,
    vector_runtime: Any,
    sources: list[Any],
    query: str,
    requirement_id: str,
    retrieval_limit: int,
    output_limit: int,
    min_relevance_score: float,
    semaphore: asyncio.Semaphore,
) -> list[RetrievedEvidenceChunk]:
    if not sources:
        return []
    by_vector_ref: dict[str, list[Any]] = {}
    for source in sources:
        by_vector_ref.setdefault(source.vector_ref, []).append(source)
    for vector_ref in by_vector_ref:
        validate_index = getattr(vector_runtime, "validate_segment_index", None)
        if validate_index is not None:
            validate_index(vector_ref)
    query_vector = await asyncio.to_thread(vector_runtime.embed_query, query)

    async def search(vector_ref: str) -> Any:
        async with semaphore:
            return await asyncio.to_thread(
                vector_runtime.query_by_vector,
                vector_ref,
                query_vector,
                retrieval_limit,
            )

    vector_refs = sorted(by_vector_ref)
    results = await asyncio.gather(*(search(vector_ref) for vector_ref in vector_refs))
    candidates: list[RetrievedEvidenceChunk] = []
    for vector_ref, matches in zip(vector_refs, results, strict=True):
        sources_by_id = {source.source_id: source for source in by_vector_ref[vector_ref]}
        for document, score in matches:
            metadata = getattr(document, "metadata", {})
            result_source_id = metadata.get("source_id") if isinstance(metadata, dict) else None
            if not result_source_id or str(result_source_id) not in sources_by_id:
                raise LegacyMaterialIndexError(
                    "material vector index lacks v2 source metadata; re-ingest the materials"
                )
            source = sources_by_id[str(result_source_id)]
            text = _document_text(document)
            relevance_score = float(score)
            if text.strip() and relevance_score >= min_relevance_score:
                candidates.append(
                    RetrievedEvidenceChunk(
                        chunk_id=_chunk_id(
                            source.evidence_id,
                            text,
                            segment_id=str(metadata.get("segment_id") or "") or None,
                            chunk_index=_chunk_index(document),
                            source_char_start=_metadata_int(metadata, "char_start"),
                            source_char_end=_metadata_int(metadata, "char_end"),
                        ),
                        requirement_id=requirement_id,
                        evidence_id=source.evidence_id,
                        source_ref=source.source_ref,
                        source_name=source.source_name,
                        text=text,
                        vector_score=relevance_score,
                        chunk_index=_chunk_index(document),
                        segment_id=str(metadata.get("segment_id") or "") or None,
                        source_char_start=_metadata_int(metadata, "char_start"),
                        source_char_end=_metadata_int(metadata, "char_end"),
                    )
                )
    candidates.sort(key=lambda item: item.vector_score, reverse=True)
    return candidates[:output_limit]


def _chunk_id(
    evidence_id: str,
    text: str,
    *,
    segment_id: str | None,
    chunk_index: int | None,
    source_char_start: int | None,
    source_char_end: int | None,
) -> str:
    locator = json.dumps(
        [evidence_id, segment_id, chunk_index, source_char_start, source_char_end, text],
        ensure_ascii=False,
        separators=(",", ":"),
    )
    digest = hashlib.sha256(locator.encode("utf-8")).hexdigest()
    return f"chunk_{digest[:20]}"


def _chunk_index(document: Any) -> int | None:
    metadata = getattr(document, "metadata", None)
    value = metadata.get("chunk_index") if isinstance(metadata, dict) else None
    return value if isinstance(value, int) else None


def _metadata_int(metadata: Any, key: str) -> int | None:
    value = metadata.get(key) if isinstance(metadata, dict) else None
    return value if isinstance(value, int) else None


ChapterEvidenceRetrievalTool = ChapterEvidenceRetrievalToolImpl()
ChapterEvidenceRetrievalToolClass = ChapterEvidenceRetrievalToolImpl
