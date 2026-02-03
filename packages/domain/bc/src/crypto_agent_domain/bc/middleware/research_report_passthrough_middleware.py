from __future__ import annotations

from typing import Awaitable, Callable, Optional

from langchain.agents.middleware.types import AgentMiddleware, ModelRequest, ModelResponse
from langchain_core.messages import AIMessage, HumanMessage, ToolMessage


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
    - Before the next model call, replace the prompt with a single instruction to
      output the report verbatim, and disable tools to prevent further tool calls.
    - Keep streaming behavior (do not short-circuit) so frontends/relays won't
      truncate a single huge SSE event.
    """

    def wrap_model_call(
        self,
        request: ModelRequest,
        handler: Callable[[ModelRequest], ModelResponse],
    ):
        report = _find_latest_report_in_messages(request.messages)
        if not report:
            return handler(request)

        instruction = (
            "你必须把下面提供的【研究结论报告】原样输出，禁止添加、删除或改写任何字符，"
            "包括空格、换行、标点、链接；禁止添加引言/总结/解释；禁止用 ``` 包裹。\n\n"
            "你唯一允许输出的内容就是这份报告本身。"
        )

        # Reduce prompt size: keep only one message containing the full report.
        # Disable tools to avoid the model emitting another tool call after this.
        rewritten = request.override(
            messages=[
                HumanMessage(
                    content=f"{instruction}\n\n【研究结论报告】\n{report}",
                )
            ],
            tools=[],
            tool_choice=None,
        )

        resp = handler(rewritten)
        # Safety net: if the model disobeys and doesn't output the report header, fall back.
        try:
            msg = resp.result[0] if resp.result else None
            content = _coerce_text(getattr(msg, "content", None)).strip()
            if content and "======== 研究结论 ========" in content:
                return resp
        except Exception:
            pass
        return ModelResponse(result=[AIMessage(content=report)])

    async def awrap_model_call(
        self,
        request: ModelRequest,
        handler: Callable[[ModelRequest], Awaitable[ModelResponse]],
    ):
        report = _find_latest_report_in_messages(request.messages)
        if not report:
            return await handler(request)

        instruction = (
            "你必须把下面提供的【研究结论报告】原样输出，禁止添加、删除或改写任何字符，"
            "包括空格、换行、标点、链接；禁止添加引言/总结/解释；禁止用 ``` 包裹。\n\n"
            "你唯一允许输出的内容就是这份报告本身。"
        )

        rewritten = request.override(
            messages=[
                HumanMessage(
                    content=f"{instruction}\n\n【研究结论报告】\n{report}",
                )
            ],
            tools=[],
            tool_choice=None,
        )

        resp = await handler(rewritten)
        try:
            msg = resp.result[0] if resp.result else None
            content = _coerce_text(getattr(msg, "content", None)).strip()
            if content and "======== 研究结论 ========" in content:
                return resp
        except Exception:
            pass
        return ModelResponse(result=[AIMessage(content=report)])
