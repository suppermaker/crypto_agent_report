import os
from typing import Annotated, TypedDict

from daytona import (
    CreateSandboxFromSnapshotParams,
    Daytona,
    DaytonaConfig,
    DaytonaNotFoundError,
)
from langchain_core.messages import AnyMessage
from langgraph.checkpoint.memory import MemorySaver
from langgraph.config import get_config
from langgraph.graph import StateGraph, add_messages
from langgraph.prebuilt import ToolRuntime
from typing import Annotated, Optional
from crypto_agent_core.runtime.nodes import human_in_the_loop_node
from crypto_agent_core.runtime.orchestrator.orchestrator import build_orchestrator
from crypto_agent_core.runtime.registry.registry import agent_registry
from crypto_agent_infra.sandbox.DaytonaBackend import DaytonaBackend

checkpointer = MemorySaver()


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


def init_sandbox_backend(runtime: ToolRuntime) -> DaytonaBackend:
    daytona = Daytona(DaytonaConfig(api_key=os.environ.get("DAYTONA_API_KEY")))
    thread_id = get_config()["configurable"]["thread_id"]
    # snapshot = get_config() # todo: different agents use different snapshots
    snapshot = None
    try:
        sandbox = daytona.get(thread_id)
        if sandbox.state == "Stopped":
            print(f"检测到沙箱 {sandbox.name} 处于关停状态，正在唤醒...")
            daytona.start(sandbox)
            sandbox = daytona.get(thread_id)
    except DaytonaNotFoundError:
        sandbox = daytona.create(
            CreateSandboxFromSnapshotParams(name=thread_id, snapshot=snapshot)
        )  # 默认15分钟关机 7天归档
        print(f"沙箱 {sandbox.name} 初始化完成")
    # upload_agent_skills(backend, "packages/core/src/crypto_agent_core/skills/")
    return DaytonaBackend(sandbox)
