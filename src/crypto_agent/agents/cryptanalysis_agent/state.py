from typing import Annotated

from langchain_core.messages import AnyMessage
from langgraph.graph import add_messages
from pydantic import BaseModel, Field


class AgentState(BaseModel):
    """State container passed through the LangGraph workflow."""

    messages: Annotated[list[AnyMessage], add_messages] = Field(default_factory=list)
    """Ordered conversation history, inherited from the `RouterState`."""
