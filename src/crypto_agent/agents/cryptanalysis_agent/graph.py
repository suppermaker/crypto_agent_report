import os
from typing import Literal

from langchain_core.messages import AnyMessage, SystemMessage
from langchain_litellm import ChatLiteLLM
from langchain_openai import ChatOpenAI
from langgraph.constants import END
from langgraph.graph import StateGraph
from langgraph.prebuilt import ToolNode, tools_condition

from crypto_agent.types import AgentCapability
from crypto_agent.agents.cryptanalysis_agent.state import AgentState
from crypto_agent.agents.cryptanalysis_agent.web_search import (
    TavilySearch,
    TavilyExtractWithCompression,
)
from crypto_agent.agents.cryptanalysis_agent.utils import lets_think, stop_thinking
from crypto_agent.agents.cryptanalysis_agent.prompts import (
    PLANNING_PROMPT,
    EXECUTION_PROMPT,
    SUMMARY_PROMPT,
)

planner_model = ChatLiteLLM(
    model="openai/qwen3-max",
    api_base=os.getenv("QWEN_BASE_URL"),
    api_key=os.getenv("QWEN_API_KEY"),
    streaming=True,
)

summary_model = ChatLiteLLM(
    model="openai/qwen3-max",
    api_base=os.getenv("QWEN_BASE_URL"),
    api_key=os.getenv("QWEN_API_KEY"),
    temperature=0,
    streaming=True,
)

executor_tools = [
    TavilySearch(max_results=3),
    TavilyExtractWithCompression(
        llm=ChatOpenAI(
            model="qwen-plus",
            base_url=os.getenv("QWEN_BASE_URL"),
            api_key=os.getenv("QWEN_API_KEY"),
            temperature=0,
            streaming=False,
        )
    ),
]

executor_model = ChatLiteLLM(
    model="openai/qwen3-max",
    api_base=os.getenv("QWEN_BASE_URL"),
    api_key=os.getenv("QWEN_API_KEY"),
    temperature=0,
    streaming=True,
).bind_tools(executor_tools)


async def planner_node(state: AgentState) -> dict[str, list[AnyMessage]]:
    lets_think()
    prior_messages = list(state.messages) if state.messages else []
    messages = [SystemMessage(content=PLANNING_PROMPT), *prior_messages]
    result = await planner_model.ainvoke(messages)
    return {"messages": [result]}


async def executor_node(state: AgentState) -> dict[str, list[AnyMessage]]:
    prior_messages = list(state.messages) if state.messages else []
    messages = [SystemMessage(content=EXECUTION_PROMPT), *prior_messages]
    result = await executor_model.ainvoke(messages)
    return {"messages": [result]}


async def summary_node(state: AgentState) -> dict[str, list[AnyMessage]]:
    stop_thinking()
    prior_messages = list(state.messages) if state.messages else []
    messages = [SystemMessage(content=SUMMARY_PROMPT), *prior_messages]
    result = await summary_model.ainvoke(messages)
    return {"messages": [result]}


def executor_transition_condition(
    state: AgentState,
) -> Literal["executor_tools", "summary"]:
    branch = tools_condition(state)
    if branch == "tools":
        return "executor_tools"
    return "summary"


builder = StateGraph(AgentState)

builder.add_node("planner", planner_node)
builder.add_node("executor", executor_node)
builder.add_node("executor_tools", ToolNode(executor_tools))
builder.add_node("summary", summary_node)

builder.set_entry_point("planner")

builder.add_edge("planner", "executor")

builder.add_edge("executor_tools", "executor")

builder.add_conditional_edges(
    "executor",
    executor_transition_condition,
    {
        "executor_tools": "executor_tools",
        "summary": "summary",
    },
)

builder.add_edge("summary", END)

agent = builder.compile(
    name="Cryptanalysis Expert Agent",
).with_config({"recursion_limit": 60})

description = "An AI agent specialized in Cryptanalysis. Cryptanalysis is the systematic study and breaking of cryptographic systems—covering all subdomains such as classical cipher attacks, block-cipher and stream-cipher cryptanalysis, differential and linear methods, algebraic and statistical attacks, side-channel and fault attacks, lattice and number-theoretic attacks, cryptanalytic search/optimization techniques, and attacks on protocols and implementations—to recover secrets or evaluate security."

capabilities: set[AgentCapability] = {"research", "coding"}
