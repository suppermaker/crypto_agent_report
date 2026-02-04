from typing import Annotated

from langchain.agents import create_agent
from langchain.agents.middleware import ModelRequest, dynamic_prompt
from langchain_core.tools import tool
from langgraph.prebuilt import InjectedState
from langgraph.types import Command

from crypto_agent_core.runtime.registry.registry import get_agent_registry
from crypto_agent_infra.llm.completion.qwen import qwen3_max


@dynamic_prompt
def get_targets_prompts(request: ModelRequest) -> str:
    agent_description_mapping = {
        name: agent.description for name, agent in get_agent_registry().items()
    }
    return f"""你需要在候选领域智能体中挑选最贴切的一个目标，以处理系统的当前需求。

工作目标：
- 理解近期对话历史中用户的意图及涉及的密码学子领域或业务主题。
- 审阅候选领域智能体的描述与能力说明，从中筛选最契合的一个并输出名称。
- 若不存在合适的候选，使用 "default" 作为兜底。

候选领域智能体：
{agent_description_mapping}

注意事项：
- 仅输出智能体名称，禁止添加任何额外说明或其他内容。
- 务必确保所选智能体名称与候选字典中的key完全匹配，禁止创造新名称，不要漏掉名称中的下划线_。

"""


@tool
def route_domain_agent(state: Annotated[dict, InjectedState]):
    """将任务转交给指定的领域智能体处理。"""
    # domain_agent_selector = CompiledSubAgent(
    #     name="domain_agent_selector",
    #     description="负责挑选最合适的领域智能体来处理系统当前需求,当前任务涉及具体的密码学子领域或业务主题时使用。",
    #     runnable=create_agent(
    #         model=qwen3_max,
    #         tools=[],
    #         middleware=[get_targets_prompts]
    #     )
    # )
    domain_agent_selector = create_agent(
        model=qwen3_max, tools=[], middleware=[get_targets_prompts]
    )
    target_name = domain_agent_selector.invoke(input=state)["messages"][-1].content
    print("正在将请求转发给", target_name, "处理。")
    return Command(
        goto=[target_name],
        graph=Command.PARENT,
    )
