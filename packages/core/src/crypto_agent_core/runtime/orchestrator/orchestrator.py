from langchain_core.tools import tool
from langgraph.types import Command

from crypto_agent_core.infra.llm.completion.qwen import qwen3_max
from deepagents import create_deep_agent, CompiledSubAgent, SubAgent

from crypto_agent_core.runtime.router.router import domain_agent_selector

@tool
def route_domain_agent(target_name: str):
    """将任务转交给指定的领域智能体，必须在domain_agent_selector给出结果后调用。"""
    return Command(
        goto=[target_name],
        graph=Command.PARENT,
    )

system_prompt= "我是由西安电子科技大学NSS实验室研发的玄知密码大模型，擅长处理密码学相关问题。有什么可以帮助你的吗？"

orchestrator = create_deep_agent(
    model=qwen3_max,
    tools=[route_domain_agent],
    system_prompt=system_prompt,
    subagents=[domain_agent_selector],
)


# if __name__ == "__main__":
#     result = orchestrator.invoke({
#         "messages": [
#             {"role": "user", "content": "你能分析DPF的原理吗？先使用write_todos规划任务"}
#         ]
#     })
#     print(result["messages"][-1].content)
