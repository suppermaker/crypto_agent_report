import os
from typing import Annotated, Literal

import torch
from langchain.tools import tool
from langchain_core.messages import RemoveMessage
from langchain_core.runnables import RunnableConfig
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_milvus import Milvus
from langgraph.graph.message import REMOVE_ALL_MESSAGES
from langgraph.prebuilt import InjectedState
from langgraph.types import Command
from transformers import AutoModelForCausalLM, AutoTokenizer

from crypto_agent.agents.he_agent.coding.utils.utils import get_task_instruction
from crypto_agent.models.embedding import qwen3_embedding_0___6b
from crypto_agent.models.rerank import qwen3_reranker_0___6b
from crypto_agent.toolkits.code_search.plugins.location_tools.repo_ops.repo_ops import set_current_issue
from crypto_agent.agents.he_agent.searching.prompts import prompt_answering
# ----------------- 初始化设置 -----------------
os.environ['HF_ENDPOINT'] = 'https://hf-mirror.com/'

EMBEDDING_MODEL_PATH = os.getenv("EMBEDDING_MODEL_PATH", "Qwen/Qwen3-Embedding-0.6B")
RERANKER_MODEL_PATH = os.getenv("RERANKER_MODEL_PATH", "Qwen/Qwen3-Reranker-0.6B")


MILVUS_URI = './src/crypto_agent/agents/he_agent/searching/RAG/milvus_0.6b.db'
COLLECTION_NAME = "markdown_collection"
vector_db = Milvus(
    embedding_function=qwen3_embedding_0___6b.model,
    collection_name=COLLECTION_NAME,
    connection_args={"uri": MILVUS_URI},
)




# ----------------- 查询函数 -----------------
@tool
def search(keywords: str):
    """
    Search for relevant documents in the vector database and return the top k results.
    Args:
        keywords: The keywords to search for.
    Returns:
        A list of documents that are relevant to the query.
    """
    try:
        # 第一步：向量检索
        retrieved_docs = vector_db.similarity_search(keywords, k=20)
        if not retrieved_docs:
            return []

        # 第二步：重排序
        scored_docs = []
        for doc in retrieved_docs:
            if not doc.page_content.strip():
                continue

            inputs = qwen3_reranker_0___6b.tokenizer(
                keywords,
                doc.page_content,
                truncation='only_second',
                max_length=4096,
                padding='max_length',
                return_tensors="pt"
            ).to(qwen3_reranker_0___6b.model.device)

            with torch.no_grad():
                outputs = qwen3_reranker_0___6b.model(**inputs)
                score = outputs.logits[0, -1, 0].item()

            scored_docs.append((score, doc))

        # 按分数排序并返回前k个结果
        scored_docs.sort(key=lambda x: x[0], reverse=True)

        return str([doc for (score, doc) in scored_docs[:15]]) + prompt_answering

    except Exception as e:
        print(f"检索过程中出错: {str(e)}")
        return retrieved_docs[:15] if retrieved_docs else []


@tool
def transfer_to_planning_agent(state: Annotated[dict, InjectedState]) -> Command[
    Literal["planning_agent"]]:
    """Transfer to planning_agent."""
 
    return Command(
        goto="planning_agent",
        graph=Command.PARENT,
    )

@tool
def finish():
    """
    Finish the interaction when the task is complete OR if the assistant cannot proceed further with the task.
    """
    return "Task completed. No further action required."
