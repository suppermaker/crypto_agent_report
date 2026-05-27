from __future__ import annotations

import json
from typing import Any

from crypto_agent_domain.report.tools.base import ToolResult
from crypto_agent_domain.report.tools.core.base import BaseTool
from crypto_agent_domain.report.tools.core.context import ToolExecutionContext
from crypto_agent_domain.report.tools.core.enums import ToolExposure
from crypto_agent_domain.report.domain.report_schema import get_schema
from .types import DependencyContextInput, DependencyContextOutput


class DependencyContextToolImpl(BaseTool[DependencyContextInput, DependencyContextOutput]):
    """writer 依赖工具：构造章节批次，并渲染依赖章节 JSON 上下文。"""

    name = "dependency_context"
    description = "Build writer execution batches and render dependency context."
    input_model = DependencyContextInput
    output_model = DependencyContextOutput
    exposure = ToolExposure.INTERNAL_ONLY
    is_read_only = True
    is_concurrency_safe = True
    is_destructive = False

    async def execute(
        self,
        args: DependencyContextInput,
        context: ToolExecutionContext,
    ) -> ToolResult[DependencyContextOutput, ToolExecutionContext]:
        """按 action 构造批次或依赖上下文。"""
        _ = context
        if args.action == "build_batches":
            batches = build_execution_batches(args.report_plan, args.dependency_map)
            return ToolResult(data=DependencyContextOutput(batches=batches))
        context_text = format_dependency_context(args.generated_data, args.dependency_ids)
        return ToolResult(data=DependencyContextOutput(context_text=context_text))

    def format_result(
        self,
        args: DependencyContextInput,
        result: ToolResult[DependencyContextOutput, ToolExecutionContext],
        context: ToolExecutionContext,
    ) -> str:
        """内部工具文本输出只呈现执行规模。"""
        _ = context
        if args.action == "build_batches":
            return f"batch_count={len(result.data.batches)}"
        return f"context_chars={len(result.data.context_text)}"


def build_execution_batches(
    report_plan: list[dict[str, Any]],
    dependency_map: dict[str, list[str]] | None = None,
) -> list[list[str]]:
    """根据章节依赖构造稳定的分层拓扑批次。"""
    dep_map = dependency_map or {}
    remaining = [chapter["id"] for chapter in report_plan]
    resolved: set[str] = set()
    batches: list[list[str]] = []

    while remaining:
        current_batch: list[str] = []
        for chapter_id in remaining:
            dep_chapters = dep_map.get(chapter_id)
            if dep_chapters is None:
                dep_chapters = list(getattr(get_schema(chapter_id), "dep_chapters", []) or [])
            if set(dep_chapters).issubset(resolved):
                current_batch.append(chapter_id)

        if not current_batch:
            unresolved = {
                chapter_id: dep_map.get(chapter_id, list(getattr(get_schema(chapter_id), "dep_chapters", []) or []))
                for chapter_id in remaining
            }
            raise ValueError(f"无法构建 Writer 批次，存在循环或缺失依赖: {unresolved}")

        batches.append(current_batch)
        resolved.update(current_batch)
        remaining = [chapter_id for chapter_id in remaining if chapter_id not in current_batch]
    return batches


def format_dependency_context(
    generated_data: dict[str, Any],
    dependency_ids: list[str],
    *,
    redacted_dependency_ids: set[str] | None = None,
) -> str:
    """把依赖章节的结构化数据渲染为 writer LLM 可读上下文。"""
    redacted = redacted_dependency_ids or set()
    parts: list[str] = []
    for dep_id in dependency_ids:
        chapter_data = generated_data.get(dep_id, {})
        if not chapter_data:
            continue
        if dep_id in redacted:
            parts.append(f"\n【参考数据：{dep_id}】\n该章节为风险/问题明细，当前章节只需要总体统计，明细已隐藏。\n")
            continue
        json_str = json.dumps(chapter_data, ensure_ascii=False, indent=2)
        parts.append(f"\n【参考数据：{dep_id}】\n```json\n{json_str}\n```\n")
    return "".join(parts)


DependencyContextTool = DependencyContextToolImpl()
DependencyContextToolClass = DependencyContextToolImpl
