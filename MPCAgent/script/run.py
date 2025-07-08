#!/usr/bin/env python3
"""
LocAgent 交互式查询示例
使用 LLM 代理对私有仓库进行代码检索和定位
"""

import os
import sys
import multiprocessing as mp
import logging
from typing import Dict, Any

sys.path.append('/')
os.environ['GRAPH_INDEX_DIR'] = '/home/nss-marker/NssMPCwithAI/LocAgent/MPCAgent/SWE-bench_Lite/graph_index_v2.3'
os.environ['BM25_INDEX_DIR'] = '/home/nss-marker/NssMPCwithAI/LocAgent/MPCAgent/SWE-bench_Lite/BM25_index'

logging.basicConfig(level=logging.INFO)

from plugins.location_tools.repo_ops.repo_ops import set_current_issue
from util.runtime import function_calling
from MPCAgent.api.auto_search import auto_search_process, get_task_instruction
from util.prompts.pipelines import (
    auto_search_prompt as auto_search,
)

def create_custom_instance(repo_path: str, query: str) -> Dict[str, Any]:
    """创建自定义的实例数据"""
    return {
        'instance_id': 'NssMPClib',  # 与索引文件名匹配
        'repo': 'NssMPClib',  # 使用仓库名而不是路径
        'base_commit': 'main',
        'problem_statement': query,
        'patch': ''
    }

def interactive_query(repo_path: str, query: str, model_name: str = 'azure/gpt-4o'):
    """
    执行交互式代码查询

    Args:
        repo_path: 仓库路径（本地路径或URL）
        query: 您的查询问题
        model_name: 使用的LLM模型
    """
    custom_instance = create_custom_instance(repo_path, query)

    print(f"正在初始化仓库上下文: {repo_path}")
    set_current_issue(instance_data=custom_instance)

    messages = [
        {
            "role": "system",
            "content": function_calling.SYSTEM_PROMPT
        },
        {
            "role": "user",
            "content": get_task_instruction(custom_instance, include_pr=True, include_hint=True),#f"请帮我分析以下问题：{query}\n\n请使用可用的搜索工具来探索代码库并提供详细的分析。"
        }
    ]

    tools = function_calling.get_tools(
        codeact_enable_search_keyword=True,
        codeact_enable_search_entity=True,
        codeact_enable_tree_structure_traverser=True,
        simple_desc=False  # 使用完整的工具描述以获得更好的性能
    )

    ctx = mp.get_context('fork')
    result_queue = ctx.Manager().Queue()
    print(f"正在启动 LLM 代理 ({model_name})...")
    process = ctx.Process(target=auto_search_process, kwargs={
        'result_queue': result_queue,
        'model_name': model_name,
        'messages': messages,
        'fake_user_msg': auto_search.FAKE_USER_MSG_FOR_LOC,
        'temp': 1.0,
        'tools': tools,
        'use_function_calling': True,
        'max_iteration_num': 20  # 最大交互轮数
    })

    process.start()

    try:
        process.join(timeout=600)
        if process.is_alive():
            print("查询超时，正在终止进程...")
            process.terminate()
            process.join()
            return None
            # 获取结果
        if not result_queue.empty():
            result = result_queue.get()
            if isinstance(result, dict) and 'error' in result:
                print(f"查询过程中出现错误: {result['error']}")
                return None
            else:
                final_output, final_messages, traj_data = result
                return {
                    'answer': final_output,
                    'messages': final_messages,
                    'trajectory': traj_data
                }
        else:
            print("未获取到查询结果")
            return None

    except Exception as e:
        print(f"查询过程中出现异常: {e}")
        if process.is_alive():
            process.terminate()
            process.join()
        return None

def main():
    """主函数 - 使用示例"""

    # os.environ["VLLM_API_BASE"] = "http://192.168.1.226:8000/v1"
    # os.environ["VLLM_API_KEY"] = "Agent"
    # litellm.api_base = os.environ["VLLM_API_BASE"]
    # litellm.api_key = os.environ["VLLM_API_KEY"]
    # MODEL = "hosted_vllm/czlll/Qwen2.5-Coder-32B-CL"




    REPO_PATH = "/home/nss-marker/NssMPCwithAI/NssMPClib/codeAgent"  # 替换为您的仓库路径
    QUERY = """题目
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
"""
    os.environ['http_proxy']="http://127.0.0.1:7897"
    os.environ['https_proxy']="http://127.0.0.1:7897"
    os.environ["ANTHROPIC_API_KEY"] = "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"
    MODEL = "anthropic/claude-sonnet-4-20250514"  # 或其他支持的模型


    # litellm.api_base = 'https://dashscope.aliyuncs.com/compatible-mode/v1'
    # litellm.api_key = 'sk-a628de6cb26f4fc08f173b87702c9009'
    # MODEL = "openai/qwen-max-latest"

    # os.environ['DEEPSEEK_API_KEY'] = 'sk-1e398ab98e9c431a8645bc197030aa71'  # 替换为您的 DeepSeek API 密钥
    # MODEL = "deepseek/deepseek-chat"


    print("=" * 60)
    print("LocAgent 交互式代码查询")
    print("=" * 60)
    print(f"仓库路径: {REPO_PATH}")
    print(f"查询问题: {QUERY}")
    print(f"使用模型: {MODEL}")
    print("=" * 60)

    # 执行查询
    result = interactive_query(REPO_PATH, QUERY, MODEL)

    if result:
        print("\n" + "=" * 60)
        print("查询结果:")
        print("=" * 60)
        print(result['answer'])
        with open('result.txt', 'w') as f:
            for message in result['messages']:
                f.write(f"{message['role'].capitalize()}: {message['content']}\n")


        # 可选：保存详细轨迹
        if result['trajectory']:
            print(f"\n查询使用了 {result['trajectory']['usage']['prompt_tokens']} 个输入token")
            print(f"生成了 {result['trajectory']['usage']['completion_tokens']} 个输出token")
    else:
        print("查询失败，请检查配置和网络连接")

if __name__ == "__main__":
    main()