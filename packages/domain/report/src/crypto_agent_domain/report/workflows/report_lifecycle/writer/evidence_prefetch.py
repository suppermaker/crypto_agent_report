from __future__ import annotations

from typing import Any

from crypto_agent_domain.report.domain.report_retrieval import (
    ChapterEvidenceBundle,
    EvidenceVectorSource,
    build_query_fingerprint,
)
from crypto_agent_domain.report.tools import (
    ChapterEvidenceRetrievalTool,
    ToolExecutionContext,
    ToolExecutor,
)

from ..lifecycle import ReportSession
from ..services.planning import require_chapter_schema, slice_chapter_key_info


class WriterEvidencePrefetcher:
    def __init__(self, tool_executor: ToolExecutor) -> None:
        self.tool_executor = tool_executor

    async def prefetch_batch(
        self,
        *,
        chapter_ids: list[str],
        chapter_titles: dict[str, str],
        session: ReportSession,
        state: dict[str, Any],
        tool_context: ToolExecutionContext,
    ) -> dict[str, ChapterEvidenceBundle]:
        revision = session.active_material_revision
        if revision is None:
            corpus_id = str(state.get("material_corpus_id") or "")
            active_evidence_ids = set(state.get("material_evidence_ids") or [])
        else:
            corpus_id = str(revision.corpus_id or "")
            active_evidence_ids = set(revision.evidence_ids)
            state_corpus_id = state.get("material_corpus_id")
            state_evidence_ids = set(state.get("material_evidence_ids") or [])
            if state_corpus_id != revision.corpus_id or state_evidence_ids != {
                evidence_id
                for evidence_id in active_evidence_ids
                if session.evidence_index.get(evidence_id) is not None
                and session.evidence_index[evidence_id].vector_ref
            }:
                raise RuntimeError("writer material state does not match the active material revision")

        cached_bundles = {
            chapter_id: ChapterEvidenceBundle.model_validate(bundle)
            for chapter_id, bundle in dict(state.get("chapter_evidence_bundles") or {}).items()
        }
        bundles = {
            chapter_id: bundle
            for chapter_id, bundle in cached_bundles.items()
            if chapter_id in chapter_ids and bundle.corpus_id == corpus_id
        }
        chapters = []
        for chapter_id in chapter_ids:
            requirements = require_chapter_schema(chapter_id).evidence_requirements
            chapter_title = chapter_titles.get(chapter_id, chapter_id)
            chapter_info = slice_chapter_key_info(state, chapter_id)
            query_fingerprint = build_query_fingerprint(
                chapter_id=chapter_id,
                chapter_title=chapter_title,
                chapter_info=chapter_info,
                requirements=requirements,
            )
            cached = bundles.get(chapter_id)
            if cached is not None and cached.query_fingerprint == query_fingerprint:
                continue
            bundles.pop(chapter_id, None)
            if requirements:
                chapters.append(
                    {
                        "chapter_id": chapter_id,
                        "chapter_title": chapter_title,
                        "chapter_info": chapter_info,
                        "requirements": [item.model_dump(mode="json") for item in requirements],
                        "query_fingerprint": query_fingerprint,
                    }
                )
        if not chapters:
            return bundles

        if revision is None and (corpus_id or active_evidence_ids):
            raise RuntimeError("legacy material evidence must be re-ingested before report generation")

        sources = [
            EvidenceVectorSource(
                evidence_id=evidence.evidence_id,
                source_id=str(evidence.source_id or evidence.source_ref),
                source_ref=evidence.source_ref,
                source_name=evidence.source_name,
                vector_ref=evidence.vector_ref,
                corpus_id=evidence.corpus_id,
            ).model_dump(mode="json")
            for evidence in session.evidence_index.values()
            if (
                evidence.vector_ref
                and evidence.evidence_id in active_evidence_ids
                and evidence.corpus_id == (revision.corpus_id if revision is not None else None)
            )
        ]
        result = await self.tool_executor.execute(
            ChapterEvidenceRetrievalTool.name,
            {
                "corpus_id": corpus_id,
                "chapters": chapters,
                "sources": sources,
                "retrieval_mode": str(state.get("chapter_retrieval_mode") or "hybrid"),
                "use_reranker": bool(state.get("chapter_retrieval_use_reranker", False)),
            },
            tool_context,
        )
        bundles.update(result.result.data.bundles)
        return bundles
