from typing import Annotated, TypedDict

from deepagents import CompiledSubAgent
from langgraph.graph import StateGraph, add_messages

from crypto_agent_domain.tc.coding.graph import coding_agent
from crypto_agent_domain.tc.planning.graph import planning_agent


class State(TypedDict):
    messages: Annotated[list, add_messages]


def build_graph(checkpointer=None):
    builder = StateGraph(State)
    builder.add_node("planning_agent", planning_agent)
    builder.add_node("coding_agent", coding_agent)
    builder.set_entry_point("planning_agent")
    return builder.compile(checkpointer=checkpointer, name="OE Code Generate")


graph = build_graph()

code_generate = CompiledSubAgent(
    name="code_generate",
    description="面向机密计算场景的方案设计与代码生成工作流",
    runnable=graph,
)
