from crypto_agent_capabilities.code_search.plugins.location_tools.repo_ops.repo_ops import set_current_issue
from crypto_agent_capabilities.vector_search import vector_search_with_format_output
from crypto_agent_domain.mpc.workflows.code_generate.prompts import prompt_recall
from crypto_agent_infra.storage.vector.milvus_store import MilvusVectorStore
from crypto_agent_domain.dp.workflows.common_chat.prompts import prompt_recall
import os
from typing import Annotated, Literal

from langchain.tools import tool
from langchain_core.messages import RemoveMessage
from langchain_core.runnables import RunnableConfig
# from langchain_huggingface import HuggingFaceEmbeddings
# from langchain_milvus import Milvus
from langgraph.graph.message import REMOVE_ALL_MESSAGES
from langgraph.prebuilt import InjectedState
from langgraph.types import Command
# from transformers import AutoModelForCausalLM, AutoTokenizer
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
COLLECTION_NAME = "papers_markdown_collection"
# 实例化向量数据库
vector_store = MilvusVectorStore(
    uri=MILVUS_URI,
    db_name="db_crypto_dp",
    user="user_crypto_dp",
    pwd="xidianDBA",
)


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