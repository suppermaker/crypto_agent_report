from langchain.agents.middleware.types import AgentMiddleware, ToolCallRequest
from crypto_agent_domain.bc.middleware.task_context_injector import _extract_solidity_like_text, _find_best_payload
from langchain_core.messages import ToolMessage
from langgraph.types import Command

class RobustTaskContextInjectorMiddleware(AgentMiddleware):
    """
    DeepAgents delegates to subagents via `task(description=...)` (single message).
    Ensure the user's original Solidity/code payload is injected into the description
    so vuln tools always receive the source.
    """

    _MARKER = "【用户原始输入（请勿总结/省略，包含待测合约源码）】"

    def __init__(self, *, target_subagent_types: set[str]) -> None:
        self._target_subagent_types = set(target_subagent_types)

    def _maybe_inject(self, request: ToolCallRequest) -> ToolCallRequest:
        tool_call = request.tool_call or {}
        if tool_call.get("name") != "task":
            return request

        args = tool_call.get("args") or {}
        subagent_type = args.get("subagent_type")
        if not subagent_type or subagent_type not in self._target_subagent_types:
            return request

        state = request.state if isinstance(request.state, dict) else {}
        messages = state.get("messages") or []
        if not isinstance(messages, list) or not messages:
            return request

        description = args.get("description") or ""
        if isinstance(description, str) and self._MARKER in description:
            return request

        payload = _find_best_payload(messages)
        if not payload:
            return request

        extracted = _extract_solidity_like_text(payload)
        if not extracted:
            return request

        if isinstance(description, str) and extracted in description:
            return request

        injected_description = (
            f"{description}\n\n"
            f"{self._MARKER}\n"
            "```solidity\n"
            f"{extracted}\n"
            "```\n"
        ).strip()

        modified_call = {
            **tool_call,
            "args": {
                **args,
                "description": injected_description,
            },
        }
        return request.override(tool_call=modified_call)

    def wrap_tool_call(
        self, request: ToolCallRequest, handler
    ) -> ToolMessage | Command:
        return handler(self._maybe_inject(request))

    async def awrap_tool_call(
        self, request: ToolCallRequest, handler
    ) -> ToolMessage | Command:
        return await handler(self._maybe_inject(request))
