import os
import time
from typing import Annotated, TypedDict

from daytona import Daytona, DaytonaConfig, DaytonaError
from langchain_core.messages import AnyMessage
from langchain_core.runnables import RunnableConfig
from langgraph.graph import StateGraph, MessagesState, add_messages

from crypto_agent_core.infra.sandbox.DaytonaBackend import DaytonaBackend, upload_agent_skills
from crypto_agent_core.runtime.orchestrator.orchestrator import orchestrator
from crypto_agent_core.runtime.registry.agent_registry import agents_registry, init_registry
from langgraph.checkpoint.memory import MemorySaver

checkpointer = MemorySaver()


class AgentState(TypedDict):
    messages: Annotated[list[AnyMessage], add_messages]
    internal_messages: Annotated[list[AnyMessage], add_messages]


def init():
    init_registry()


def create_main_agent(chat_id: str):
    checkpoint_tuple = checkpointer.get_tuple(config={"configurable": {"thread_id": chat_id}})

    daytona = Daytona(DaytonaConfig(api_key=os.environ.get("DAYTONA_API_KEY")))
    sandbox = None

    if checkpoint_tuple:
        sandbox_id = checkpoint_tuple.metadata["sandbox_id"]
        try:
            sandbox = daytona.get(sandbox_id)
            if sandbox.state == "Stopped":
                print(f"检测到沙箱 {sandbox} 处于关停状态，正在唤醒...")
                daytona.start(sandbox_id)
                sandbox = daytona.get(sandbox_id)
        except DaytonaError as e:
            print(f"连接沙箱失败: {e}")
    else:
        sandbox = daytona.create()  # 默认15分钟关机 7天归档

    backend = DaytonaBackend(sandbox)

    upload_agent_skills(backend, "packages/core/src/crypto_agent_core/skills/")

    builder = StateGraph(AgentState)
    builder.add_node("orchestrator", orchestrator)

    for name, domain_agent in agents_registry.items():
        domain_agent_instance = domain_agent(checkpointer=checkpointer, backend=backend)
        builder.add_node(name, domain_agent_instance.runnable)
        builder.add_edge(name, name) #TODO: 为什么不生效?

    builder.set_entry_point("orchestrator")

    config = RunnableConfig(configurable={
        "thread_id": chat_id,
        "sandbox_id": sandbox.id
    })

    agent = builder.compile(checkpointer=checkpointer, interrupt_after=list(agents_registry.keys())).with_config(config)
    return agent
