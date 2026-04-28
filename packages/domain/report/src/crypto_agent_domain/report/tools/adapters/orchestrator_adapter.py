from __future__ import annotations

from typing import Any

from langchain_core.runnables import RunnableConfig

from ..core import DefaultOrchestratorContextProvider, ExecutedToolCall, ToolExecutor


class OrchestratorToolAdapter:
    """供 LangGraph/LangChain orchestrator 工具包装层使用的适配器。

    adapter 是唯一应该感知 RunnableConfig 与 InjectedState 的层。
    它负责构造 ToolExecutionContext、补齐运行时参数，然后把真实工具调用
    交给 ToolExecutor。
    """

    def __init__(
        self,
        executor: ToolExecutor,
        context_provider: DefaultOrchestratorContextProvider | None = None,
        session_store: Any | None = None,
    ) -> None:
        self.executor = executor
        self.context_provider = context_provider or DefaultOrchestratorContextProvider()
        self.session_store = session_store

    async def execute(
        self,
        tool_name: str,
        raw_args: dict[str, Any],
        *,
        config: RunnableConfig | dict[str, Any] | None = None,
        state: dict[str, Any] | None = None,
    ) -> ExecutedToolCall:
        """构造上下文、注入 session store、补齐参数，再执行工具。"""
        context = await self.context_provider.build_context(config, state, raw_args)
        if self.session_store is not None:
            context.session_store = self.session_store
        hydrated_args = self.context_provider.hydrate_args(tool_name, raw_args, context)
        return await self.executor.execute(tool_name, hydrated_args, context)
