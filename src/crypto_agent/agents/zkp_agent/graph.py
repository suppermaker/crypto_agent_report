from typing import Literal

from langgraph.types import Command
from langchain_core.runnables import RunnableConfig


from .coding.graph import coding_agent
from .planning.graph import planning_agent
from langgraph.graph import StateGraph, MessagesState

from .router.graph import agent_router

def get_coding_agent(state) -> Command[Literal["coding_agent"]]:
    return coding_agent.invoke(state)

def get_planning_agent(state) -> Command[Literal["planning_agent","coding_agent"]]:
    return planning_agent.invoke(state)

def get_router(state) -> Command[Literal["planning_agent","coding_agent"]]:
    return agent_router.invoke(state)

builder = StateGraph(MessagesState)
builder.add_node("router",get_router)
builder.add_node("planning_agent", get_planning_agent)
builder.add_node("coding_agent", get_coding_agent)
builder.set_entry_point("router")

# 编译图并设置默认递归限制
graph = builder.compile()

# 默认配置，用于处理递归限制
default_config = RunnableConfig(
    recursion_limit=500,
    configurable={"recursion_limit": 500}
)

# 为导出的 graph 应用默认配置（langgraph dev 会读取此默认配置）
graph = graph.with_config(default_config)

# 按照规范导出 agent 实例
agent = graph

# 可选：导出描述和能力集合
description = "Zero-Knowledge Proof (ZKP) agent for cryptographic proof generation and verification"
capabilities = {"coding", "research"}