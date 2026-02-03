from langchain.tools import tool

import os
from typing import Annotated, Literal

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
from crypto_agent_infra.storage.vector.milvus_store import MilvusVectorStore
from crypto_agent_capabilities.vector_search import vector_search_with_format_output
from crypto_agent_domain.abe.workflows.code_generate.planning.prompts import prompt_recall
sys.path.append(str(pathlib.Path(__file__).parent.parent.parent))

# ----------------- 初始化设置 -----------------
load_dotenv(override=True)
os.environ['HF_ENDPOINT'] = 'https://hf-mirror.com/'
# 调试可以先用本地的milvus-lite数据库，正式上线部署前完成数据入库，换成部署的milvus数据库uri
MILVUS_URI = "https://milvus.db.cryptollm.net"
#MILVUS_URI = 'packages/domain/abe/src/crypto_agent_domain/abe/workflows/code_generate/planning/RAG/milvus_0.6b.db'
# 与入库时的collection名称保持一致
COLLECTION_NAME = "abepapers_markdown_collection"
# 实例化向量数据库
vector_store = MilvusVectorStore(
    uri=MILVUS_URI,
    db_name="db_crypto_abe",
    user=os.environ.get("MILVUS_USER", "user_crypto_abe"),
    pwd=os.environ.get("MILVUS_PASSWORD", "xidianDBA"),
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
    )    # try:
    #     # 第一步：向量检索
    #     retrieved_docs = vector_db.similarity_search(keywords, k=20)
    #     if not retrieved_docs:
    #         return []

    #     # 第二步：重排序
    #     scored_docs = []
    #     for doc in retrieved_docs:
    #         if not doc.page_content.strip():
    #             continue

    #         inputs = rerank_model(
    #             keywords,
    #             doc.page_content,
    #             truncation='only_second',
    #             max_length=4096,
    #             padding='max_length',
    #             return_tensors="pt"
    #         ).to(rerank_model.model.device)

    #         with torch.no_grad():
    #             outputs = rerank_model.model(**inputs)
    #             score = outputs.logits[0, -1, 0].item()

    #         scored_docs.append((score, doc))

    #     # 按分数排序并返回前k个结果
    #     scored_docs.sort(key=lambda x: x[0], reverse=True)

    #     return str([doc for (score, doc) in scored_docs[:15]]) + prompt_recall

    # except Exception as e:
    #     print(f"检索过程中出错: {str(e)}")
    #     return retrieved_docs[:15] if retrieved_docs else []

# # ----------------- 示例查询 -----------------
# if __name__ == "__main__":
#     query = "用户需求\n实现两方半诚实CS模型下的神经网络推理"
#     results = recall(query)
#
#     print(f"查询: '{query}'")
#     for i, doc in enumerate(results):
#         print(f"\n结果 {i + 1}:")
#         print(f"来源文件: {doc.metadata.get('source', '未知')}")
#         print(f"内容: {doc.page_content[:200]}...")  # 只打印前200字符避免输出过长
