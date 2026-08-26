from __future__ import annotations

import asyncio
import hashlib
import os
from collections.abc import Callable
from typing import Any

from crypto_agent_domain.report.tools.base import ToolResult
from crypto_agent_domain.report.tools.core.base import BaseTool
from crypto_agent_domain.report.tools.core.context import ToolExecutionContext
from crypto_agent_domain.report.tools.core.enums import ToolExposure
from crypto_agent_domain.report.integrations import build_default_report_client_provider
from .types import DocumentEmbeddingFailure, DocumentEmbeddingInput, DocumentEmbeddingOutput

EmbeddingFunc = Callable[[str, str], str]


class DocumentEmbeddingToolImpl(BaseTool[DocumentEmbeddingInput, DocumentEmbeddingOutput]):
    """文档向量化工具：把已解析文件内容写入本地 Milvus 向量库。"""

    name = "document_embedding"
    description = "Embed resolved document contents into per-file vector stores."
    input_model = DocumentEmbeddingInput
    output_model = DocumentEmbeddingOutput
    exposure = ToolExposure.INTERNAL_ONLY
    is_read_only = False
    is_concurrency_safe = False
    is_destructive = False

    def __init__(self, embedding_func: EmbeddingFunc | None = None) -> None:
        self._embedding_func = embedding_func

    async def execute(
        self,
        args: DocumentEmbeddingInput,
        context: ToolExecutionContext,
    ) -> ToolResult[DocumentEmbeddingOutput, ToolExecutionContext]:
        """筛选可向量化文件，并并发执行 embedding 任务。"""
        os.makedirs(args.data_dir, exist_ok=True)
        embedding_func = self._embedding_func or _embedding_func_from_context(context)
        uris = list(args.existing_uris)
        tasks = []
        task_metadata: list[tuple[str, str]] = []

        for file_info in args.files:
            prepared = _prepare_embedding_task(file_info, args.data_dir, uris, args.index_version)
            if prepared is None:
                continue
            file_id, uri, content = prepared
            tasks.append(asyncio.to_thread(embedding_func, uri, content))
            task_metadata.append((file_id, uri))

        embedded_files: list[dict[str, str]] = []
        failures: list[DocumentEmbeddingFailure] = []
        if tasks:
            results = await asyncio.gather(*tasks, return_exceptions=True)
            for (file_id, uri), result in zip(task_metadata, results):
                if isinstance(result, Exception):
                    failures.append(DocumentEmbeddingFailure(file_id=file_id, uri=uri, error=str(result)))
                    continue
                embedded_uri = str(result)
                uris.append(embedded_uri)
                embedded_files.append({"file_id": file_id, "uri": embedded_uri})

        return ToolResult(
            data=DocumentEmbeddingOutput(
                file_vector_uri=uris,
                embedded_files=embedded_files,
                failures=failures,
                index_version=args.index_version,
            )
        )

    def format_result(
        self,
        args: DocumentEmbeddingInput,
        result: ToolResult[DocumentEmbeddingOutput, ToolExecutionContext],
        context: ToolExecutionContext,
    ) -> str:
        """内部工具文本输出只呈现执行规模，状态合并使用结构化 data。"""
        _ = args
        _ = context
        payload = result.data
        return f"embedded_count={len(payload.embedded_files)}\nfailure_count={len(payload.failures)}"


def _prepare_embedding_task(
    file_info: dict[str, Any],
    data_dir: str,
    existing_uris: list[str],
    index_version: str,
) -> tuple[str, str, str] | None:
    """从文件详情中提取 file_id、目标 uri 和正文内容。"""
    if not file_info or not isinstance(file_info, dict):
        return None
    file_id = file_info.get("id")
    if not file_id:
        return None
    data = file_info.get("data")
    if not isinstance(data, dict):
        return None
    content = data.get("content")
    if content is None:
        return None
    content_text = str(content)
    content_hash = hashlib.sha256(content_text.encode("utf-8")).hexdigest()[:16]
    uri = os.path.join(data_dir, f"{str(file_id)[:12]}_{content_hash}_{index_version}")
    if uri in existing_uris or f"{uri}.db" in existing_uris:
        return None
    return str(file_id), uri, content_text


def _embedding_func_from_context(context: ToolExecutionContext) -> EmbeddingFunc:
    runtime_provider = context.runtime or build_default_report_client_provider()
    vector_runtime = runtime_provider.build_document_vector_store_runtime()
    return vector_runtime.embed


DocumentEmbeddingTool = DocumentEmbeddingToolImpl()
DocumentEmbeddingToolClass = DocumentEmbeddingToolImpl
