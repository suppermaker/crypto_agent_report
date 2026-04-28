from __future__ import annotations

import asyncio
import json
from collections.abc import Awaitable, Callable
from typing import Any

from langchain_core.messages import HumanMessage, SystemMessage

from ...base import ToolResult
from ...core import BaseTool, ToolExecutionContext, ToolExposure
from ...runtime import build_default_report_client_provider
from .types import (
    StructuredInfoExtractInput,
    StructuredInfoExtractOutput,
    StructuredInfoIssue,
    StructuredPromptSpec,
)

ModelInvokeFunc = Callable[[list[Any]], Awaitable[str]]


class StructuredInfoExtractToolImpl(BaseTool[StructuredInfoExtractInput, StructuredInfoExtractOutput]):
    """结构化信息抽取工具：统一执行 chunk 抽取、合并和冲突消解。"""

    name = "structured_info_extract"
    description = "Extract structured report information from text chunks with configured prompts."
    input_model = StructuredInfoExtractInput
    output_model = StructuredInfoExtractOutput
    exposure = ToolExposure.INTERNAL_ONLY
    is_read_only = True
    is_concurrency_safe = True
    is_destructive = False

    def __init__(self, model_invoke: ModelInvokeFunc | None = None) -> None:
        self._model_invoke = model_invoke

    async def execute(
        self,
        args: StructuredInfoExtractInput,
        context: ToolExecutionContext,
    ) -> ToolResult[StructuredInfoExtractOutput, ToolExecutionContext]:
        """先逐 chunk 抽取，再基于全部 chunk 结果做一次确定入口的冲突消解。"""
        invoke = self._model_invoke or _model_invoke_from_context(context)
        chunk_results: list[dict[str, Any]] = []
        issues: list[StructuredInfoIssue] = []

        for chunk_index, text in enumerate(args.text_chunks):
            prompt_tasks = [
                _invoke_json(
                    invoke,
                    [SystemMessage(content=prompt.prompt), HumanMessage(content=text)],
                    stage="extract",
                    prompt=prompt,
                    chunk_index=chunk_index,
                )
                for prompt in args.prompts
            ]
            prompt_results = await asyncio.gather(*prompt_tasks)
            chunk_info: dict[str, Any] = {}
            for parsed, issue in prompt_results:
                if issue is not None:
                    issues.append(issue)
                    continue
                chunk_info.update(parsed)
            chunk_results.append(chunk_info)

        merged_info: dict[str, Any] = {}
        if args.conflict_resolution and args.prompts:
            merged_text = json.dumps(chunk_results, ensure_ascii=False)
            conflict_tasks = [
                _invoke_json(
                    invoke,
                    [SystemMessage(content=prompt.prompt), HumanMessage(content=merged_text)],
                    stage="conflict_resolution",
                    prompt=prompt,
                    chunk_index=None,
                )
                for prompt in args.prompts
            ]
            conflict_results = await asyncio.gather(*conflict_tasks)
            for parsed, issue in conflict_results:
                if issue is not None:
                    issues.append(issue)
                    continue
                merged_info.update(parsed)
        else:
            for chunk_info in chunk_results:
                merged_info.update(chunk_info)

        return ToolResult(
            data=StructuredInfoExtractOutput(
                chunk_results=chunk_results,
                merged_info=merged_info,
                issues=issues,
            )
        )

    def format_result(
        self,
        args: StructuredInfoExtractInput,
        result: ToolResult[StructuredInfoExtractOutput, ToolExecutionContext],
        context: ToolExecutionContext,
    ) -> str:
        """内部工具只输出规模摘要，业务合并读取结构化 data。"""
        _ = args
        _ = context
        payload = result.data
        return (
            f"chunk_count={len(payload.chunk_results)}\n"
            f"merged_field_count={len(payload.merged_info)}\n"
            f"issue_count={len(payload.issues)}"
        )


async def _invoke_json(
    invoke: ModelInvokeFunc,
    messages: list[Any],
    *,
    stage: str,
    prompt: StructuredPromptSpec,
    chunk_index: int | None,
) -> tuple[dict[str, Any], StructuredInfoIssue | None]:
    raw = await invoke(messages)
    parsed, error = parse_json_object(raw)
    if error is None:
        return parsed, None
    return {}, StructuredInfoIssue(
        stage=stage,
        prompt_path=prompt.path,
        chunk_index=chunk_index,
        message=error,
        raw_preview=str(raw)[:300],
    )


def parse_json_object(raw: str) -> tuple[dict[str, Any], str | None]:
    """解析模型返回的 JSON 对象；失败时显式返回错误原因。"""
    cleaned = strip_markdown_json(raw)
    try:
        parsed = json.loads(cleaned)
    except json.JSONDecodeError as exc:
        return {}, f"invalid_json: {exc.msg}"
    if not isinstance(parsed, dict):
        return {}, f"expected_object_got_{type(parsed).__name__}"
    return parsed, None


def strip_markdown_json(content: str) -> str:
    """仅移除常见代码围栏，不尝试猜测或改写 JSON 内容。"""
    text = str(content).strip()
    if text.startswith("```json"):
        text = text.removeprefix("```json").strip()
    elif text.startswith("```"):
        text = text.removeprefix("```").strip()
    if text.endswith("```"):
        text = text.removesuffix("```").strip()
    return text


def _model_invoke_from_context(context: ToolExecutionContext) -> ModelInvokeFunc:
    runtime_provider = context.runtime or build_default_report_client_provider()
    model = runtime_provider.build_preprocessor_llm()

    async def invoke(messages: list[Any]) -> str:
        result = await model.ainvoke(messages, config={"callbacks": []})
        return str(result.content)

    return invoke


StructuredInfoExtractTool = StructuredInfoExtractToolImpl()
StructuredInfoExtractToolClass = StructuredInfoExtractToolImpl
