from __future__ import annotations

import asyncio

from langchain_core.messages import SystemMessage

from crypto_agent_domain.report.tools import AttachmentInfoTool, ToolExecutor, build_default_tool_registry
from crypto_agent_domain.report.tools.core import ToolExecutionContext


def test_attachment_info_tool_parses_openwebui_files_and_deduplicates() -> None:
    async def run() -> None:
        registry = build_default_tool_registry()
        executor = ToolExecutor(registry)
        message = SystemMessage(
            content="""
            <openwebui_files>
            {"files": [{"id": "f1", "filename": "a.docx"}, {"id": "f2", "filename": "b.docx"}]}
            </openwebui_files>
            """
        )

        executed = await executor.execute(
            AttachmentInfoTool.name,
            {
                "messages": [message],
                "existing_files": [{"id": "f1", "filename": "a.docx"}],
            },
            ToolExecutionContext(),
        )

        assert executed.result.data.file_list == [
            {"id": "f1", "filename": "a.docx"},
            {"id": "f2", "filename": "b.docx"},
        ]
        assert executed.result.data.current_files == [{"id": "f2", "filename": "b.docx"}]

    asyncio.run(run())


def test_attachment_info_tool_records_invalid_json_blocks() -> None:
    async def run() -> None:
        registry = build_default_tool_registry()
        executor = ToolExecutor(registry)
        message = SystemMessage(content="<openwebui_files>{bad json}</openwebui_files>")

        executed = await executor.execute(
            AttachmentInfoTool.name,
            {"messages": [message], "existing_files": []},
            ToolExecutionContext(),
        )

        assert executed.result.data.file_list == []
        assert executed.result.data.current_files == []
        assert executed.result.data.parse_errors

    asyncio.run(run())


def test_attachment_info_tool_is_internal_only() -> None:
    registry = build_default_tool_registry()

    assert AttachmentInfoTool in registry.list_internal_tools()
    assert AttachmentInfoTool not in registry.list_public_tools()
