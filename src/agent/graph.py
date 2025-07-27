from agent.coding.graph_test import  get_coding_agent
from agent.planning.graph import get_planning_agent
from langgraph.graph import StateGraph, START, MessagesState

from agent.schema import FConfigSchema

builder = StateGraph(MessagesState)
builder.add_node("planning_agent", get_planning_agent)
builder.add_node("coding_agent", get_coding_agent)
builder.set_entry_point("planning_agent")

graph = builder.compile()
