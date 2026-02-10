from __future__ import annotations

from langchain_core.callbacks import dispatch_custom_event
from pydantic import BaseModel


class CustomEvent(BaseModel):
    content: str


def begin_thinking() -> None:
    """Mark the beginning of a 'thinking' section in the frontend."""
    try:
        dispatch_custom_event("thinking::beginning", {})
    except Exception:
        return


def end_thinking() -> None:
    """Mark the end of a 'thinking' section in the frontend."""
    try:
        dispatch_custom_event("thinking::ending", {})
    except Exception:
        return


def emit_text(text: str) -> None:
    """Emit a user-visible content chunk via LangChain custom events.

    The backend's streaming relay converts `content::custom` events into SSE `content`
    chunks for the frontend. This allows us to stream "terminal-style logs" without
    leaking raw tool/JSON payloads from internal LLM calls.
    """
    if not text:
        return
    try:
        dispatch_custom_event("content::custom", {"chunk": CustomEvent(content=text)})
    except Exception:
        # Best-effort: do not crash the workflow if the runtime isn't in an event context.
        return


def emit_line(text: str = "") -> None:
    emit_text(f"{text}\n")
