import os
from typing import Annotated, Literal

from langchain.tools import tool
from langchain_core.messages import RemoveMessage
from langchain_core.runnables import RunnableConfig
from langgraph.graph.message import REMOVE_ALL_MESSAGES
from langgraph.prebuilt import InjectedState
from langgraph.types import Command

from crypto_agent_capabilities.code_search.plugins.location_tools.repo_ops.repo_ops import set_current_issue
from crypto_agent_capabilities.vector_search import vector_search_with_format_output
from crypto_agent_domain.tc.coding.utils.utils import get_task_instruction
from crypto_agent_domain.tc.planning.prompts import prompt_recall
from crypto_agent_domain.tc.rag.vector_store import get_vector_store

# ----------------- 初始化设置 -----------------
os.environ['HF_ENDPOINT'] = 'https://hf-mirror.com/'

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
    vector_store = get_vector_store()
    if vector_store is None:
        return "向量库不可用。"

    collection_name = os.environ.get(
        "TC_COLLECTION", os.environ.get("OE_AGENT_COLLECTION", "oe_agent_docs")
    )
    return vector_search_with_format_output(
        keywords,
        vector_store=vector_store,
        collection_name=collection_name,
        prompt_after=prompt_recall,
    )


@tool
def transfer_to_coding_agent(
    state: Annotated[dict, InjectedState], config: RunnableConfig
) -> Command[Literal["coding_agent"]]:
    """Transfer to coding_agent."""
    index_path = os.environ.get("INDEX_PATH")
    repo_name = config.get("configurable", {}).get("repo_name")
    enable_repo_index = (
        config.get("configurable", {}).get("enable_repo_index")
        or os.environ.get("TC_ENABLE_REPO_INDEX") == "1"
        or os.environ.get("OE_AGENT_ENABLE_REPO_INDEX") == "1"
    )
    if index_path and enable_repo_index:
        os.environ["GRAPH_INDEX_DIR"] = f"{index_path}/index/graph_index_v2.3"
        os.environ["BM25_INDEX_DIR"] = f"{index_path}/index/BM25_index"

    first_message = state["messages"][0].content if state["messages"] else ""
    last_message = state["messages"][-1].content if state["messages"] else ""
    user_request = f"{first_message}\n{last_message}".strip()

    if enable_repo_index and repo_name:
        custom_instance = {
            "instance_id": repo_name,
            "repo": repo_name,
            "base_commit": "main",
            "problem_statement": user_request,
            "patch": "",
        }

        try:
            print(f"正在初始化仓库上下文: {repo_name}")
            set_current_issue(instance_data=custom_instance)
            messages = [
                {
                    "role": "user",
                    "content": get_task_instruction(
                        custom_instance, include_pr=True, include_hint=True
                    ),
                }
            ]
        except Exception as exc:
            print(f"仓库上下文初始化失败，转为直出模式: {exc}")
            messages = [
                {
                    "role": "user",
                    "content": (
                        "请直接完成用户的代码生成需求，不要访问外网或克隆仓库，"
                        "也不要调用 repo 检索类工具。\n\n用户需求：\n"
                        f"{user_request}"
                    ),
                }
            ]
    else:
        messages = [
            {
                "role": "user",
                "content": (
                    "请直接完成用户的代码生成需求，不要访问外网或克隆仓库，"
                    "也不要调用 repo 检索类工具。\n\n用户需求：\n"
                    f"{user_request}"
                ),
            }
        ]

    return Command(
        goto="coding_agent",
        update={"messages": [RemoveMessage(id=REMOVE_ALL_MESSAGES), *messages]},
    )
