import logging
import os
from typing import Iterable, Literal, Sequence

from langchain_core.messages import BaseMessage
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_openai import ChatOpenAI
from pydantic import Field, create_model

from router.sub_agent_registry import SubAgentRegistry

logger = logging.getLogger(__name__)


ROUTER_PROMPT = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            """你是一名领域路由器，负责在候选子智能体中挑选最贴切的目标，以处理用户的当前需求。

工作目标：
- 理解近期对话历史中用户的意图及涉及的密码学子领域或业务主题。
- 审阅候选子智能体的描述与能力说明，从 {agent_choices} 中筛选最契合的对象。
- 若不存在合适的候选，返回 "default" 作为兜底。

决策准则：
1. 只能在 {agent_choices} 中选取目标，禁止创造新名称。
2. 结合子智能体目录信息，判断其是否对应该问题的领域。
3. 当需求超出密码学主线、涉及翻译或系统细节探查等不在候选覆盖范围的内容，直接返回 "default"。
4. 无法确定或存在多重冲突时，优先回退到 "default"。

候选子智能体目录：
{sub_agent_info}

请直接输出目标子智能体名称，不要附加其他文本。
""",
        ),
        MessagesPlaceholder(variable_name="conversation_history"),
    ]
)


def _format_sub_agent_catalog(sub_agents: Iterable) -> str:
    formatted = []
    for agent in sub_agents:
        capabilities = ", ".join(sorted(agent.capabilities)) or "none"
        formatted.append(
            f"- {agent.name}: {agent.description} (能力: {capabilities})"
        )
    return "\n".join(formatted) if formatted else "暂无已注册的子智能体。"


router_llm = ChatOpenAI(
    model="qwen2.5-7b-instruct",
    temperature=0.0,
    api_key=os.getenv("QWEN_API_KEY"),
    base_url=os.getenv("QWEN_BASE_URL"),
)


async def route_domain(
    registry: SubAgentRegistry,
    conversation_history: Sequence[BaseMessage],
    allowed_agents: Sequence[str] | None = None,
) -> str:
    """
    Decide which sub-agent should handle the current user request using the
    provided conversation history for additional context.
    Applies domain-aware routing rules constrained by the allowed agent list and
    validates the LLM output with a dynamically generated Literal type.
    """
    default_name = "default"
    if not conversation_history:
        logger.debug("Empty conversation history received; falling back to default agent.")
        return default_name

    registered_agents = []
    agent_choices: list[str] = []

    candidate_names: Iterable[str]
    if allowed_agents is not None:
        candidate_names = tuple(dict.fromkeys(allowed_agents))
    else:
        candidate_names = tuple(registry.keys())

    for name in candidate_names:
        agent = registry.get(name)
        if agent is None:
            logger.debug("Candidate agent '%s' not found in registry; skipping.", name)
            continue
        registered_agents.append(agent)
        agent_choices.append(agent.name)

    if default_name not in agent_choices and default_name in registry:
        default_agent = registry[default_name]
        registered_agents.append(default_agent)
        agent_choices.append(default_agent.name)

    if not registered_agents:
        logger.warning("No eligible agents found for domain routing; using default.")
        return default_name

    assert default_name in agent_choices, "The 'default' agent must be registered."

    RouterDecision = create_model(
        "RouterDecision",
        target=(Literal[*agent_choices], Field(description="目标子智能体名称")),
    )

    structured_llm = router_llm.with_structured_output(RouterDecision, method="function_calling")
    sub_agent_info = _format_sub_agent_catalog(registered_agents)

    try:
        decision = await (ROUTER_PROMPT | structured_llm).ainvoke(
            {
                "agent_choices": ", ".join(agent_choices),
                "sub_agent_info": sub_agent_info,
                "conversation_history": list(conversation_history),
            }
        )
    except Exception as exc:
        logger.exception(
            "Router model failed; defaulting to fallback agent.", exc_info=exc
        )
        return default_name

    if not hasattr(decision, "target") or decision.target not in agent_choices:
        logger.warning(
            "Router model returned invalid target '%s'; defaulting to fallback agent.",
            getattr(decision, "target", None),
        )
        return default_name

    return decision.target
