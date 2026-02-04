from typing import Literal

from langchain.agents import create_agent
from langchain.tools import tool
from langgraph.types import Command

from crypto_agent_infra.llm.completion.qwen import qwen3_max

# 路由提示词
ROUTER_SYSTEM_PROMPT = """你是一个同态加密（HE）领域的智能路由助手。

你的任务是分析用户的请求，判断其性质，并选择合适的工作流来处理：

1. **code_generate 工作流** - 当用户请求涉及以下内容时使用：
   - 需要编写同态加密相关的代码
   - 需要实现同态加密算法
   - 需要代码示例、代码生成、代码修改
   - 涉及编程任务、代码调试、代码优化
   - 关键词：实现、编程、代码、写代码、如何写、示例代码等

2. **common_chat 工作流** - 当用户请求涉及以下内容时使用：
   - 询问同态加密的概念、原理、理论知识
   - 询问同态加密算法的工作机制、数学原理
   - 寻求同态加密领域的一般性解释和知识
   - 概念澄清、理论讨论
   - 关键词：是什么、为什么、怎么理解、解释、原理、概念等

请仔细分析用户的请求，并使用相应的工具进行路由跳转。"""


# 路由工具：跳转到 code_generate 工作流
@tool
def route_to_code_generate() -> Command[Literal["code_generate_workflow"]]:
    """
    当用户的请求涉及编程任务、代码生成、代码实现等时，调用此工具跳转到 code_generate 工作流。

    适用场景：
    - 用户要求实现某个同态加密算法
    - 用户需要代码示例或代码生成
    - 用户询问如何编程实现某个同态加密功能
    """
    print("🔀 路由决策：跳转到 code_generate 工作流")
    return Command(
        goto="code_generate_workflow",
        graph=Command.PARENT,
    )


# 路由工具：跳转到 common_chat 工作流
@tool
def route_to_knowledge_qa() -> Command[Literal["knowledge_qa_workflow"]]:
    """
    当用户的请求只是询问同态加密的概念、原理、理论知识时，调用此工具跳转到 common_chat 工作流。

    适用场景：
    - 用户询问同态加密是什么
    - 用户询问某个同态加密概念或原理
    - 用户需要理论解释而非代码实现
    """
    print("🔀 路由决策：跳转到 knowledge_qa 工作流")
    return Command(
        goto="knowledge_qa_workflow",
        graph=Command.PARENT,
    )


# 创建路由器代理
router_agent = create_agent(
    model=qwen3_max,
    tools=[route_to_code_generate, route_to_knowledge_qa],
    system_prompt=ROUTER_SYSTEM_PROMPT,
)
