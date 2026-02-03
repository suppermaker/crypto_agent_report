
from __future__ import annotations

from deepagents import CompiledSubAgent
from langchain_core.messages import AIMessage
from langchain_core.runnables import RunnableLambda

from crypto_agent_domain.bc.workflows.deepResearch.runner import (
    render_research_report,
    run_research_state,
)


def _extract_latest_user_text(inputs: dict) -> str:
    messages = inputs.get("messages") or []

    def _coerce_text(value: object) -> str:
        if value is None:
            return ""
        if isinstance(value, str):
            return value
        # OpenAI-style content parts: [{"type":"text","text":"..."}]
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

    # messages can be dicts or LangChain Message objects; be defensive.
    for m in reversed(messages):
        try:
            role = getattr(m, "type", None) or getattr(m, "role", None) or m.get("role")
        except Exception:
            role = None
        if str(role).lower() in {"human", "user"}:
            try:
                if hasattr(m, "content"):
                    return _coerce_text(getattr(m, "content", None))
                if isinstance(m, dict):
                    return _coerce_text(m.get("content"))
                return _coerce_text(m)
            except Exception:
                return ""
    return ""


def _research_runnable(inputs: dict) -> dict:
    task = _extract_latest_user_text(inputs).strip()
    if not task:
        return {"messages": [AIMessage(content="未检测到研究问题（user message 为空）。")]}

    max_iterations = inputs.get("max_iterations")
    if not isinstance(max_iterations, int) or max_iterations < 0:
        max_iterations = 2

    state = run_research_state(task, max_iterations=max_iterations)
    text = render_research_report(state)
    return {"messages": [AIMessage(content=text)]}


research_agent = CompiledSubAgent(
    name="block_chain research Agent",
    description="对区块链问题进行证据驱动的检索-假设-对抗-验证-反思并输出研究结论",
    runnable=RunnableLambda(_research_runnable),
)
