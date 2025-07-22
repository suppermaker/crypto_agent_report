from agent.coding.workflow import coding_agent
from agent.planning.workflow import planning_agent
from langgraph.graph import StateGraph, START,END, MessagesState

from agent.schema import FConfigSchema

builder = StateGraph(MessagesState,FConfigSchema)
builder.add_node("planning", planning_agent)
builder.add_node("coding", coding_agent)
builder.add_edge(START, "planning")
builder.add_edge("planning", "coding")
builder.add_edge("coding", END)

graph = builder.compile()