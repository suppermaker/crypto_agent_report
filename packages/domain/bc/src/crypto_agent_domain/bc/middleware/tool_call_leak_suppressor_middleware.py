from __future__ import annotations

import re
from typing import Awaitable, Callable

from langchain.agents.middleware.types import AgentMiddleware, ModelRequest, ModelResponse
from langchain_core.messages import AIMessage


_LEAK_RE = re.compile(
    r"(?is)^\s*(description|subagent_type)\s*:\s*.+$|subagent_type\s*:\s*block_chain\\s+research\\s+Agent"
)


def _looks_like_tool_call_leak(text: str) -> bool:
    if not text:
        return False
    s = text.strip()
    if not s:
        return False
    # Typical patched tool call serialization that should not be shown to the user.
    if _LEAK_RE.search(s):
        return True
    return False


def _has_tool_calls(msg: AIMessage) -> bool:
    try:
        if getattr(msg, "tool_calls", None):
            return True
    except Exception:
        pass
    try:
        ak = getattr(msg, "additional_kwargs", None) or {}
        if isinstance(ak, dict) and ak.get("tool_calls"):
            return True
    except Exception:
        pass
    return False


class ToolCallLeakSuppressorMiddleware(AgentMiddleware):
    """
    Suppress accidental leakage of tool-call arguments (e.g., description/subagent_type)
    in the assistant-visible content stream.

    Some model/tool-call patching stacks may serialize tool calls into message content
    before converting them into structured tool calls. This middleware keeps tool_calls
    intact but clears the user-facing content.
    """

    def wrap_model_call(
        self,
        request: ModelRequest,
        handler: Callable[[ModelRequest], ModelResponse],
    ):
        resp = handler(request)

        # Handler may return AIMessage directly.
        if isinstance(resp, AIMessage):
            if _has_tool_calls(resp) and _looks_like_tool_call_leak(str(resp.content or "")):
                return resp.copy(update={"content": ""})
            return resp

        if not isinstance(resp, ModelResponse):
            return resp

        if not resp.result:
            return resp

        first = resp.result[0]
        if isinstance(first, AIMessage) and _has_tool_calls(first):
            if _looks_like_tool_call_leak(str(first.content or "")):
                cleaned = first.copy(update={"content": ""})
                return ModelResponse(result=[cleaned], structured_response=resp.structured_response)
        return resp

    async def awrap_model_call(
        self,
        request: ModelRequest,
        handler: Callable[[ModelRequest], Awaitable[ModelResponse]],
    ):
        resp = await handler(request)

        if isinstance(resp, AIMessage):
            if _has_tool_calls(resp) and _looks_like_tool_call_leak(str(resp.content or "")):
                return resp.copy(update={"content": ""})
            return resp

        if not isinstance(resp, ModelResponse):
            return resp

        if not resp.result:
            return resp

        first = resp.result[0]
        if isinstance(first, AIMessage) and _has_tool_calls(first):
            if _looks_like_tool_call_leak(str(first.content or "")):
                cleaned = first.copy(update={"content": ""})
                return ModelResponse(result=[cleaned], structured_response=resp.structured_response)
        return resp
