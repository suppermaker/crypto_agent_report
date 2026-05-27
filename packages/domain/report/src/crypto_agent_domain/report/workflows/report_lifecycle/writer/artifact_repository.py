from __future__ import annotations

from typing import Any

from crypto_agent_domain.report.tools import ToolExecutionContext, ToolExecutor, WriterArtifactStoreTool

from ..lifecycle import ReportSession


class WriterArtifactRepository:
    def __init__(self, tool_executor: ToolExecutor) -> None:
        self.tool_executor = tool_executor

    async def initialize(
        self,
        *,
        session: ReportSession,
        generated_data_path: str | None,
        writer_output_dir: str | None,
        force_clear: bool,
        initial_generated_data: dict[str, Any],
        context: ToolExecutionContext,
    ) -> tuple[str, dict[str, Any]]:
        if generated_data_path:
            load_result = await self.tool_executor.execute(
                WriterArtifactStoreTool.name,
                {"action": "load", "path": generated_data_path},
                context,
            )
            path = load_result.result.data.path
            generated_data = dict(load_result.result.data.payload)
        else:
            init_result = await self.tool_executor.execute(
                WriterArtifactStoreTool.name,
                {
                    "action": "init",
                    "thread_id": session.thread_id,
                    "output_dir": writer_output_dir,
                    "force_clear": force_clear,
                },
                context,
            )
            path = init_result.result.data.path
            generated_data = dict(init_result.result.data.payload)

        if initial_generated_data:
            generated_data.update(initial_generated_data)
            await self.save(path=path, payload=generated_data, context=context)
        return path, generated_data

    async def save(self, *, path: str, payload: dict[str, Any], context: ToolExecutionContext) -> None:
        await self.tool_executor.execute(
            WriterArtifactStoreTool.name,
            {"action": "save", "path": path, "payload": payload},
            context,
        )
