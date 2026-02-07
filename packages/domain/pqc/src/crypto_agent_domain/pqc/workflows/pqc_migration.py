import os
from typing import Annotated

from langchain.messages import AnyMessage
from langgraph.graph import StateGraph, add_messages
from langgraph.types import StateUpdate, interrupt
from pydantic import BaseModel, Field

from ..opencode import create_opencode_node
from ..utils import send_custom_content


class AgentState(BaseModel):
    session_id: str = Field(default="")
    messages: Annotated[list[AnyMessage], add_messages] = Field(default_factory=list)


# Create the node using the factory
opencode_node = create_opencode_node(
    snapshot_name=os.getenv("PQC_PQC_MIGRATION_SANDBOX_SNAPSHOT"),
    content_receiver=send_custom_content,
    directory="/app/openhitls"
)

def human_in_the_loop_node(state) -> StateUpdate:
    answer = interrupt("")
    return {"messages": answer}

def create_pqc_migration_workflow():
    builder = StateGraph(AgentState)
    builder.add_node("opencode", opencode_node)
    builder.add_node("hitl", human_in_the_loop_node)
    builder.add_edge("opencode", "hitl")
    builder.add_edge("hitl", "opencode")
    builder.set_entry_point("opencode")
    return builder.compile()
