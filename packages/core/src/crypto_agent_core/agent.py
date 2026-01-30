from typing import Annotated, TypedDict

from langchain_core.messages import AnyMessage
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import StateGraph, add_messages

from crypto_agent_core.runtime.nodes import human_in_the_loop_node
from crypto_agent_core.runtime.orchestrator.orchestrator import build_orchestrator
from crypto_agent_core.runtime.registry.registry import agent_registry
from crypto_agent_infra.sandbox.DaytonaBackend import init_sandbox_backend

checkpointer = MemorySaver()


class AgentState(TypedDict):
    messages: Annotated[list[AnyMessage], add_messages]
    internal_messages: Annotated[list[AnyMessage], add_messages]


def create_main_agent():
    builder = StateGraph(AgentState)
    builder.add_node(
        "orchestrator",
        build_orchestrator(checkpointer=checkpointer, backend=init_sandbox_backend),
    )
    builder.add_node("HITL", human_in_the_loop_node)

    for name, domain_agent in agent_registry.items():
        domain_agent_instance = domain_agent(
            checkpointer=checkpointer, backend=init_sandbox_backend
        )
        builder.add_node(name, domain_agent_instance.runnable)
        builder.add_edge(name, "HITL")
        builder.add_edge("HITL", name)

    builder.set_entry_point("orchestrator")

    agent = builder.compile(checkpointer=checkpointer)
    return agent


def create_agent_by_name(agent_name: str):
    domain_agent = agent_registry[agent_name]
    domain_agent_instance = domain_agent(
        checkpointer=checkpointer, backend=init_sandbox_backend
    )
    return domain_agent_instance.runnable
