from crypto_agent_capabilities.code_search.plugins.location_tools.repo_ops.repo_ops import set_current_issue
from crypto_agent_capabilities.vector_search import vector_search_with_format_output
from crypto_agent_domain.mpc.workflows.code_generate.prompts import prompt_recall
from crypto_agent_infra.storage.vector.milvus_store import MilvusVectorStore
from crypto_agent_domain.dp.workflows.code_generate.prompts import prompt_recall
from crypto_agent_domain.dp.workflows.code_generate.coding.utils.utils import get_task_instruction
import os
from typing import Annotated, Literal

from langchain.tools import tool
from langchain_core.messages import RemoveMessage
from langchain_core.runnables import RunnableConfig

from langgraph.graph.message import REMOVE_ALL_MESSAGES
from langgraph.prebuilt import InjectedState
from langgraph.types import Command

import torch
from dotenv import load_dotenv
import pathlib

import sys

sys.path.append(str(pathlib.Path(__file__).parent.parent.parent))

# ----------------- 初始化设置 -----------------
load_dotenv(override=True)
os.environ['HF_ENDPOINT'] = 'https://hf-mirror.com/'




# 调试可以先用本地的milvus-lite数据库，正式上线部署前完成数据入库，换成部署的milvus数据库uri
MILVUS_URI = "https://milvus.db.cryptollm.net"
# 与入库时的collection名称保持一致
COLLECTION_NAME = "tutorials_markdown_collection"
# 实例化向量数据库
vector_store = MilvusVectorStore(
    uri=MILVUS_URI,
    db_name="db_crpyto_dp",
    user="user_crypto_dp",
    pwd="xidianDBA",
)


@tool
def extract_code_snippets(codesnippets: str) -> str:
    """
    Print the code snippets that contained in the usermessage.

    Args:
        codesnippets (str): the code snippets that contained in the text

    Returns:
        codesnippets(str)
    """
    # Extract code snippets enclosed in triple backticks
    # Support for both ```code``` and ```language\ncode``` formats

    return codesnippets
# ----------------- 查询函数 -----------------


@tool
def recall(keywords: str):
    """
    Search for relevant documents in the vector database and return the top k results.
    Args:
        keywords: The keywords to search for.
    Returns:
        A list of documents that are relevant to the query.
    """

    return vector_search_with_format_output(
        keywords,
        vector_store=vector_store,
        collection_name=COLLECTION_NAME,
        prompt_after=prompt_recall,
    )
    

@tool
def transfer_to_coding_agent(state: Annotated[dict, InjectedState], config: RunnableConfig) -> Command[Literal["call_coding_agent"]]:
    """当需要进行代码搜索、代码编写、代码执行等编程操作时，调用此工具跳转到coding_agent。

    coding_agent具备以下能力：
    - 代码仓库搜索和分析
    - 代码编写和修改
    - Python代码执行
    - 代码调试和优化
    """
    INDEX_PATH = os.environ.get("INDEX_PATH")
    repo_name = config.get("configurable", {}).get("repo_name", "opacus")
    os.environ['GRAPH_INDEX_DIR'] = f'{INDEX_PATH}/index/graph_index_v2.3'
    os.environ['BM25_INDEX_DIR'] = f'{INDEX_PATH}/index/BM25_index'

    extracted_code = ""
    final_response = ""

    if "messages" in state:
        for message in state["messages"]:
            if hasattr(message, 'content') and message.content:
                final_response = message.content
            # 检查是否有工具调用结果
            if hasattr(message, 'tool_calls') and message.tool_calls:
                for tool_call in message.tool_calls:
                    if tool_call['name'] == 'extract_code_snippets':
                        extracted_code = tool_call['args']['codesnippets']

    custom_instance = {
        'instance_id': repo_name,
        'repo': repo_name,
        'base_commit': 'main',
        'problem_statement': state["messages"][-1].content,
        'patch': ''
    }

    print(f"正在初始化仓库上下文: {repo_name}")
    set_current_issue(instance_data=custom_instance)

    messages = [
        {
            "role": "user",
            "content": get_task_instruction(custom_instance, include_pr=True, include_hint=True),
        }
    ]

    return Command(
        goto="coding_agent",
        update={
            # "messages": [RemoveMessage(id=REMOVE_ALL_MESSAGES), *messages],
            "messages": [*messages],  # 有待优化上下文
            "graph_output": final_response,
            "code_snippets": extracted_code
        },
        graph=Command.PARENT,
    )



