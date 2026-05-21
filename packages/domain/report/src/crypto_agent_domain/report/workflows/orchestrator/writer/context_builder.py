from __future__ import annotations

import json
from typing import Any

from crypto_agent_domain.report.tools import DependencyContextTool, ImageSessionReadTool, ToolExecutionContext, ToolExecutor

from ..lifecycle import ReportSession
from ..services.planning import require_chapter_schema, slice_chapter_key_info


class WriterContextBuilder:
    def __init__(self, tool_executor: ToolExecutor) -> None:
        self.tool_executor = tool_executor

    async def build(
        self,
        *,
        chapter_id: str,
        session: ReportSession,
        state: dict[str, Any],
        all_data: dict[str, Any],
        dependency_context_cache: dict[tuple[str, ...], str],
        tool_context: ToolExecutionContext,
    ) -> str:
        schema = require_chapter_schema(chapter_id)
        sliced_info = slice_chapter_key_info(state, chapter_id)
        context_parts = [f"【基本信息】\n{json.dumps(sliced_info, ensure_ascii=False)}\n"]

        if schema.dep_chapters:
            cache_key = tuple(schema.dep_chapters)
            dependency_text = dependency_context_cache.get(cache_key)
            if dependency_text is None:
                dependency_result = await self.tool_executor.execute(
                    DependencyContextTool.name,
                    {
                        "action": "format_context",
                        "generated_data": all_data,
                        "dependency_ids": list(schema.dep_chapters),
                    },
                    tool_context,
                )
                dependency_text = dependency_result.result.data.context_text
                dependency_context_cache[cache_key] = dependency_text
            if dependency_text:
                context_parts.append(dependency_text)

        if schema.dep_pictures:
            picture_result = await self.tool_executor.execute(
                ImageSessionReadTool.name,
                {"thread_id": session.thread_id, "picture_vars": list(schema.dep_pictures)},
                tool_context,
            )
            picture_context = picture_result.result.data.context_text
            if picture_context:
                context_parts.append("\n【图片证据说明】\n" + picture_context + "\n")
        return "".join(context_parts)
