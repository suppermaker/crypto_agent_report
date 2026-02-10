from __future__ import annotations

from typing import Awaitable, Callable, Optional

from langchain.agents.middleware.types import AgentMiddleware, ModelRequest, ModelResponse
from langchain_core.messages import AIMessage, ToolMessage


def _iter_tool_calls(msg: object) -> list[dict]:
    try:
        tool_calls = getattr(msg, "tool_calls", None)
        if isinstance(tool_calls, list) and tool_calls:
            return tool_calls
    except Exception:
        pass

    try:
        additional_kwargs = getattr(msg, "additional_kwargs", None) or {}
        if isinstance(additional_kwargs, dict):
            tool_calls = additional_kwargs.get("tool_calls")
            if isinstance(tool_calls, list) and tool_calls:
                return tool_calls
    except Exception:
        pass

    if isinstance(msg, dict):
        tool_calls = msg.get("tool_calls")
        if isinstance(tool_calls, list) and tool_calls:
            return tool_calls

    return []


def _get_tool_call_id_from_tool_message(msg: object) -> Optional[str]:
    if isinstance(msg, ToolMessage):
        return str(msg.tool_call_id) if msg.tool_call_id else None

    if isinstance(msg, dict) and str(msg.get("role") or msg.get("type") or "").lower() == "tool":
        tool_call_id = msg.get("tool_call_id")
        return str(tool_call_id) if tool_call_id else None

    return None


def _find_task_subagent_type_for_last_tool(messages: list[object]) -> Optional[str]:
    """If the last message is a tool output from `task`, return its `subagent_type`."""
    if not messages:
        return None

    tool_call_id = _get_tool_call_id_from_tool_message(messages[-1])
    if not tool_call_id:
        return None

    for m in reversed(messages):
        for tc in _iter_tool_calls(m):
            if not isinstance(tc, dict):
                continue
            if tc.get("id") != tool_call_id:
                continue
            if tc.get("name") != "task":
                return None
            args = tc.get("args") or {}
            if not isinstance(args, dict):
                return None
            subagent_type = args.get("subagent_type")
            return subagent_type if isinstance(subagent_type, str) and subagent_type else None

    return None


class CodegenMainAgentSilencerMiddleware(AgentMiddleware):
    """
    Avoid duplicate final outputs in streaming mode for code generation tasks.

    DeepAgents `task()` executes a subagent, then the *main* agent does an additional
    model call to craft the user-facing reply. With current backend streaming, the
    subagent's final answer may already be streamed to the user, and the main agent's
    follow-up reply becomes a duplicate (often re-formatted).

    This middleware short-circuits that follow-up model call when the latest tool
    result came from the configured codegen subagent(s).
    """

    def __init__(self, *, target_subagent_types: set[str]) -> None:
        self._target_subagent_types = set(filter(None, target_subagent_types))

    def _should_silence(self, messages: list[object]) -> bool:
        subagent_type = _find_task_subagent_type_for_last_tool(messages)
        return bool(subagent_type and subagent_type in self._target_subagent_types)

    def wrap_model_call(
        self,
        request: ModelRequest,
        handler: Callable[[ModelRequest], ModelResponse],
    ) -> ModelResponse:
        if self._should_silence(list(request.messages or [])):
            # Return an empty AIMessage to terminate the loop (no tool_calls) without
            # producing additional user-visible streamed content.
            return ModelResponse(result=[AIMessage(content="")])
        return handler(request)

    async def awrap_model_call(
        self,
        request: ModelRequest,
        handler: Callable[[ModelRequest], Awaitable[ModelResponse]],
    ) -> ModelResponse:
        if self._should_silence(list(request.messages or [])):
            return ModelResponse(result=[AIMessage(content="")])
        return await handler(request)

