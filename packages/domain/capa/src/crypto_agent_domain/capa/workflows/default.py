from typing import Annotated

from langchain_core.messages import AIMessage, AnyMessage
from langgraph.graph import StateGraph, add_messages
from pydantic import BaseModel, Field

from crypto_agent_infra.llm.completion.qwen import qwen3_max


class AgentState(BaseModel):
    session_id: str = Field(default="")
    messages: Annotated[list[AnyMessage], add_messages] = Field(default_factory=list)


def create_general_capa_agent():
    async def model_node(state: AgentState):
        messages = state.messages
        # Simple invocation
        response = await qwen3_max.ainvoke(messages)
        return {"messages": [response]}

    builder = StateGraph(AgentState)
    builder.add_node("model", model_node)
    builder.set_entry_point("model")

    return builder.compile()
