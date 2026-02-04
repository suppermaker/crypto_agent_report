from __future__ import annotations

from langchain_core.callbacks import dispatch_custom_event
from langchain_core.messages import AIMessage


def emit_status(text: str) -> None:
    """Emit a UI-visible status line via custom events.

    The runtime chat service forwards `content::custom` events to the frontend,
    while plain `state.messages.append(...)` inside subgraphs is not streamed.
    """

    dispatch_custom_event("content::custom", {"chunk": AIMessage(content=str(text))})
