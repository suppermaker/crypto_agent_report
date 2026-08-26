from __future__ import annotations

from crypto_agent_domain.report.tools.base import ToolResult
from crypto_agent_domain.report.tools.core.base import BaseTool
from crypto_agent_domain.report.tools.core.context import ToolExecutionContext
from crypto_agent_domain.report.tools.core.enums import ToolExposure
from crypto_agent_domain.report.domain.score_summary.quantitative import calculate_5_2_summary
from .types import ScoreSummaryInput, ScoreSummaryOutput


class ScoreSummaryToolImpl(BaseTool[ScoreSummaryInput, ScoreSummaryOutput]):
    """writer 纯计算章节工具：封装不需要 LLM 的章节汇总算法。"""

    name = "score_summary"
    description = "Run deterministic writer score/summary calculations."
    input_model = ScoreSummaryInput
    output_model = ScoreSummaryOutput
    exposure = ToolExposure.INTERNAL_ONLY
    is_read_only = True
    is_concurrency_safe = True
    is_destructive = False

    async def execute(
        self,
        args: ScoreSummaryInput,
        context: ToolExecutionContext,
    ) -> ToolResult[ScoreSummaryOutput, ToolExecutionContext]:
        """按 chapter_id 分发到既有确定性计算函数。"""
        _ = context
        payload = calculate_writer_summary(args.chapter_id, args.all_data, args.state_info)
        return ToolResult(data=ScoreSummaryOutput(chapter_id=args.chapter_id, payload=payload))

    def format_result(
        self,
        args: ScoreSummaryInput,
        result: ToolResult[ScoreSummaryOutput, ToolExecutionContext],
        context: ToolExecutionContext,
    ) -> str:
        """内部工具文本输出只呈现章节和 payload 规模。"""
        _ = args
        _ = context
        return f"chapter_id={result.data.chapter_id}\npayload_keys={len(result.data.payload)}"


def calculate_writer_summary(
    chapter_id: str,
    all_data: dict,
    state_info: dict,
) -> dict:
    """调用迁移后的 writer 确定性算法，集中管理纯计算章节分发。"""
    if chapter_id == "section_5_2":
        return calculate_5_2_summary(all_data)
    if chapter_id == "system_info_table":
        from crypto_agent_domain.report.domain.score_summary.algorithms import build_system_info_table
        return build_system_info_table(state_info)
    if chapter_id == "section_3_1_3":
        from crypto_agent_domain.report.domain.score_summary.chapter_3_calculator import calculate_chapter_3_data
        return calculate_chapter_3_data(all_data)
    if chapter_id == "section_7":
        from crypto_agent_domain.report.domain.score_summary.algorithms import calculate_7_summary
        return calculate_7_summary(all_data, state_info)
    if chapter_id == "front_overall_3_1":
        from crypto_agent_domain.report.domain.score_summary.algorithms import calculate_front_overall_3_1
        return calculate_front_overall_3_1(all_data, state_info)
    if chapter_id == "front_overall_3_10":
        from crypto_agent_domain.report.domain.score_summary.algorithms import calculate_front_overall_3_10
        return calculate_front_overall_3_10(all_data, state_info)
    raise ValueError(f"unsupported score summary chapter: {chapter_id}")


ScoreSummaryTool = ScoreSummaryToolImpl()
ScoreSummaryToolClass = ScoreSummaryToolImpl
