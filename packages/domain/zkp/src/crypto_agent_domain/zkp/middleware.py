"""ZKP 领域中间件。

提供自定义中间件来处理 ZKP Agent 的特定需求。
"""
import logging
from typing import Any

from langchain.agents.middleware import AgentMiddleware, AgentState
from langgraph.runtime import Runtime
from langgraph.types import Overwrite

from crypto_agent_domain.zkp.patches import filter_empty_tool_calls

logger = logging.getLogger(__name__)


class FilterEmptyToolCallsMiddleware(AgentMiddleware):
    """过滤空名称工具调用的中间件。
    
    AI 模型（特别是 Qwen3）有时会生成空名称的工具调用，
    这会导致 ToolNode 返回错误消息而不是正确执行工具。
    
    此中间件在 agent 运行之前过滤掉这些无效的工具调用，
    防止出现 "Error:  is not a valid tool" 的循环错误。
    """

    def before_agent(
        self, state: AgentState, runtime: Runtime[Any]
    ) -> dict[str, Any] | None:
        """在 agent 运行之前过滤空的工具调用。"""
        messages = state.get("messages", [])
        if not messages:
            return None

        filtered_messages = filter_empty_tool_calls(messages)
        
        # 只有当消息被修改时才返回更新
        if len(filtered_messages) != len(messages):
            logger.info(
                f"[FilterEmptyToolCallsMiddleware] Filtered messages: "
                f"{len(messages)} -> {len(filtered_messages)}"
            )
            return {"messages": Overwrite(filtered_messages)}
        
        # 检查是否有消息的 tool_calls 被修改
        for orig, filtered in zip(messages, filtered_messages):
            if hasattr(orig, 'tool_calls') and hasattr(filtered, 'tool_calls'):
                if len(getattr(orig, 'tool_calls', [])) != len(getattr(filtered, 'tool_calls', [])):
                    return {"messages": Overwrite(filtered_messages)}
        
        return None
