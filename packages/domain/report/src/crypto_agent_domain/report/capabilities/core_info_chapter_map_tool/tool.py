from __future__ import annotations

from typing import Any

from crypto_agent_domain.report.tools.base import ToolResult
from crypto_agent_domain.report.tools.core.base import BaseTool
from crypto_agent_domain.report.tools.core.context import ToolExecutionContext
from crypto_agent_domain.report.tools.core.enums import ToolExposure
from .types import CoreInfoChapterMapInput, CoreInfoChapterMapOutput

CHAPTER2_CORE_INFO_MAP = {
    "aBusinessSituation": "section_2_1",
    "bNetworkTopology": "section_2_2",
    "cPhysicalEnvironmentSecurity": "section_2_3_1",
    "cNetworkCommunicationSecurity": "section_2_3_2",
    "cDeviceComputingSecurity": "section_2_3_3",
    "cApplicationDataSecurity": "section_2_3_4",
    "dSystemAssetPhysicalEnvironmentName": "section_2_4_1",
    "dSystemAssetPhysicalEnvironment": "section_2_4_1",
    "dSystemAssetSecurityFacilities": "section_2_4_2",
    "dSystemAssetPasswordProducts": "section_2_4_3",
    "dSystemAssetServers": "section_2_4_4",
    "dSystemAssetNetworkSecurityDevices": "section_2_4_5",
    "dSystemAssetDatabaseManagementSystem": "section_2_4_6",
    "dSystemAssetCriticalBusinessApplications": "section_2_4_7",
    "dSystemAssetSystemImportantData": "section_2_4_8",
    "dSystemAssetSecurityManagementDocuments": "section_2_4_9",
    "dSystemAssetPersonnelManagement": "section_2_4_10",
    "eSystemAssetPasswordServiceProvider": "section_2_5",
    "fPreviousPasswordAssessment": "section_2_7",
}


class CoreInfoChapterMapToolImpl(BaseTool[CoreInfoChapterMapInput, CoreInfoChapterMapOutput]):
    """第二章核心信息映射工具：把抽取字段归并到章节级 patch。"""

    name = "core_info_chapter_map"
    description = "Map measured system core information fields to chapter-2 state patches."
    input_model = CoreInfoChapterMapInput
    output_model = CoreInfoChapterMapOutput
    exposure = ToolExposure.INTERNAL_ONLY
    is_read_only = True
    is_concurrency_safe = True
    is_destructive = False

    async def execute(
        self,
        args: CoreInfoChapterMapInput,
        context: ToolExecutionContext,
    ) -> ToolResult[CoreInfoChapterMapOutput, ToolExecutionContext]:
        """按稳定字段映射表生成 chapter_id -> payload 的 patch。"""
        _ = context
        return ToolResult(data=CoreInfoChapterMapOutput(chapter_patch=map_core_info_to_chapter2(args.merged_info)))

    def format_result(
        self,
        args: CoreInfoChapterMapInput,
        result: ToolResult[CoreInfoChapterMapOutput, ToolExecutionContext],
        context: ToolExecutionContext,
    ) -> str:
        """内部工具文本输出只暴露映射规模，实际合并使用结构化 data。"""
        _ = args
        _ = context
        return f"chapter_patch_count={len(result.data.chapter_patch)}"


def map_core_info_to_chapter2(merged_info: dict[str, Any]) -> dict[str, dict[str, Any]]:
    """从 merged_info 中提取 `被测系统核心信息-*` 字段并映射到第二章章节。"""
    result: dict[str, dict[str, Any]] = {}
    prefix = "被测系统核心信息-"

    for raw_key, val in merged_info.items():
        if not isinstance(raw_key, str) or not raw_key.startswith(prefix):
            continue
        sub_key = raw_key[len(prefix):]
        chapter_id = CHAPTER2_CORE_INFO_MAP.get(sub_key)
        if not chapter_id:
            continue
        result.setdefault(chapter_id, {})
        result[chapter_id][sub_key] = val

    return result


CoreInfoChapterMapTool = CoreInfoChapterMapToolImpl()
CoreInfoChapterMapToolClass = CoreInfoChapterMapToolImpl
