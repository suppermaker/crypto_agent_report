import logging
import os
from typing import Annotated, Sequence

from langchain_core.messages import BaseMessage
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_openai import ChatOpenAI
from pydantic import BaseModel, Field

from crypto_agent.types import AgentCapability
from router.sub_agent_registry import SubAgentRegistry

logger = logging.getLogger(__name__)


class CapabilityDecision(BaseModel):
    capability: Annotated[
        AgentCapability, Field(description="根据用户需求选择的目标能力")
    ]


CAPABILITY_PROMPT = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            """你是一名子智能体能力判别器，负责判断用户请求是否需要代码生成能力。

工作流程：
- 通览对话历史，识别用户当前是否明确要求编写、生成、调试或修改代码。
- 若用户明确提出需要代码或程序，请返回 "coding"。
- 除上述情况（包括纯分析、调研、解释或无法确认）均返回 "research"。

注意：
- 不要提供任何解释，直接输出目标能力。
- 遇到模糊不清的需求时，使用 "research" 作为兜底。
""",
        ),
        MessagesPlaceholder(variable_name="conversation_history"),
    ]
)


capability_llm = ChatOpenAI(
    model="qwen2.5-7b-instruct",
    temperature=0.0,
    api_key=os.getenv("QWEN_API_KEY"),
    base_url=os.getenv("QWEN_BASE_URL"),
)


async def route_capability(
    registry: SubAgentRegistry, conversation_history: Sequence[BaseMessage]
) -> Sequence[str]:
    """
    Decide which sub-agents are eligible based on capability requirements derived
    from the cumulative conversation history.
    Returns a sequence of agent names that satisfy the inferred capability,
    always including the 'default' agent as a fallback option.
    """
    default_name = "default"
    if not conversation_history:
        logger.debug(
            "No conversation history supplied for capability routing; using default agent only."
        )
        return (default_name,)

    registered_names = set(registry.keys())
    if default_name not in registered_names:
        raise AssertionError("The 'default' agent must be registered.")

    structured_llm = capability_llm.with_structured_output(
        CapabilityDecision, method="function_calling"
    )

    try:
        decision: CapabilityDecision = await (
            CAPABILITY_PROMPT | structured_llm
        ).ainvoke({"conversation_history": list(conversation_history)})
    except Exception as exc:
        logger.exception(
            "Capability router failed; falling back to default agent.", exc_info=exc
        )
        return (default_name,)

    required_capability = decision.capability
    eligible_agents = [
        agent.name
        for agent in registry.values()
        if required_capability in agent.capabilities
    ]

    if not eligible_agents:
        logger.info(
            "No agents found with '%s' capability; falling back to default.",
            required_capability,
        )
        return (default_name,)

    if default_name not in eligible_agents:
        eligible_agents.append(default_name)

    return tuple(dict.fromkeys(eligible_agents))
