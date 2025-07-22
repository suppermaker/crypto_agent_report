#!/usr/bin/env python3
import os
import multiprocessing as mp
import logging

logging.basicConfig(level=logging.INFO)

from plugins.location_tools.repo_ops.repo_ops import set_current_issue
from util.runtime import function_calling
from api.auto_search import auto_search_process, get_task_instruction
from util.prompts.pipelines import auto_search_prompt as auto_search


def interactive_query(repo_name: str, query: str, model_name: str = 'azure/gpt-4o'):
    """
    执行交互式代码查询

    Args:
        repo_name: 仓库名称
        query: 您的查询问题
        model_name: 使用的LLM模型
    """
    script_dir = os.path.dirname(os.path.abspath(__file__))
    os.environ['GRAPH_INDEX_DIR'] = os.path.join(script_dir, f'../index_instance/{repo_name}/graph_index_v2.3')
    os.environ['BM25_INDEX_DIR'] = os.path.join(script_dir, f'../index_instance/{repo_name}/BM25_index')
    custom_instance = {
        'instance_id': repo_name,
        'repo': repo_name,
        'base_commit': 'main',
        'problem_statement': query,
        'patch': ''
    }

    print(f"正在初始化仓库上下文: {repo_name}")
    set_current_issue(instance_data=custom_instance)

    messages = [
        {
            "role": "system",
            "content": function_calling.SYSTEM_PROMPT
        },
        {
            "role": "user",
            "content": get_task_instruction(custom_instance, include_pr=True, include_hint=True),
        }
    ]

    tools = function_calling.get_tools(
        codeact_enable_search_keyword=True,
        codeact_enable_search_entity=True,
        codeact_enable_tree_structure_traverser=True,
        simple_desc=False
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
        'max_iteration_num': 20
    })

    process.start()

    try:
        process.join(timeout=600)
        if process.is_alive():
            print("查询超时，正在终止进程...")
            process.terminate()
            process.join()
            return None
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