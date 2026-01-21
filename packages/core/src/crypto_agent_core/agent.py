import os
import time
from typing import Annotated, TypedDict

from daytona import Daytona, DaytonaConfig,  CreateSandboxFromSnapshotParams, DaytonaNotFoundError
from langchain_core.messages import AnyMessage
from langchain_core.runnables import RunnableConfig
from langgraph.config import get_config
from langgraph.graph import StateGraph, MessagesState, add_messages
from langgraph.prebuilt import ToolRuntime

from crypto_agent_infra.sandbox.DaytonaBackend import DaytonaBackend, upload_agent_skills
from crypto_agent_core.runtime.orchestrator.orchestrator import build_orchestrator
from crypto_agent_core.runtime.registry.registry import agent_registry
from langgraph.checkpoint.memory import MemorySaver

checkpointer = MemorySaver()


class AgentState(TypedDict):
    messages: Annotated[list[AnyMessage], add_messages]
    internal_messages: Annotated[list[AnyMessage], add_messages]


def create_main_agent(chat_id: str):

    builder = StateGraph(AgentState)
    builder.add_node("orchestrator", build_orchestrator(checkpointer=checkpointer, backend=init_sandbox_backend))

    for name, domain_agent in agent_registry.items():
        domain_agent_instance = domain_agent(checkpointer=checkpointer, backend=init_sandbox_backend)
        builder.add_node(name, domain_agent_instance.runnable)
        builder.add_edge(name, name)  # TODO: 为什么不生效?

    builder.set_entry_point("orchestrator")

    config = RunnableConfig(configurable={
        "thread_id": chat_id,
    })

    agent = builder.compile(checkpointer=checkpointer, interrupt_after=list(agent_registry.keys())).with_config(config)
    return agent


def init_sandbox_backend(runtime: ToolRuntime, snapshot: str = None) -> DaytonaBackend:
    daytona = Daytona(DaytonaConfig(api_key=os.environ.get("DAYTONA_API_KEY")))
    thread_id = get_config()["configurable"]["thread_id"]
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
