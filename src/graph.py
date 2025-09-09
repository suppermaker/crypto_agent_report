from typing import Literal

from langgraph.graph import StateGraph, MessagesState
from langgraph.types import Command

from agents import subagent_registry
from router.graph import agent_router


def get_router(state) -> Command[Literal[*subagent_registry.keys()]]:
    return agent_router.invoke(state)

builder = StateGraph(MessagesState)
builder.add_node("router",get_router)

for module_path, instance in subagent_registry.items():
    builder.add_node(instance.name, instance)

builder.set_entry_point("router")
graph = builder.compile()
