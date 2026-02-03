from typing import Annotated, TypedDict

from langchain.agents import create_agent
from langchain_core.messages import AnyMessage
from langgraph.graph import StateGraph, add_messages
from typing import Annotated, Optional

from crypto_agent_core.runtime.context import global_checkpointer
from crypto_agent_core.runtime.orchestrator.orchestrator import build_orchestrator
from crypto_agent_core.runtime.registry.registry import agent_registry
from crypto_agent_core.tools.nodes import human_in_the_loop_node
from crypto_agent_infra.llm.completion.qwen import qwen3_max
from crypto_agent_infra.sandbox.DaytonaBackend import init_sandbox_backend


class AgentState(TypedDict):
    messages: Annotated[list[AnyMessage], add_messages]
    internal_messages: Annotated[list[AnyMessage], add_messages]
    # 各子Agent需要持久化维护的信息
    key_info: Optional[dict] = None
    file_list: Optional[list] = None
    file_content: Optional[list] = None
    file_vector_uri: Optional[list] = None


def create_main_agent():
    builder = StateGraph(AgentState)
    builder.add_node(
        "orchestrator",
        build_orchestrator(
            checkpointer=global_checkpointer, backend=init_sandbox_backend
        ),
    )
    builder.add_node("HITL", human_in_the_loop_node)

    for name, domain_agent in agent_registry.items():
        domain_agent_instance = domain_agent(
            checkpointer=global_checkpointer, backend=init_sandbox_backend
        )
        builder.add_node(name, domain_agent_instance.runnable)
        builder.add_edge(name, "HITL")
        builder.add_edge("HITL", name)

    builder.set_entry_point("orchestrator")

    agent = builder.compile(checkpointer=global_checkpointer)
    return agent


def create_agent_by_name(agent_name: str):
    domain_agent = agent_registry[agent_name]
    domain_agent_instance = domain_agent(
        checkpointer=global_checkpointer, backend=init_sandbox_backend
    )
    return domain_agent_instance.runnable


def create_default_agent():
    system_prompt = "我是由西安电子科技大学NSS实验室研发的玄知密码大模型，擅长处理密码学相关问题。有什么可以帮助你的吗？"
    agent = create_agent(
        model=qwen3_max,
        tools=[],
        system_prompt=system_prompt,
        checkpointer=global_checkpointer,
    )
    return agent
