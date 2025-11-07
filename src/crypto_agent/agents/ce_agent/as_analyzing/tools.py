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

from crypto_agent.agents.ce_agent.as_analyzing.prompts import prompt_recall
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
def transfer_to_pm_analyzing_agent(state: Annotated[dict, InjectedState], config: RunnableConfig) -> Command[
    Literal["pm_analyzing_agent"]]: 
    """Transfer to pm_analyzing_agent for personnel management analysis."""

    messages = [
        {
            "role": "user", 
            "content": f"""
            现在已经完成系统的管理制度分析，结果如下：
            
            {state["messages"][-1].content}
            
            接下来要分析系统的人员管理，请重点关注：
            1、了解并遵守密码相关法律法规和密码管理制度（应）：相关人员应了解并遵守密码相关法律法规、密码应用安全管理制度
            2、建立密码应用岗位责任制度（应）：应建立密码应用岗位责任制度，明确各岗位在安全系统中的职责和权限，包括设置密钥管理员、密码安全审计员、密码操作员等关键安全岗位，对关键岗位建立多人共管机制，职责互相制约互相监督
            3、建立上岗人员培训制度（应）：应建立上岗人员培训制度，对于涉及密码的操作和管理的人员进行专门培训，确保其具备岗位所需专业技能
            4、定期进行安全岗位人员考核（应）：应定期对密码应用安全岗位人员进行考核
            5、建立关键岗位人员保密制度和调离制度（应）：应建立关键人员保密制度和调离制度，签订保密合同，承担保密义务
            """
        }
    ]

    return Command(
        goto="pm_analyzing_agent", 
        update={"messages": [RemoveMessage(id=REMOVE_ALL_MESSAGES), *messages]},
        graph=Command.PARENT,
    )
