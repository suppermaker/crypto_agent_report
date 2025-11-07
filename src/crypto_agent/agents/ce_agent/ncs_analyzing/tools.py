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

from crypto_agent.agents.ce_agent.ncs_analyzing.prompts import prompt_recall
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


@tool
def transfer_to_ecs_analyzing_agent(state: Annotated[dict, InjectedState], config: RunnableConfig) -> Command[
    Literal["ecs_analyzing_agent"]]: 
    """Transfer to ecs_analyzing_agent for equipment and computing security analysis."""

    # 直接传递当前的消息状态
    
    messages = [
        {
            "role": "user", 
            "content": f"""
            现在已经完成系统的网络和通信安全分析，结果如下：
            
            {state["messages"][-1].content}
            
            接下来要分析系统的设备和计算安全，请重点关注：
            1、身份鉴别：应采用密码技术对登录设备的用户进行身份鉴别，保证用户身份的真实性
            2、远程管理通道安全：远程管理设备时，应采用密码技术建立安全的信息传输通道
            3、系统资源访问控制信息完整性：宜采用密码技术保证系统资源访问控制信息的完整性
            4、重要信息资源安全标记完整性：宜采用密码技术保证设备中的重要信息资源安全标记的完整性
            5、日志记录完整性：宜采用密码技术保证日志记录的完整性
            6、重要可执行程序完整性、重要可执行程序来源真实性：宜采用密码技术对重要可执行程序进行完整性保护，并对其来源进行真实性验证
            """
        }
    ]

    return Command(
        goto="ecs_analyzing_agent",  # 修改目标智能体
        update={"messages": [RemoveMessage(id=REMOVE_ALL_MESSAGES), *messages]},
        graph=Command.PARENT,
    )
