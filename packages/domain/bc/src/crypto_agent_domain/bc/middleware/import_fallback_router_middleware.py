from langchain.agents.middleware.types import AgentMiddleware, ToolCallRequest
from langchain_core.messages import ToolMessage
from langgraph.types import Command
from .task_context_injector import (
    _extract_solidity_like_text,
    _find_best_payload,
    _looks_like_solidity,
)
import re


_SOLIDITY_IMPORT_RE = re.compile(
    r"^\s*import\b[^;]*[\"'][^\"']+[\"'][^;]*;",
    flags=re.MULTILINE,
)

def _has_import(source: str) -> bool:
    return bool(_SOLIDITY_IMPORT_RE.search(source or ""))



class ImportFallbackRouterMiddleware(AgentMiddleware):
    """
    If the agent tries to delegate to the Docker-based vuln scan subagent but the
    Solidity source contains external imports (e.g. @openzeppelin/...), reroute
    to an LLM-only vuln scan subagent so the flow can complete.
    """

    def __init__(self, *, from_subagent_type: str, to_subagent_type: str) -> None:
        self._from_subagent_type = from_subagent_type
        self._to_subagent_type = to_subagent_type

    def _maybe_reroute(self, request: ToolCallRequest) -> ToolCallRequest:
        tool_call = request.tool_call or {}
        if tool_call.get("name") != "task":
            return request

        args = tool_call.get("args") or {}
        if args.get("subagent_type") != self._from_subagent_type:
            return request

        description = args.get("description") or ""
        candidate = None
        if (
            isinstance(description, str)
            and description
            and _looks_like_solidity(description)
        ):
            candidate = _extract_solidity_like_text(description)

        if not candidate:
            state = request.state if isinstance(request.state, dict) else {}
            messages = state.get("messages") or []
            if isinstance(messages, list) and messages:
                payload = _find_best_payload(messages)
                if payload:
                    candidate = _extract_solidity_like_text(payload)

        if not candidate or not _has_import(candidate):
            return request

        injected_note = (
            "检测到 Solidity 源码包含外部依赖 import（例如 @openzeppelin/...）。\n"
            "当前环境未预置依赖/工程结构，基于编译/规则/模糊测试的漏洞检测流水线可能中断。\n"
            "已自动切换为 LLM 静态审计模式（不依赖编译与外部依赖）。"
        )

        modified_call = {
            **tool_call,
            "args": {
                **args,
                "subagent_type": self._to_subagent_type,
                "description": f"{injected_note}\n\n{description}".strip(),
            },
        }
        return request.override(tool_call=modified_call)

    def wrap_tool_call(
        self, request: ToolCallRequest, handler
    ) -> ToolMessage | Command:
        return handler(self._maybe_reroute(request))

    async def awrap_tool_call(
        self, request: ToolCallRequest, handler
    ) -> ToolMessage | Command:
        return await handler(self._maybe_reroute(request))