from __future__ import annotations

from typing import Any, Callable

from crypto_agent_domain.report.tools import ScoreSummaryTool, ToolExecutionContext, ToolExecutor
from crypto_agent_domain.report.domain.report_manifest import is_deterministic_chapter
from crypto_agent_domain.report.domain.assessment_objects import build_assessment_objects


class DeterministicChapterWriter:
    def __init__(self, tool_executor: ToolExecutor, state_info_resolver: Callable[[dict[str, Any], str], dict[str, Any]]) -> None:
        self.tool_executor = tool_executor
        self.state_info_resolver = state_info_resolver

    def supports(self, chapter_id: str) -> bool:
        return is_deterministic_chapter(chapter_id)

    async def write(
        self,
        *,
        chapter_id: str,
        state: dict[str, Any],
        all_data: dict[str, Any],
        tool_context: ToolExecutionContext,
    ) -> dict[str, Any]:
        if chapter_id == "assessment_objects":
            return build_assessment_objects(state, all_data)
        state_info = self.state_info_resolver(state, chapter_id)
        result = await self.tool_executor.execute(
            ScoreSummaryTool.name,
            {"chapter_id": chapter_id, "all_data": all_data, "state_info": state_info},
            tool_context,
        )
        return result.result.data.payload
