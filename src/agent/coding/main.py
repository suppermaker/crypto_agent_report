import os
from typing import Optional, Dict, Any

import litellm

from agent.coding.workflow import coding_agent
from agent.coding.nodes import initialize_agent_state
from repo_index.utils.repo import logger

#
# def interactive_query(repo_name: str, query: str, model_name: str = 'azure/gpt-4o') -> Optional[Dict[str, Any]]:
#     """
#     Identical interface to original interactive_query but using LangGraph implementation
#
#     Args:
#         repo_name: 仓库名称
#         query: 您的查询问题
#         model_name: 使用的LLM模型
#     """
#     # Initialize state with identical setup
#     state = initialize_agent_state(
#         repo_name=repo_name,
#         query=query,
#         model_name=model_name
#     )
#
#     logger.info(f"开始查询: {repo_name} - {query[:50]}...")
#
#     # Execute workflow
#     try:
#         for step in WORKFLOW.stream(state):
#             for node, node_state in step.items():
#                 logger.info(f"节点 {node} 完成")
#                 if node_state.get("final_output") is not None:
#                     return {
#                         'answer': node_state["final_output"],
#                         'messages': node_state["messages"],
#                         'trajectory': {
#                             'messages': node_state["messages"],
#                             'tools': node_state["tools"],
#                             'usage': {
#                                 'prompt_tokens': node_state["prompt_tokens"],
#                                 'completion_tokens': node_state["completion_tokens"]
#                             }
#                         }
#                     }
#
#         return {"error": "未生成最终输出"}
#
#     except Exception as e:
#         logger.exception("工作流执行失败")
#         return {"error": f"工作流执行失败: {str(e)}"}
#
# def main():
#     """主函数 - 使用示例"""
#
#     REPO_NAME = "NssMPClib"  # 替换为您的仓库路径
#     QUERY = """题目
# 任务规划
# 用户需求
# 实现两方半诚实CS模型下的隐私集合求交(PSI)，计算交集元素的秘密分享值。输入为两个参与方的整数集合，输出为双方各自生成的交集元素的秘密分享值。
#
# 参考模块
# Runtime
# 功能描述: 提供线程安全的多方计算运行时上下文管理。
# 与需求相关性: 确保每个参与方的操作在独立且隔离的上下文中完成。
# 用法示例:
# with runtime(party):
#     # 执行PSI协议
# 模块路径: NssMPC/config/runtime.py
# ArithmeticSecretSharing
# 功能描述: 实现两方半诚实模型下的算术秘密分享机制，支持加法、乘法和比较操作。
# 与需求相关性: 对输入集合元素进行秘密分享，并基于秘密分享值执行安全计算以识别交集。
# 用法示例:
# shared_x = ArithmeticSecretSharing.share(x)
# shared_y = ArithmeticSecretSharing.share(y)
# result = shared_x == shared_y  # 安全相等性比较
# 模块路径: NssMPC/crypto/primitives/arithmetic_secret_sharing/arithmetic_secret_sharing.py
# SemiHonestCS
# 功能描述: 管理两方半诚实模型中的通信和参数同步。
# 与需求相关性: 提供通信框架以支持PSI协议的执行。
# 用法示例:
# cs = SemiHonestCS('client')
# cs.set_multiplication_provider()
# cs.online()
# 模块路径: NssMPC/secure_model/mpc_party/semi_honest.py
# RingTensor
# 功能描述: 提供环运算支持，用于表示和操作秘密分享值。
# 与需求相关性: 将输入集合的整数元素转换为RingTensor格式，确保数据符合计算要求。
# 用法示例:
# ring_tensor = RingTensor.convert_to_ring(tensor_data)
# real_value = ring_tensor.convert_to_real_field()
# 模块路径: NssMPC/common/ring/ring_tensor.py
# 初始化Runtime上下文，设置参与方的角色（客户端或服务器）。
# 使用RingTensor.convert_to_ring()将输入集合S0和S1的元素转换为RingTensor格式。
# 调用ArithmeticSecretSharing.share()方法对集合元素进行秘密分享。
# 使用安全比较操作符==逐对比较双方集合的秘密分享值，标记交集元素。
# 对交集元素调用restore()方法生成秘密分享值并分发给双方。
# 验证秘密分享值的完整性，确保输出结果未被篡改。
# """
#     # os.environ['http_proxy']="http://127.0.0.1:7897"
#     # os.environ['https_proxy']="http://127.0.0.1:7897"
#     # os.environ["ANTHROPIC_API_KEY"] = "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"
#     # MODEL = "anthropic/claude-sonnet-4-20250514"  # 或其他支持的模型
#
#
#     litellm.api_base = 'https://dashscope.aliyuncs.com/compatible-mode/v1'
#     litellm.api_key = 'sk-a628de6cb26f4fc08f173b87702c9009'
#     MODEL = "openai/qwen-max-latest"
#
#     # os.environ['DEEPSEEK_API_KEY'] = 'sk-1e398ab98e9c431a8645bc197030aa71'  # 替换为您的 DeepSeek API 密钥
#     # MODEL = "deepseek/deepseek-chat"
#
#
#     print("=" * 60)
#     print("CodeAgent 交互式代码查询")
#     print("=" * 60)
#     print(f"仓库: {REPO_NAME}")
#     print(f"查询问题: {QUERY}")
#     print(f"使用模型: {MODEL}")
#     print("=" * 60)
#
#     # 执行查询
#     result = interactive_query(REPO_NAME, QUERY, MODEL)
#
#     if result:
#         print("\n" + "=" * 60)
#         print("查询结果:")
#         print("=" * 60)
#         print(result['answer'])
#         with open('messages.log', 'w') as f:
#             for message in result['messages']:
#                 f.write(f"{message['role'].capitalize()}: {message['content']}\n")
#
#         # 可选：保存详细轨迹
#         if result['trajectory']:
#             print(f"\n查询使用了 {result['trajectory']['usage']['prompt_tokens']} 个输入token")
#             print(f"生成了 {result['trajectory']['usage']['completion_tokens']} 个输出token")
#     else:
#         print("查询失败，请检查配置和网络连接")
#
# if __name__ == "__main__":
#     main()
coding_agent.invoke("""题目
任务规划
用户需求
实现两方半诚实CS模型下的隐私集合求交(PSI)，计算交集元素的秘密分享值。输入为两个参与方的整数集合，输出为双方各自生成的交集元素的秘密分享值。

参考模块
Runtime
功能描述: 提供线程安全的多方计算运行时上下文管理。
与需求相关性: 确保每个参与方的操作在独立且隔离的上下文中完成。
用法示例:
with runtime(party):
    # 执行PSI协议
模块路径: NssMPC/config/runtime.py
ArithmeticSecretSharing
功能描述: 实现两方半诚实模型下的算术秘密分享机制，支持加法、乘法和比较操作。
与需求相关性: 对输入集合元素进行秘密分享，并基于秘密分享值执行安全计算以识别交集。
用法示例:
shared_x = ArithmeticSecretSharing.share(x)
shared_y = ArithmeticSecretSharing.share(y)
result = shared_x == shared_y  # 安全相等性比较
模块路径: NssMPC/crypto/primitives/arithmetic_secret_sharing/arithmetic_secret_sharing.py
SemiHonestCS
功能描述: 管理两方半诚实模型中的通信和参数同步。
与需求相关性: 提供通信框架以支持PSI协议的执行。
用法示例:
cs = SemiHonestCS('client')
cs.set_multiplication_provider()
cs.online()
模块路径: NssMPC/secure_model/mpc_party/semi_honest.py
RingTensor
功能描述: 提供环运算支持，用于表示和操作秘密分享值。
与需求相关性: 将输入集合的整数元素转换为RingTensor格式，确保数据符合计算要求。
用法示例:
ring_tensor = RingTensor.convert_to_ring(tensor_data)
real_value = ring_tensor.convert_to_real_field()
模块路径: NssMPC/common/ring/ring_tensor.py
初始化Runtime上下文，设置参与方的角色（客户端或服务器）。
使用RingTensor.convert_to_ring()将输入集合S0和S1的元素转换为RingTensor格式。
调用ArithmeticSecretSharing.share()方法对集合元素进行秘密分享。
使用安全比较操作符==逐对比较双方集合的秘密分享值，标记交集元素。
对交集元素调用restore()方法生成秘密分享值并分发给双方。
验证秘密分享值的完整性，确保输出结果未被篡改。
""")