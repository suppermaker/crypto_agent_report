from __future__ import annotations

import asyncio

from crypto_agent_domain.report.tools import CoreInfoChapterMapTool, ToolExecutor, build_default_tool_registry
from crypto_agent_domain.report.tools.core import ToolExecutionContext


def test_core_info_chapter_map_tool_builds_chapter_patch() -> None:
    async def run() -> None:
        registry = build_default_tool_registry()
        executor = ToolExecutor(registry)

        executed = await executor.execute(
            CoreInfoChapterMapTool.name,
            {
                "merged_info": {
                    "被测系统核心信息-aBusinessSituation": "业务情况",
                    "被测系统核心信息-dSystemAssetServers": [{"name": "server-1"}],
                    "其他字段": "ignore",
                }
            },
            ToolExecutionContext(),
        )

        assert executed.result.data.chapter_patch == {
            "section_2_1": {"aBusinessSituation": "业务情况"},
            "section_2_4_4": {"dSystemAssetServers": [{"name": "server-1"}]},
        }
        assert "chapter_patch_count=2" == executed.formatted

    asyncio.run(run())


def test_core_info_chapter_map_tool_is_internal_only() -> None:
    registry = build_default_tool_registry()

    assert CoreInfoChapterMapTool in registry.list_internal_tools()
    assert CoreInfoChapterMapTool not in registry.list_public_tools()
