from __future__ import annotations

import re
from typing import Any

from langchain.agents.middleware.types import AgentMiddleware, ToolCallRequest
from langchain_core.messages import BaseMessage, ToolMessage
from langgraph.types import Command

_SOLIDITY_FENCE_RE = re.compile(
    r"```(?:solidity)?\s*\n(?P<body>.*?)```", flags=re.IGNORECASE | re.DOTALL
)
_ANY_FENCE_RE = re.compile(r"```[a-zA-Z0-9_-]*\s*\n(?P<body>.*?)```", flags=re.DOTALL)


def _message_text(message: Any) -> str | None:
    if message is None:
        return None
    if isinstance(message, dict):
        content = message.get("content")
        if content is None:
            return None
        if isinstance(content, str):
            return content
        return str(content)
    if isinstance(message, BaseMessage):
        return message.text
    text = getattr(message, "text", None)
    if isinstance(text, str):
        return text
    content = getattr(message, "content", None)
    if isinstance(content, str):
        return content
    return None


def _is_human_message(message: Any) -> bool:
    if isinstance(message, dict):
        return message.get("role") in {"user", "human"}
    msg_type = getattr(message, "type", None)
    return msg_type == "human"


def _looks_like_solidity(text: str) -> bool:
    lowered = text.lower()
    if "```solidity" in lowered:
        return True
    if "pragma solidity" in lowered:
        return True
    if re.search(r"\bcontract\s+\w+", text):
        return True
    return False


def _extract_solidity_like_text(text: str) -> str:
    if not text:
        return text

    m = _SOLIDITY_FENCE_RE.search(text)
    if m:
        return m.group("body").strip()

    blocks = _ANY_FENCE_RE.findall(text)
    if blocks:
        return max((b.strip() for b in blocks), key=len, default=text.strip())

    pragma_idx = text.lower().find("pragma solidity")
    contract_idx = text.find("contract ")
    start_idx = -1
    if pragma_idx != -1:
        start_idx = pragma_idx
    elif contract_idx != -1:
        start_idx = contract_idx
    if start_idx != -1:
        return text[start_idx:].strip()

    return text.strip()


def _find_best_payload(messages: list[Any]) -> str | None:
    # Prefer the most recent human message that looks like Solidity/code.
    last_human_text: str | None = None
    for message in reversed(messages):
        if not _is_human_message(message):
            continue
        text = _message_text(message)
        if not text:
            continue
        if last_human_text is None:
            last_human_text = text
        if _looks_like_solidity(text):
            return text

    # Fallback: use the most recent message (any role) that looks like Solidity/code.
    for message in reversed(messages):
        text = _message_text(message)
        if not text:
            continue
        if _looks_like_solidity(text):
            return text

    return last_human_text or _message_text(messages[-1])


class TaskContextInjectorMiddleware(AgentMiddleware):
    """
    DeepAgents SubAgentMiddleware spawns subagents with a single HumanMessage whose
    content is `task(description=...)`. This middleware injects the user's original
    Solidity/code payload into that description to avoid losing it during delegation.
    """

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
        if _looks_like_solidity(description):
            return request

        payload = _find_best_payload(messages)
        if not payload:
            return request

        extracted = _extract_solidity_like_text(payload)
        if extracted and extracted in description:
            return request

        injected_description = (
            f"{description}\n\n"
            "【用户原始输入（请勿总结/省略，包含待测合约源码）】\n"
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
        self,
        request: ToolCallRequest,
        handler,
    ) -> ToolMessage | Command[Any]:
        request = self._maybe_inject(request)
        return handler(request)

    async def awrap_tool_call(
        self,
        request: ToolCallRequest,
        handler,
    ) -> ToolMessage | Command[Any]:
        request = self._maybe_inject(request)
        return await handler(request)
