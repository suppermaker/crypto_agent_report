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

# EMBEDDING_MODEL_PATH = os.getenv("EMBEDDING_MODEL_PATH", "Qwen/Qwen3-Embedding-0.6B")
# RERANKER_MODEL_PATH = os.getenv("RERANKER_MODEL_PATH", "Qwen/Qwen3-Reranker-0.6B")


# EMBEDDING_MODEL_PATH = os.getenv("EMBEDDING_MODEL_PATH")
# RERANKER_MODEL_PATH = os.getenv("RERANKER_MODEL_PATH")

# embedding_model = HuggingFaceEmbeddings(
#     model_name=EMBEDDING_MODEL_PATH,
#     model_kwargs={"device": "cuda"},
#     encode_kwargs={"normalize_embeddings": False}
# )

# rerank_model = AutoModelForCausalLM.from_pretrained(
#     RERANKER_MODEL_PATH,
#     device_map="cuda",
#     local_files_only=True,  # 确保只从本地加载
#     torch_dtype=torch.float16
# ).eval()

# rerank_tokenizer = AutoTokenizer.from_pretrained(
#     RERANKER_MODEL_PATH,  # 直接使用本地路径
#     padding_side="right",
#     local_files_only=True,
#     pad_token="<|endoftext|>"
# )
# embedding_model = qwen3_embedding_0___6b
# rerank_model = qwen3_reranker_0___6b
# MILVUS_URI = 'packages/domain/dp/src/crypto_agent_domain/dp/workflows/common_chat/RAG/dp_papers_milvus_0.6b.db'
# COLLECTION_NAME = "markdown_collection"
# vector_db = Milvus(
#     embedding_function=embedding_model.model,
#     collection_name=COLLECTION_NAME,
#     connection_args={"uri": MILVUS_URI},
# )

# 调试可以先用本地的milvus-lite数据库，正式上线部署前完成数据入库，换成部署的milvus数据库uri
MILVUS_URI = "https://milvus.db.cryptollm.net"
# 与入库时的collection名称保持一致
COLLECTION_NAME = "papers_markdown_collection"
# 实例化向量数据库
vector_store = MilvusVectorStore(
    uri=MILVUS_URI,
    db_name="db_crpyto_dp",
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
