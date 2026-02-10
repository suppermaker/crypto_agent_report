from __future__ import annotations

from typing import Awaitable, Callable, Optional

from langchain.agents.middleware.types import AgentMiddleware, ModelRequest, ModelResponse
from langchain_core.messages import AIMessage, ToolMessage


def _coerce_text(value: object) -> str:
    if value is None:
        return ""
    if isinstance(value, str):
        return value
    if isinstance(value, list):
        parts: list[str] = []
        for x in value:
            if x is None:
                continue
            if isinstance(x, str):
                parts.append(x)
                continue
            if isinstance(x, dict):
                txt = x.get("text") or x.get("content")
                if isinstance(txt, str) and txt:
                    parts.append(txt)
                continue
            txt = getattr(x, "text", None) or getattr(x, "content", None)
            if isinstance(txt, str) and txt:
                parts.append(txt)
        return " ".join(parts).strip()
    if isinstance(value, dict):
        txt = value.get("text") or value.get("content")
        if isinstance(txt, str):
            return txt
        return " ".join([str(v) for v in value.values() if v is not None]).strip()
    return str(value)


def _looks_like_research_report(text: str) -> bool:
    if not text:
        return False
    if "======== 研究结论 ========" in text:
        return True
    if "结论（可验证）" in text and "相对支持" in text:
        return True
    return False


def _find_latest_report_in_messages(messages: list[object]) -> Optional[str]:
    """
    Find the most recent deepResearch report in the message history.

    In deepagents, the subagent output is typically injected as ToolMessage content.
    """
    msgs = list(messages or [])
    if not msgs:
        return None

    # Only trigger when the most recent message is a tool output (i.e., right after the task call).
    last = msgs[-1]
    if isinstance(last, ToolMessage):
        text = _coerce_text(getattr(last, "content", None)).strip()
        return text if _looks_like_research_report(text) else None
    if isinstance(last, dict) and str(last.get("role") or last.get("type") or "").lower() == "tool":
        text = _coerce_text(last.get("content")).strip()
        return text if _looks_like_research_report(text) else None

    # Otherwise, do not hijack the conversation.
    return None


class ResearchReportPassthroughMiddleware(AgentMiddleware):
    """
    Ensure the user-facing output is exactly the deepResearch report (not a paraphrase).

    Approach:
    - Detect the deepResearch report in recent ToolMessage(s).
    - deepResearch already streams the report via custom events; prevent the outer
      model from generating any additional "summary/report" text.
    """

    def wrap_model_call(
        self,
        request: ModelRequest,
        handler: Callable[[ModelRequest], ModelResponse],
    ):
        report = _find_latest_report_in_messages(request.messages)
        if not report:
            return handler(request)

        # deepResearch already streams the report to the frontend via custom events.
        # Calling the outer model again often produces an extra, generic write-up
        # (e.g. "研究报告/摘要/分章节") appended after the real report.
        # Suppress the outer model output entirely to avoid duplicates/noise.
        return ModelResponse(result=[AIMessage(content="")])

    async def awrap_model_call(
        self,
        request: ModelRequest,
        handler: Callable[[ModelRequest], Awaitable[ModelResponse]],
    ):
        report = _find_latest_report_in_messages(request.messages)
        if not report:
            return await handler(request)

        # deepResearch already streams the report to the frontend via custom events.
        # Suppress any outer-model paraphrase/extra write-up output.
        return ModelResponse(result=[AIMessage(content="")])
