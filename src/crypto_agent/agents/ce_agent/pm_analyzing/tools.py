import os
from typing import Annotated, Literal

import torch
from langchain.tools import tool
from langchain_core.messages import RemoveMessage
from langchain_core.runnables import RunnableConfig
from langchain_milvus import Milvus
from langgraph.graph.message import REMOVE_ALL_MESSAGES
from langgraph.prebuilt import InjectedState
from langgraph.types import Command

from crypto_agent.agents.ce_agent.pm_analyzing.prompts import prompt_recall
from crypto_agent.models.embedding import qwen3_embedding_0___6b
from crypto_agent.models.rerank import qwen3_reranker_0___6b

# ----------------- 初始化设置 -----------------
os.environ['HF_ENDPOINT'] = 'https://hf-mirror.com/'

MILVUS_URI = os.path.abspath(os.path.join(os.path.dirname(__file__), 'RAG', 'milvus_0.6b.db'))
COLLECTION_NAME = "markdown_collection"
vector_db = Milvus(
    embedding_function=qwen3_embedding_0___6b.model,
    collection_name=COLLECTION_NAME,
    connection_args={"uri": MILVUS_URI},
)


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

        return str([doc for (score, doc) in scored_docs[:15]]) + prompt_recall

    except Exception as e:
        print(f"检索过程中出错: {str(e)}")
        return retrieved_docs[:15] if retrieved_docs else []


@tool
def transfer_to_co_analyzing_agent(state: Annotated[dict, InjectedState], config: RunnableConfig) -> Command[
    Literal["co_analyzing_agent"]]: 
    """Transfer to co_analyzing_agent for construction and operation analysis."""

    messages = [
        {
            "role": "user", 
            "content": f"""
            现在已经完成系统的人员管理分析，结果如下：
            
            {state["messages"][-1].content}
            
            接下来要分析系统的建设运行，请重点关注：
            1、制定密码应用方案（应）：应依据密码相关标准和密码应用需求，制定密码应用方案
            2、制定密钥安全管理策略（应）：应根据密码应用方案，确定系统涉及的密钥种类、体系及其生存周期环节，各环节密钥管理要求参照GB/T 39786—2021的附录B
            3、制定实施方案（应）：应按照应用方案实施建设
            4、投入运行前进行密码应用安全性评估（应）：投入运行前应进行密码应用安全性评估，评估通过后系统方可正式运行
            5、定期开展密码应用安全性评估及攻防对抗演习（应）：在运行过程中，应严格执行既定的密码应用安全管理制度，应定期开展密码应用安全性评估及攻防对抗演习，并根据评估结果进行整改
            """
        }
    ]

    return Command(
        goto="co_analyzing_agent", 
        update={"messages": [RemoveMessage(id=REMOVE_ALL_MESSAGES), *messages]},
        graph=Command.PARENT,
    )
