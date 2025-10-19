import os
from typing import Annotated, Literal

from langchain_core.messages import AnyMessage, SystemMessage
from langchain_litellm import ChatLiteLLM
from langchain_tavily import TavilyExtract, TavilySearch
from langgraph.constants import END
from langgraph.graph import StateGraph, add_messages
from langgraph.prebuilt import ToolNode, tools_condition
from pydantic import BaseModel, Field

from crypto_agent.agents.pqc_agent.loc import (
    explore_tree_structure,
    get_entity_contents,
    search_code_snippets,
)
from crypto_agent.agents.pqc_agent.prompts import (
    CODING_PROMPT,
    EXECUTION_PROMPT,
    PLANNING_PROMPT,
    SUMMARY_PROMPT,
)
from crypto_agent.agents.pqc_agent.rag import retrieve_documents
from crypto_agent.types import AgentCapability


class AgentState(BaseModel):
    """State container passed through the LangGraph workflow."""

    required_capability: AgentCapability | None = None
    """The required agent capability for the current task, inherited from the `RouterState`."""

    messages: Annotated[list[AnyMessage], add_messages] = Field(default_factory=list)
    """Ordered conversation history, inherited from the `RouterState`."""


planner_model = ChatLiteLLM(
    model="openai/qwen3-max",
    api_base=os.getenv("QWEN_BASE_URL"),
    api_key=os.getenv("QWEN_API_KEY"),
    streaming=True,
)

executor_tools = [
    retrieve_documents,
    TavilySearch(max_results=5, include_answer=True),
    TavilyExtract(),
]

executor_model = ChatLiteLLM(
    model="openai/qwen3-max",
    api_base=os.getenv("QWEN_BASE_URL"),
    api_key=os.getenv("QWEN_API_KEY"),
    temperature=0,
    streaming=True,
).bind_tools(executor_tools)

coding_tools = [
    explore_tree_structure,
    search_code_snippets,
    get_entity_contents,
]

coding_model = ChatLiteLLM(
    model="openai/qwen3-coder-plus",
    api_base=os.getenv("QWEN_BASE_URL"),
    api_key=os.getenv("QWEN_API_KEY"),
    temperature=0.2,
    top_p=0.8,
    top_k=20,
    streaming=True,
).bind_tools(coding_tools)

summary_model = ChatLiteLLM(
    model="openai/qwen3-max",
    api_base=os.getenv("QWEN_BASE_URL"),
    api_key=os.getenv("QWEN_API_KEY"),
    temperature=0,
    streaming=True,
)


async def planner_node(state: AgentState) -> dict[str, list[AnyMessage]]:
    prior_messages = list(state.messages) if state.messages else []
    messages = [SystemMessage(content=PLANNING_PROMPT), *prior_messages]
    result = await planner_model.ainvoke(messages)
    return {"messages": [result]}


async def executor_node(state: AgentState) -> dict[str, list[AnyMessage]]:
    prior_messages = list(state.messages) if state.messages else []
    messages = [SystemMessage(content=EXECUTION_PROMPT), *prior_messages]
    result = await executor_model.ainvoke(messages)
    return {"messages": [result]}


async def coding_node(state: AgentState) -> dict[str, list[AnyMessage]]:
    prior_messages = list(state.messages) if state.messages else []
    messages = [SystemMessage(content=CODING_PROMPT), *prior_messages]
    result = await coding_model.ainvoke(messages)
    return {"messages": [result]}


async def summary_node(state: AgentState) -> dict[str, list[AnyMessage]]:
    prior_messages = list(state.messages) if state.messages else []
    messages = [SystemMessage(content=SUMMARY_PROMPT), *prior_messages]
    result = await summary_model.ainvoke(messages)
    return {"messages": [result]}


def _message_contains_thinking(message: AnyMessage) -> bool:
    content = getattr(message, "content", "")

    if isinstance(content, str):
        return "<thinking>" in content

    if isinstance(content, list):
        for part in content:
            if isinstance(part, str) and "<thinking>" in part:
                return True
            if isinstance(part, dict):
                text = part.get("text") or part.get("content") or ""
                if isinstance(text, str) and "<thinking>" in text:
                    return True

    return "<thinking>" in str(message)


def planner_transition_condition(state: AgentState) -> Literal["executor", "__end__"]:
    if state.messages and _message_contains_thinking(state.messages[-1]):
        return "executor"
    return "__end__"


def executor_transition_condition(
    state: AgentState,
) -> Literal["executor_tools", "summary", "coding"]:
    branch = tools_condition(state)
    if branch == "tools":
        return "executor_tools"
    if state.required_capability == "coding":
        return "coding"
    return "summary"


builder = StateGraph(AgentState)

builder.add_node("planner", planner_node)
builder.add_node("executor", executor_node)
builder.add_node("executor_tools", ToolNode(executor_tools))
builder.add_node("coding", coding_node)
builder.add_node("coding_tools", ToolNode(coding_tools))
builder.add_node("summary", summary_node)

builder.set_entry_point("planner")

builder.add_conditional_edges(
    "planner",
    planner_transition_condition,
    {
        "executor": "executor",
        "__end__": END,
    },
)

builder.add_conditional_edges(
    "executor",
    executor_transition_condition,
    {
        "executor_tools": "executor_tools",
        "summary": "summary",
        "coding": "coding",
    },
)
builder.add_edge("executor_tools", "executor")

builder.add_conditional_edges(
    "coding",
    tools_condition,
    {
        "tools": "coding_tools",
        "__end__": END,
    },
)

builder.add_edge("coding_tools", "coding")
builder.add_edge("summary", END)

agent = builder.compile(
    name="Post-Quantum Cryptography Expert",
).with_config({"recursion_limit": 60})

description = "An AI agent specialized in post-quantum cryptography (PQC). It can plan research tasks, execute information retrieval and analysis, and generate code snippets related to PQC algorithms and implementations."

capabilities: set[AgentCapability] = {"research", "coding"}
