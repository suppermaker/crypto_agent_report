from __future__ import annotations

import asyncio

import pytest
from langchain_core.documents import Document

from crypto_agent_domain.report.capabilities import ChapterEvidenceRetrievalToolClass
from crypto_agent_domain.report.integrations import LegacyMaterialIndexError
from crypto_agent_domain.report.tools import ToolExecutionContext, ToolExecutor, ToolRegistry


def test_chapter_evidence_retrieval_queries_all_material_sources() -> None:
    class FakeVectorRuntime:
        def embed_query(self, query: str):
            assert "密码产品" in query
            return [0.1]

        def query_by_vector(self, uri: str, query_vector: list[float], k: int):
            assert query_vector == [0.1]
            assert k == 6
            assert uri == "corpus.db"
            return [
                (Document(page_content="文件A中的产品证据", metadata={"source_id": "source-a", "segment_id": "seg-a"}), 0.9),
                (Document(page_content="文件B中的产品证据", metadata={"source_id": "source-b", "segment_id": "seg-b"}), 0.8),
            ]

    class FakeProvider:
        def build_document_vector_store_runtime(self):
            return FakeVectorRuntime()

    async def run() -> None:
        registry = ToolRegistry()
        registry.register(ChapterEvidenceRetrievalToolClass())
        result = await ToolExecutor(registry).execute(
            "chapter_evidence_retrieval",
            {
                "corpus_id": "corpus-a",
                "chapters": [
                    {
                        "chapter_id": "section_2_4_3",
                        "chapter_title": "密码产品",
                        "query_fingerprint": "fingerprint-products",
                        "requirements": [
                            {
                                "requirement_id": "products",
                                "description": "密码产品名称、型号和证书",
                                "required": True,
                            }
                        ],
                    }
                ],
                "sources": [
                    {"evidence_id": "ev-a", "source_id": "source-a", "source_ref": "file-a", "vector_ref": "corpus.db"},
                    {"evidence_id": "ev-b", "source_id": "source-b", "source_ref": "file-b", "vector_ref": "corpus.db"},
                ],
            },
            ToolExecutionContext(runtime=FakeProvider()),
        )

        bundle = result.result.data.bundles["section_2_4_3"]
        assert bundle.evidence_ids == ["ev-a", "ev-b"]
        assert bundle.requirements[0].chunks[0].source_ref == "file-a"
        assert bundle.missing_required_requirements == []

    asyncio.run(run())


def test_required_evidence_is_reported_missing() -> None:
    class FakeVectorRuntime:
        pass

    class FakeProvider:
        def build_document_vector_store_runtime(self):
            return FakeVectorRuntime()

    async def run() -> None:
        registry = ToolRegistry()
        registry.register(ChapterEvidenceRetrievalToolClass())
        result = await ToolExecutor(registry).execute(
            "chapter_evidence_retrieval",
            {
                "corpus_id": "corpus-a",
                "chapters": [
                    {
                        "chapter_id": "appendix_a_5",
                        "chapter_title": "管理制度",
                        "query_fingerprint": "fingerprint-policy",
                        "requirements": [
                            {"requirement_id": "policy", "description": "管理制度", "required": True}
                        ],
                    }
                ],
                "sources": [],
            },
            ToolExecutionContext(runtime=FakeProvider()),
        )

        assert result.result.data.bundles["appendix_a_5"].missing_required_requirements == ["policy"]

    asyncio.run(run())


def test_legacy_material_index_requires_explicit_reingestion() -> None:
    class LegacyVectorRuntime:
        def embed_query(self, query: str):
            return [0.1]

        def query_by_vector(self, uri: str, query_vector: list[float], k: int):
            return [(Document(page_content="旧索引", metadata={"chunk_index": 0}), 0.9)]

    class Provider:
        def build_document_vector_store_runtime(self):
            return LegacyVectorRuntime()

    async def run() -> None:
        registry = ToolRegistry()
        registry.register(ChapterEvidenceRetrievalToolClass())
        with pytest.raises(LegacyMaterialIndexError, match="re-ingest"):
            await ToolExecutor(registry).execute(
                "chapter_evidence_retrieval",
                {
                    "corpus_id": "legacy",
                    "chapters": [{
                        "chapter_id": "section_2_4_3",
                        "chapter_title": "密码产品",
                        "query_fingerprint": "legacy-query",
                        "requirements": [{"requirement_id": "products", "description": "密码产品"}],
                    }],
                    "sources": [{
                        "evidence_id": "ev-old",
                        "source_id": "file-old",
                        "source_ref": "file-old",
                        "vector_ref": "old.db",
                    }],
                },
                ToolExecutionContext(runtime=Provider()),
            )

    asyncio.run(run())


def test_repeated_chunk_text_has_distinct_location_bound_ids() -> None:
    class Runtime:
        def embed_query(self, query: str):
            return [0.1]

        def query_by_vector(self, uri: str, query_vector: list[float], k: int):
            return [
                (Document(page_content="重复正文", metadata={"source_id": "source-a", "segment_id": "seg-a", "char_start": 0, "char_end": 4}), 0.9),
                (Document(page_content="重复正文", metadata={"source_id": "source-a", "segment_id": "seg-b", "char_start": 20, "char_end": 24}), 0.8),
            ]

    class Provider:
        def build_document_vector_store_runtime(self):
            return Runtime()

    async def run() -> None:
        registry = ToolRegistry()
        registry.register(ChapterEvidenceRetrievalToolClass())
        result = await ToolExecutor(registry).execute(
            "chapter_evidence_retrieval",
            {
                "corpus_id": "corpus-a",
                "chapters": [{
                    "chapter_id": "section_2_4_3",
                    "chapter_title": "密码产品",
                    "query_fingerprint": "fingerprint",
                    "requirements": [{"requirement_id": "products", "description": "密码产品"}],
                }],
                "sources": [{"evidence_id": "ev-a", "source_id": "source-a", "source_ref": "file-a", "vector_ref": "corpus.db"}],
            },
            ToolExecutionContext(runtime=Provider()),
        )
        chunks = result.result.data.bundles["section_2_4_3"].requirements[0].chunks
        assert len({chunk.chunk_id for chunk in chunks}) == 2

    asyncio.run(run())
