from typing import Literal

from langgraph.types import Command

from agent.coding.graph import coding_agent
from agent.planning.graph import planning_agent
from langgraph.graph import StateGraph, MessagesState

from agent.router.graph import agent_router

def get_coding_agent(state) -> Command[Literal["coding_agent"]]:
    return coding_agent.invoke(state)

def get_planning_agent(state) -> Command[Literal["planning_agent","coding_agent"]]:
    return planning_agent.invoke(state)

def get_router(state) -> Command[Literal["planning_agent","coding_agent"]]:
    return agent_router.invoke(state)

builder = StateGraph(MessagesState)
builder.add_node("router",get_router)
builder.add_node("planning_agent", get_planning_agent)
builder.add_node("coding_agent", get_coding_agent)
builder.set_entry_point("router")

graph = builder.compile()
