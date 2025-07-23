from agent.coding.graph import  get_coding_agent
from agent.planning.graph import get_planning_agent
from langgraph.graph import StateGraph, START, MessagesState

from agent.schema import FConfigSchema

builder = StateGraph(MessagesState,FConfigSchema)
builder.add_node("planning_agent", get_planning_agent)
builder.add_node("coding_agent", get_coding_agent)
builder.add_edge(START, "planning_agent")

graph = builder.compile()
