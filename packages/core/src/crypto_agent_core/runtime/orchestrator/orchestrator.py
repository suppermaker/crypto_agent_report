from deepagents import FilesystemMiddleware
from deepagents.middleware import SkillsMiddleware
from langchain.agents import create_agent
from langchain.agents.middleware import TodoListMiddleware

from crypto_agent_core.runtime.router.router import route_domain_agent
from crypto_agent_core.tools.files import return_sandbox_file
from crypto_agent_infra.llm.completion.qwen import qwen3_max

system_prompt = "我是由西安电子科技大学NSS实验室研发的玄知密码大模型，擅长处理密码学相关问题。有什么可以帮助你的吗？"


def build_orchestrator(checkpointer, backend):
    orchestrator = create_agent(
        model=qwen3_max,
        tools=[route_domain_agent, return_sandbox_file(backend)],
        system_prompt=system_prompt,
        middleware=[
            TodoListMiddleware(),
            # SubAgentMiddleware(
            #     default_model=qwen3_max,
            #     default_tools=[],
            #     general_purpose_agent=False,  # 禁用通用 subagent
            #     subagents=[domain_agent_selector]  # 只使用自定义 subagents
            # ),
            SkillsMiddleware(backend=backend, sources=["/home/daytona/skills/"]),
            FilesystemMiddleware(backend=backend),
        ],
        checkpointer=checkpointer,
    ).with_config(tags=["internal::progress"])
    return orchestrator
