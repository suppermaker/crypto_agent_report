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

from crypto_agent.agents.ce_agent.ads_analyzing.prompts import prompt_recall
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
def transfer_to_as_analyzing_agent(state: Annotated[dict, InjectedState], config: RunnableConfig) -> Command[
    Literal["as_analyzing_agent"]]:  
    """Transfer to as_analyzing_agent for assessment system (management system) analysis."""

    messages = [
        {
            "role": "user", 
            "content": f"""
            现在已经完成系统的应用和数据安全分析，结果如下：
            
            {state["messages"][-1].content}
            
            接下来要分析系统的管理制度，请重点关注：
            1、具备密码应用安全管理制度（应）：应具备密码应用安全管理制度，包括密码人员管理、密钥管理、建设运行、应急处置、密码软硬件及介质管理等制度
            2、密钥管理规则（应）：应根据密码应用方案建立相应密钥管理规则
            3、建立操作规程（应）：应对管理人员或操作人员执行的日常管理操作建立操作规程
            4、定期修订安全管理制度（应）：应定期对密码应用安全管理制度和操作规程的合理性和适用性进行论证和审定
            5、明确管理制度发布流程（应）：应明确相关密码应用安全管理制度和操作规程的发布流程并进行版本控制
            6、制度执行过程记录留存（应）：应具有密码应用操作规程的相关执行记录并妥善保存
            """
        }
    ]

    return Command(
        goto="as_analyzing_agent",  
        update={"messages": [RemoveMessage(id=REMOVE_ALL_MESSAGES), *messages]},
        graph=Command.PARENT,
    )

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

