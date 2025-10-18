from typing import Annotated, TypedDict

import os

from langchain_core.messages import AnyMessage
from langchain_litellm import ChatLiteLLM
from langgraph.graph import StateGraph, add_messages


class AgentState(TypedDict):
    messages: Annotated[list[AnyMessage], add_messages]


default_llm = ChatLiteLLM(
    model="openai/qwen2.5-7b-instruct",
    api_key=os.getenv("QWEN_API_KEY"),
    api_base=os.getenv("QWEN_BASE_URL"),
    temperature=0.6,
    streaming=True,
)


async def call_llm(state: AgentState) -> dict[str, list[AnyMessage]]:
    response = await default_llm.ainvoke(state["messages"])
    return {"messages": [response]}


builder = StateGraph(AgentState)
builder.add_node("llm", call_llm)
builder.set_entry_point("llm")

agent = builder.compile(name="Default Crypto Agent")
description = "Default assistant for lightweight cryptography Q&A."
capabilities = {"research", "coding"}
