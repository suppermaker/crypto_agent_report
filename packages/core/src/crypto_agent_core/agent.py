from langgraph.graph import StateGraph, MessagesState

from crypto_agent_core.runtime.orchestrator.orchestrator import orchestrator
from crypto_agent_core.runtime.registry.agent_registry import agent_runnable_mapping, init_registry


def init():
    init_registry()
    builder = StateGraph(MessagesState)
    builder.add_node("orchestrator", orchestrator)

    for name, runnable in agent_runnable_mapping.items():
        builder.add_node(name, runnable)

    builder.set_entry_point("orchestrator")
    agent = builder.compile()
    return agent
