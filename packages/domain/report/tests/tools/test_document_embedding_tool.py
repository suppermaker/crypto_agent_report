from __future__ import annotations

import asyncio
import hashlib
from pathlib import Path

from crypto_agent_domain.report.tools import DocumentEmbeddingToolClass, ToolExecutor
from crypto_agent_domain.report.tools.core import ToolExecutionContext, ToolRegistry
from crypto_agent_domain.report.domain.report_retrieval import build_material_corpus_id
from crypto_agent_domain.report.integrations import report_vector_index_version


def test_document_embedding_tool_embeds_new_files(tmp_path: Path) -> None:
    def fake_embedding(uri: str, content: str) -> str:
        assert content == "正文"
        return f"{uri}.db"

    async def run() -> None:
        tool = DocumentEmbeddingToolClass(embedding_func=fake_embedding)
        registry = ToolRegistry()
        registry.register(tool)
        executor = ToolExecutor(registry)

        executed = await executor.execute(
            tool.name,
            {
                "files": [{"id": "abcdef1234567890", "data": {"content": "正文"}}],
                "existing_uris": [],
                "data_dir": str(tmp_path),
            },
            ToolExecutionContext(),
        )

        content_hash = hashlib.sha256("正文".encode("utf-8")).hexdigest()[:16]
        expected_uri = str(tmp_path / f"abcdef123456_{content_hash}_{report_vector_index_version()}")
        assert executed.result.data.file_vector_uri == [f"{expected_uri}.db"]
        assert executed.result.data.embedded_files == [{"file_id": "abcdef1234567890", "uri": f"{expected_uri}.db"}]
        assert executed.result.data.failures == []

    asyncio.run(run())


def test_document_embedding_tool_records_embedding_failures(tmp_path: Path) -> None:
    def failing_embedding(uri: str, content: str) -> str:
        _ = uri
        _ = content
        raise RuntimeError("embed failed")

    async def run() -> None:
        tool = DocumentEmbeddingToolClass(embedding_func=failing_embedding)
        registry = ToolRegistry()
        registry.register(tool)
        executor = ToolExecutor(registry)

        executed = await executor.execute(
            tool.name,
            {
                "files": [{"id": "file-a", "data": {"content": "正文"}}],
                "existing_uris": [],
                "data_dir": str(tmp_path),
            },
            ToolExecutionContext(),
        )

        assert executed.result.data.file_vector_uri == []
        assert len(executed.result.data.failures) == 1
        assert executed.result.data.failures[0].file_id == "file-a"

    asyncio.run(run())


def test_document_embedding_tool_uses_runtime_provider_when_no_function_is_injected(tmp_path: Path) -> None:
    class FakeVectorRuntime:
        def embed(self, uri: str, content: str) -> str:
            assert content == "正文"
            return f"{uri}.db"

    class FakeRuntimeProvider:
        def build_document_vector_store_runtime(self) -> FakeVectorRuntime:
            return FakeVectorRuntime()

    async def run() -> None:
        tool = DocumentEmbeddingToolClass()
        registry = ToolRegistry()
        registry.register(tool)
        executor = ToolExecutor(registry)

        executed = await executor.execute(
            tool.name,
            {
                "files": [{"id": "runtime-file", "data": {"content": "正文"}}],
                "existing_uris": [],
                "data_dir": str(tmp_path),
            },
            ToolExecutionContext(runtime=FakeRuntimeProvider()),
        )

        content_hash = hashlib.sha256("正文".encode("utf-8")).hexdigest()[:16]
        expected_uri = str(tmp_path / f"runtime-file_{content_hash}_{report_vector_index_version()}")
        assert executed.result.data.file_vector_uri == [f"{expected_uri}.db"]

    asyncio.run(run())


def test_material_corpus_id_is_bound_to_identity_and_content() -> None:
    files = [{"id": "a", "filename": "a.txt", "data": {"content": "材料正文"}}]

    index_version = report_vector_index_version()
    corpus_id = build_material_corpus_id(
        owner_user_id="user-a", thread_id="thread-a", files=files, index_version=index_version
    )

    assert corpus_id == build_material_corpus_id(
        owner_user_id="user-a", thread_id="thread-a", files=files, index_version=index_version
    )
    assert corpus_id != build_material_corpus_id(
        owner_user_id="user-b", thread_id="thread-a", files=files, index_version=index_version
    )
    assert corpus_id != build_material_corpus_id(
        owner_user_id="user-a", thread_id="thread-a", files=files, index_version="new-index-version"
    )


def test_document_embedding_uri_changes_when_file_content_changes(tmp_path: Path) -> None:
    seen_uris: list[str] = []

    def fake_embedding(uri: str, content: str) -> str:
        _ = content
        seen_uris.append(uri)
        return f"{uri}.db"

    async def run() -> None:
        registry = ToolRegistry()
        registry.register(DocumentEmbeddingToolClass(embedding_func=fake_embedding))
        executor = ToolExecutor(registry)
        first = await executor.execute(
            "document_embedding",
            {"files": [{"id": "same-file", "data": {"content": "版本一"}}], "data_dir": str(tmp_path)},
            ToolExecutionContext(),
        )
        await executor.execute(
            "document_embedding",
            {
                "files": [{"id": "same-file", "data": {"content": "版本二"}}],
                "existing_uris": first.result.data.file_vector_uri,
                "data_dir": str(tmp_path),
            },
            ToolExecutionContext(),
        )

        assert len(seen_uris) == 2
        assert seen_uris[0] != seen_uris[1]

    asyncio.run(run())
