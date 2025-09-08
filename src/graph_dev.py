from typing import Literal

from langgraph.types import Command

from agents.mpc_agent.coding.graph import coding_agent
from models.QA_32B import QA_expert
from agents.mpc_agent.planning.graph import planning_agent
from langgraph.graph import StateGraph, MessagesState

from router.graph import agent_router
from agents.security_proof_agent.graph import security_proofer


def get_coding_agent(state) -> Command[Literal["coding_agent"]]:
    return coding_agent.invoke(state)

def get_planning_agent(state) -> Command[Literal["planning_agent","coding_agent"]]:
    return planning_agent.invoke(state)

def get_router(state) -> Command[Literal["QA_expert","planning_agent","coding_agent"]]:
    return agent_router.invoke(state)

def get_QA_expert(state):
    return QA_expert.invoke(state)

builder = StateGraph(MessagesState)
builder.add_node("router",get_router)
builder.add_node("planning_agent", get_planning_agent)
builder.add_node("coding_agent", get_coding_agent)
builder.add_node("QA_expert", QA_expert)
builder.add_node("security_proofer", security_proofer)
builder.set_entry_point("router")


graph = builder.compile()
