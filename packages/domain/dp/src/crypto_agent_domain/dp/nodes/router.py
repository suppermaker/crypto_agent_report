from typing import Literal

from langchain.agents import create_agent
from langchain.tools import tool
from langgraph.types import Command

from crypto_agent_core.tools.files import return_sandbox_file
from crypto_agent_domain.dp.utils.middleware import build_chat_middlewares
from crypto_agent_infra.llm.completion.qwen import qwen3_max


ROUTER_SYSTEM_PROMPT = """你是一个差分隐私（Differential Privacy, DP）领域的智能路由助手。

你的任务是分析用户的请求，判断其性质，并选择合适的工作流来处理：

1. **code_generate 工作流** - 当用户请求涉及以下内容时使用：
   - 需要编写差分隐私相关的代码
   - 需要实现DP算法或协议
   - 需要代码示例、代码生成、代码修改
   - 涉及编程任务、代码调试、代码优化
   - 关键词：实现、编程、代码、写代码、如何写、示例代码等

2. **common_chat 工作流** - 当用户请求涉及以下内容时使用：
   - 询问差分隐私的概念、原理、理论知识
   - 询问DP算法的工作机制、数学原理
   - 寻求差分隐私领域的一般性解释和知识
   - 概念澄清、理论讨论
   - 关键词：是什么、为什么、怎么理解、解释、原理、概念等

请仔细分析用户的请求，并使用相应的工具进行路由跳转。"""


@tool
def route_to_code_generate() -> Command[Literal["code_generate_workflow"]]:
    """跳转到 code_generate 工作流处理编程相关请求。"""
    print("🔀 路由决策：跳转到 code_generate 工作流")
    return Command(
        goto="code_generate_workflow",
        graph=Command.PARENT,
    )


@tool
def route_to_common_chat() -> Command[Literal["common_chat_workflow"]]:
    """跳转到 common_chat 工作流处理知识问答请求。"""
    print("🔀 路由决策：跳转到 common_chat 工作流")
    return Command(
        goto="common_chat_workflow",
        graph=Command.PARENT,
    )


def build_router_agent(backend=None):
    tools = [route_to_code_generate, route_to_common_chat]
    if backend is not None:
        tools.append(return_sandbox_file(backend))
    return create_agent(
        model=qwen3_max,
        tools=tools,
        system_prompt=ROUTER_SYSTEM_PROMPT,
        middleware=build_chat_middlewares(backend),
    ).with_config(tags=["internal::progress"])


router_agent = build_router_agent()
