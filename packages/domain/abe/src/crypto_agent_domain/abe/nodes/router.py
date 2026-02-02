from typing import Literal
from langchain.agents import create_agent
from langchain.tools import tool
from langgraph.types import Command
from crypto_agent_infra.llm.completion.qwen import qwen3_max


# 路由提示词
ROUTER_SYSTEM_PROMPT = """你是一个属性基加密（Attribute-Based Encryption, ABE）领域的智能路由助手。

你的任务是分析用户的请求，判断其性质，并选择合适的工作流来处理：

1. **code_generate 工作流** - 当用户请求涉及以下内容时使用：
   - 需要编写 ABE/访问控制加密相关的代码
   - 需要实现或修改 ABE 方案（如 CP-ABE / KP-ABE / MA-ABE 等）的核心流程
   - 需要实现算法接口：Setup / KeyGen / Encrypt / Decrypt（或 Delegate / Update / Revoke / Trace 等扩展）
   - 需要实现访问策略或属性策略（如 AND/OR 阈值门、访问树、LSSS 矩阵、策略解析与求解）
   - 需要对接密码库（如 Charm-Crypto、PBC、RELIC、OpenSSL/Pairing 库等）或做工程封装、API 设计
   - 涉及编程任务、代码调试、性能优化（如配对运算优化、预计算、缓存、批处理、并行化）、安全实现注意事项
   - 关键词（示例）：实现、编程、代码、写代码、示例代码、接口、函数、库、调试、报错、性能、加解密、配对、访问策略、LSSS、矩阵、访问树、阈值、属性、密钥生成等

2. **common_chat 工作流** - 当用户请求涉及以下内容时使用：
   - 询问 ABE 的概念、原理、理论知识与安全模型
   - 询问 CP-ABE / KP-ABE 等不同范式的区别与适用场景
   - 询问访问结构（Access Structure）/ 单调性 / LSSS 表示 / 访问树构造等理论问题
   - 询问安全性证明思路（如选择性安全 vs 自适应安全、IND-CPA/IND-CCA、标准模型/随机预言机模型）
   - 询问复杂度、性能开销、参数含义（如双线性群、配对、群阶、属性数量、策略大小等）
   - 概念澄清、论文阅读理解、方案对比与总结
   - 关键词（示例）：是什么、为什么、怎么理解、解释、原理、概念、区别、安全模型、证明、选择性安全、自适应安全、IND-CPA、访问结构、LSSS、访问树、双线性配对等

请仔细分析用户的请求，并使用相应的工具进行路由跳转。
"""


# 路由工具：跳转到 code_generate 工作流
@tool
def route_to_code_generate() -> Command[Literal["code_generate_workflow"]]:
    """
    当用户的请求涉及编程任务、代码生成、代码实现等时，调用此工具跳转到 code_generate 工作流。
    
    适用场景：
    - 用户要求实现某种CP-ABE / KP-ABE / MA-ABE算法
    - 用户需要代码示例或代码生成
    - 用户询问如何编程实现某个ABE功能
    """
    print("🔀 路由决策：跳转到 code_generate 工作流")
    return Command(
        goto="code_generate_workflow",
        graph=Command.PARENT,
    )


# 路由工具：跳转到 common_chat 工作流
@tool
def route_to_common_chat() -> Command[Literal["common_chat_workflow"]]:
    """
    当用户的请求只是询问属性基加密（ABE）的概念、原理、理论知识时，调用此工具跳转到 common_chat 工作流。
    
    适用场景：
    - 用户询问属性基加密（ABE）是什么
    - 用户询问某个ABE概念或原理
    - 用户需要理论解释而非代码实现
    """
    print("🔀 路由决策：跳转到 common_chat 工作流")
    return Command(
        goto="common_chat_workflow",
        graph=Command.PARENT,
    )


# 创建路由器代理
router_agent = create_agent(
    model=qwen3_max,
    tools=[route_to_code_generate, route_to_common_chat],
    system_prompt=ROUTER_SYSTEM_PROMPT
)

