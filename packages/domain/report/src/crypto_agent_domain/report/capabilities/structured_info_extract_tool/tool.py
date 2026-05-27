from __future__ import annotations

import asyncio
import json
import logging
import os
from collections.abc import Awaitable, Callable
from typing import Any

from langchain_core.messages import HumanMessage, SystemMessage

from crypto_agent_domain.report.tools.base import ToolResult
from crypto_agent_domain.report.tools.core.base import BaseTool
from crypto_agent_domain.report.tools.core.context import ToolExecutionContext
from crypto_agent_domain.report.tools.core.enums import ToolExposure
from crypto_agent_domain.report.integrations import build_default_report_client_provider, retry_model_request
from .types import (
    StructuredInfoExtractInput,
    StructuredInfoExtractOutput,
    StructuredInfoIssue,
    StructuredPromptSpec,
)

ModelInvokeFunc = Callable[[list[Any]], Awaitable[str]]
LOGGER = logging.getLogger("crypto_agent.report.structured_extract")
DEFAULT_MAX_MODEL_CONCURRENCY = 2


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
        semaphore = asyncio.Semaphore(_max_model_concurrency())
        chunk_results: list[dict[str, Any]] = []
        issues: list[StructuredInfoIssue] = []
        prompt_groups = _group_structured_prompts(args.prompts, args.max_prompts_per_call)

        for chunk_index, text in enumerate(args.text_chunks):
            prompt_tasks = [
                _invoke_json_bounded(
                    semaphore,
                    invoke,
                    [SystemMessage(content=_combined_prompt(group)), HumanMessage(content=text)],
                    stage="extract",
                    prompt_path=_prompt_group_path(group),
                    chunk_index=chunk_index,
                )
                for group in prompt_groups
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
        if args.conflict_resolution and prompt_groups:
            merged_text = json.dumps(chunk_results, ensure_ascii=False)
            conflict_tasks = [
                _invoke_json_bounded(
                    semaphore,
                    invoke,
                    [SystemMessage(content=_combined_prompt(group)), HumanMessage(content=merged_text)],
                    stage="conflict_resolution",
                    prompt_path=_prompt_group_path(group),
                    chunk_index=None,
                )
                for group in prompt_groups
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


async def _invoke_json_bounded(
    semaphore: asyncio.Semaphore,
    invoke: ModelInvokeFunc,
    messages: list[Any],
    *,
    stage: str,
    prompt_path: str,
    chunk_index: int | None,
) -> tuple[dict[str, Any], StructuredInfoIssue | None]:
    async with semaphore:
        return await _invoke_json(
            invoke,
            messages,
            stage=stage,
            prompt_path=prompt_path,
            chunk_index=chunk_index,
        )


async def _invoke_json(
    invoke: ModelInvokeFunc,
    messages: list[Any],
    *,
    stage: str,
    prompt_path: str,
    chunk_index: int | None,
) -> tuple[dict[str, Any], StructuredInfoIssue | None]:
    try:
        raw = await retry_model_request(
            lambda: invoke(messages),
            operation_name=f"structured_extract:{stage}:{prompt_path}",
            logger=LOGGER,
        )
    except Exception as exc:
        preview = str(exc) or repr(exc)
        LOGGER.exception(
            "[structured_extract] model invocation failed stage=%s prompt=%s chunk=%s",
            stage,
            prompt_path,
            chunk_index,
        )
        return {}, StructuredInfoIssue(
            stage=stage,
            prompt_path=prompt_path,
            chunk_index=chunk_index,
            message=f"model_invoke_failed:{exc.__class__.__name__}",
            raw_preview=preview[:300],
        )
    parsed, error = parse_json_object(raw)
    if error is None:
        return parsed, None
    return {}, StructuredInfoIssue(
        stage=stage,
        prompt_path=prompt_path,
        chunk_index=chunk_index,
        message=error,
        raw_preview=str(raw)[:300],
    )


def _group_structured_prompts(
    prompts: list[StructuredPromptSpec],
    max_prompts_per_call: int,
) -> list[list[StructuredPromptSpec]]:
    return [prompts[index : index + max_prompts_per_call] for index in range(0, len(prompts), max_prompts_per_call)]


def _combined_prompt(prompts: list[StructuredPromptSpec]) -> str:
    if len(prompts) == 1:
        return prompts[0].prompt
    sections = [
        "请一次性完成以下多个信息抽取任务，并把所有命中的字段合并为一个 JSON 对象输出。",
        "若某个任务没有命中字段，不要为该任务输出占位字段。",
    ]
    for prompt in prompts:
        sections.append(f"\n【抽取任务：{prompt.path}】\n{prompt.prompt}")
    return "\n".join(sections)


def _prompt_group_path(prompts: list[StructuredPromptSpec]) -> str:
    if len(prompts) == 1:
        return prompts[0].path
    return "+".join(prompt.path for prompt in prompts)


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


def _max_model_concurrency() -> int:
    raw_value = os.getenv("REPORT_PREPROCESSOR_MAX_CONCURRENCY")
    if raw_value is None or not raw_value.strip():
        return DEFAULT_MAX_MODEL_CONCURRENCY
    try:
        value = int(raw_value)
    except ValueError as exc:
        raise ValueError("REPORT_PREPROCESSOR_MAX_CONCURRENCY must be an integer.") from exc
    if value <= 0:
        raise ValueError("REPORT_PREPROCESSOR_MAX_CONCURRENCY must be greater than 0.")
    return value


def _model_invoke_from_context(context: ToolExecutionContext) -> ModelInvokeFunc:
    runtime_provider = context.runtime or build_default_report_client_provider()
    model = runtime_provider.build_preprocessor_llm()

    async def invoke(messages: list[Any]) -> str:
        result = await model.ainvoke(messages, config={"callbacks": []})
        return str(result.content)

    return invoke


StructuredInfoExtractTool = StructuredInfoExtractToolImpl()
StructuredInfoExtractToolClass = StructuredInfoExtractToolImpl
