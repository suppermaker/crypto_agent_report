from deepagents import CompiledSubAgent
from langchain.agents import create_agent
from langchain.agents.middleware import ModelRequest, dynamic_prompt

from crypto_agent_core.infra.llm.completion.qwen import qwen3_max

from crypto_agent_core.runtime.registry.agent_registry import agent_description_mapping


@dynamic_prompt
def get_targets_prompts(request: ModelRequest) -> str:
    return f"""你需要在候选领域智能体中挑选最贴切的一个目标，以处理系统的当前需求。

工作目标：
- 理解近期对话历史中用户的意图及涉及的密码学子领域或业务主题。
- 审阅候选领域智能体的描述与能力说明，从中筛选最契合的一个并严格按格式模板输出，务必确保所选智能体名称与候选字典中的key完全匹配，禁止创造新名称。
- 若不存在合适的候选，使用 "default" 作为兜底。

候选领域智能体：
{agent_description_mapping}

<输出格式模板>
根据系统当前状态判断，下一步将任务转交xxx智能体处理。

---

</输出格式模板>

注意事项：
- 仅输出严格遵循格式模板的内容，禁止添加任何额外说明或
- 不要漏掉---\，确保输出内容完整无缺。

"""


domain_agent_selector = CompiledSubAgent(
    name="domain_agent_selector",
    description="负责挑选最合适的领域智能体来处理系统当前需求,当前任务涉及具体的密码学子领域或业务主题时使用。",
    runnable=create_agent(
        model=qwen3_max,
        tools=[],
        middleware=[get_targets_prompts]
    )
)
