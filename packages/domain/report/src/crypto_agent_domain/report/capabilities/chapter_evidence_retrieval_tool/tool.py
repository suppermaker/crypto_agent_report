from __future__ import annotations

import asyncio
import hashlib
import json
from pathlib import Path
from typing import Any

from crypto_agent_domain.report.domain.material_extraction import BM25Index, reciprocal_rank_fusion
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
        hybrid_segments: dict[str, dict[str, Any]] | None = None
        sparse_index: BM25Index | None = None
        vector_refs = sorted({source.vector_ref for source in args.sources})
        mismatched_corpora = sorted({
            source.corpus_id
            for source in args.sources
            if source.corpus_id is not None and source.corpus_id != args.corpus_id
        })
        if mismatched_corpora:
            raise ValueError(f"chapter evidence sources do not match corpus {args.corpus_id}: {mismatched_corpora}")
        if args.sources:
            runtime_provider = context.runtime or build_default_report_client_provider()
            vector_runtime = runtime_provider.build_document_vector_store_runtime()
            validate_index = getattr(vector_runtime, "validate_segment_index", None)
            if validate_index is not None:
                await asyncio.gather(*(
                    asyncio.to_thread(validate_index, vector_ref)
                    for vector_ref in vector_refs
                ))
            if args.retrieval_mode == "hybrid":
                hybrid_segments, sparse_index = await asyncio.to_thread(_load_hybrid_corpus, vector_refs)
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
                            retrieval_mode=args.retrieval_mode,
                            use_reranker=args.use_reranker,
                            hybrid_segments=hybrid_segments,
                            sparse_index=sparse_index,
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
                has_threshold_evidence = any(item.vector_score >= requirement.min_relevance_score for item in selected)
                status = "satisfied" if has_threshold_evidence else "not_found"
                if requirement.required and not has_threshold_evidence:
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
    metadata = getattr(document, "metadata", {})
    if isinstance(metadata, dict) and isinstance(metadata.get("evidence_text"), str):
        return metadata["evidence_text"]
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
    retrieval_mode: str,
    use_reranker: bool,
    hybrid_segments: dict[str, dict[str, Any]] | None,
    sparse_index: BM25Index | None,
) -> list[RetrievedEvidenceChunk]:
    if not sources:
        return []
    by_vector_ref: dict[str, list[Any]] = {}
    for source in sources:
        by_vector_ref.setdefault(source.vector_ref, []).append(source)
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
    if retrieval_mode == "hybrid":
        if hybrid_segments is None or sparse_index is None:
            raise RuntimeError("hybrid retrieval corpus was not prepared")
        candidates = await asyncio.to_thread(
            _hybrid_rank,
            query,
            candidates,
            hybrid_segments,
            sparse_index,
            sources,
            requirement_id,
            retrieval_limit,
        )
    if use_reranker and candidates:
        candidates = await _rerank(query, candidates, output_limit)
    rank_key = lambda item: item.rerank_score if item.rerank_score is not None else (
        item.fused_score if item.fused_score is not None else item.vector_score
    )
    candidates.sort(key=rank_key, reverse=True)
    return candidates[:output_limit]


def _load_hybrid_corpus(vector_refs: list[str]) -> tuple[dict[str, dict[str, Any]], BM25Index]:
    segments: dict[str, dict[str, Any]] = {}
    for vector_ref in vector_refs:
        manifest_path = Path(f"{vector_ref}.manifest.json")
        try:
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise LegacyMaterialIndexError("hybrid retrieval requires re-ingesting material indexes") from exc
        manifest_segments = manifest.get("segments")
        if not isinstance(manifest_segments, list):
            raise LegacyMaterialIndexError("hybrid retrieval requires re-ingesting material indexes")
        for item in manifest_segments:
            if not isinstance(item, dict) or not isinstance(item.get("metadata"), dict):
                raise LegacyMaterialIndexError("material index segment manifest is invalid")
            segment_id = str(item["metadata"].get("segment_id") or "")
            segment_text = item.get("text")
            retrieval_text = item.get("retrieval_text")
            if not segment_id or not isinstance(segment_text, str) or not isinstance(retrieval_text, str):
                raise LegacyMaterialIndexError("material index predates structure-aware retrieval text; re-ingest the materials")
            if segment_id in segments and segments[segment_id] != item:
                raise LegacyMaterialIndexError(f"duplicate segment ID across material indexes: {segment_id}")
            segments[segment_id] = item
    return segments, BM25Index({segment_id: item["retrieval_text"] for segment_id, item in segments.items()})


def _hybrid_rank(
    query: str,
    vector_candidates: list[RetrievedEvidenceChunk],
    segments: dict[str, dict[str, Any]],
    sparse_index: BM25Index,
    sources: list[Any],
    requirement_id: str,
    retrieval_limit: int,
) -> list[RetrievedEvidenceChunk]:
    sparse_results = sparse_index.search(query, limit=retrieval_limit)
    dense_ids = list(dict.fromkeys(item.segment_id for item in vector_candidates if item.segment_id))
    sparse_ids = list(dict.fromkeys(item.document_id for item in sparse_results))
    fused = reciprocal_rank_fusion([dense_ids, sparse_ids], limit=retrieval_limit)
    fused_scores = {item.segment_id: item.score for item in fused}
    sparse_scores = {item.document_id: item.score for item in sparse_results}
    by_segment = {item.segment_id: item for item in vector_candidates if item.segment_id}
    source_by_id = {str(source.source_id): source for source in sources}
    ranked: list[RetrievedEvidenceChunk] = []
    for segment_id in (item.segment_id for item in fused):
        candidate = by_segment.get(segment_id)
        if candidate is None:
            manifest_item = segments[segment_id]
            metadata = manifest_item["metadata"]
            source = source_by_id.get(str(metadata.get("source_id") or ""))
            if source is None:
                continue
            candidate = RetrievedEvidenceChunk(
                chunk_id=_chunk_id(
                    source.evidence_id,
                    manifest_item["text"],
                    segment_id=segment_id,
                    chunk_index=None,
                    source_char_start=_metadata_int(metadata, "char_start"),
                    source_char_end=_metadata_int(metadata, "char_end"),
                ),
                requirement_id=requirement_id,
                evidence_id=source.evidence_id,
                source_ref=source.source_ref,
                source_name=source.source_name,
                text=manifest_item["text"],
                vector_score=0.0,
                segment_id=segment_id,
                source_char_start=_metadata_int(metadata, "char_start"),
                source_char_end=_metadata_int(metadata, "char_end"),
            )
        ranked.append(candidate.model_copy(update={
            "sparse_score": sparse_scores.get(segment_id),
            "fused_score": fused_scores[segment_id],
        }))
    return ranked


async def _rerank(
    query: str,
    candidates: list[RetrievedEvidenceChunk],
    output_limit: int,
) -> list[RetrievedEvidenceChunk]:
    from crypto_agent_infra.llm.rerank.qwen import qwen3_reranker

    results = await asyncio.to_thread(
        qwen3_reranker,
        query,
        [item.text for item in candidates],
        top_n=min(output_limit, len(candidates)),
    )
    ranked: list[RetrievedEvidenceChunk] = []
    for result in results:
        index = int(result["index"])
        score = float(result["relevance_score"])
        ranked.append(candidates[index].model_copy(update={"rerank_score": score}))
    return ranked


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
