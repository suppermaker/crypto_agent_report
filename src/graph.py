from pathlib import Path
from typing import Annotated

from langchain_core.messages import AnyMessage, HumanMessage
from langgraph.graph import StateGraph, add_messages
from pydantic import BaseModel

from router.capability_router import route_capability
from router.domain_router import route_domain
from router.sub_agent_registry import SubAgentRegistry


class RouterState(BaseModel):
    messages: Annotated[list[AnyMessage], add_messages]
    candidate_agents: list[str] | None = None
    route_target: str | None = None


builder = StateGraph(RouterState)

sub_agent_registry = SubAgentRegistry(
    root_path=Path(__file__).parent,
    relative_glob_patterns=("agents/*/graph.py", "crypto_agent/agents/*/graph.py"),
)


def _format_sub_agent_table(registry: SubAgentRegistry) -> str:
    headers = ("Name", "Description", "Capabilities")
    rows = [
        (
            agent.name,
            agent.description,
            ", ".join(sorted(agent.capabilities)) or "none",
        )
        for agent in registry.values()
    ]
    widths = [len(col) for col in headers]
    for row in rows:
        for idx, value in enumerate(row):
            widths[idx] = max(widths[idx], len(value))

    def render(row: tuple[str, str, str]) -> str:
        return " | ".join(value.ljust(widths[idx]) for idx, value in enumerate(row))

    separator = "-+-".join("-" * width for width in widths)

    lines = [render(headers), separator]
    lines.extend(render(row) for row in rows)
    return "\n".join(lines)


print(_format_sub_agent_table(sub_agent_registry))


async def capability_router_node(state: RouterState) -> RouterState:
    if not state.messages or not isinstance(state.messages[-1], HumanMessage):
        return state.model_copy(update={"candidate_agents": ["default"]})
    candidates = await route_capability(sub_agent_registry, state.messages)
    return state.model_copy(update={"candidate_agents": list(candidates)})


async def domain_router_node(state: RouterState) -> RouterState:
    if not state.messages or not isinstance(state.messages[-1], HumanMessage):
        return state.model_copy(update={"route_target": "default"})
    target = await route_domain(
        sub_agent_registry, state.messages, state.candidate_agents
    )
    return state.model_copy(update={"route_target": target})


def routing_function(state: RouterState) -> str:
    if state.route_target is None:
        return "default"
    return state.route_target


builder.add_node("capability_router", capability_router_node)
builder.add_node("domain_router", domain_router_node)

for agent in sub_agent_registry.values():
    builder.add_node(agent.name, agent.agent)

builder.add_conditional_edges(
    "domain_router",
    routing_function,
    {agent_name: agent_name for agent_name in sub_agent_registry.keys()},
)

builder.add_edge("capability_router", "domain_router")

builder.set_entry_point("capability_router")
graph = builder.compile()
