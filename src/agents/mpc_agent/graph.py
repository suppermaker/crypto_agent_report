from typing import TypedDict, Annotated

from agents.mpc_agent.coding.graph import coding_agent
from agents.mpc_agent.planning.graph import planning_agent
from langgraph.graph import StateGraph, add_messages

from router.graph import agent_router

class State(TypedDict):
    messages: Annotated[list, add_messages]

builder = StateGraph(State)
builder.add_node("router", agent_router)
builder.add_node("planning_agent", planning_agent)
builder.add_node("coding_agent", coding_agent)
builder.set_entry_point("router")

graph = builder.compile()
