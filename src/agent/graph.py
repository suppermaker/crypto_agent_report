from agent.coding.graph import  get_coding_agent
from agent.planning.graph import get_planning_agent
from langgraph.graph import StateGraph,  MessagesState

from agent.router.graph import get_router

builder = StateGraph(MessagesState)
builder.add_node("router",get_router)
builder.add_node("planning_agent", get_planning_agent)
builder.add_node("coding_agent", get_coding_agent)
builder.set_entry_point("router")

graph = builder.compile()
