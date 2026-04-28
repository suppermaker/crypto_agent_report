from __future__ import annotations

import asyncio
from pathlib import Path

from crypto_agent_domain.report.tools import DocumentEmbeddingToolClass, ToolExecutor
from crypto_agent_domain.report.tools.core import ToolExecutionContext, ToolRegistry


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

        expected_uri = str(tmp_path / "abcdef123456")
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

        expected_uri = str(tmp_path / "runtime-file")
        assert executed.result.data.file_vector_uri == [f"{expected_uri}.db"]

    asyncio.run(run())
