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

from crypto_agent.agents.ce_agent.er_analyzing.prompts import prompt_recall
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
def transfer_to_resulting_agent(state: Annotated[dict, InjectedState], config: RunnableConfig) -> Command[
    Literal["resulting_agent"]]: 
    """Transfer to resulting_agent for comprehensive report generation."""

    # 从消息历史中提取所有阶段的测评结果
    all_messages = state.get("messages", [])
    
    # 构建包含所有阶段测评结果的消息
    content_parts = [
        "现在已经完成所有阶段的密码应用安全性评估，以下是各阶段的测评结果汇总：",
        "",
        "**请基于以下所有阶段的测评结果，统计各项数据并生成完整的总体评价报告。**",
        "",
        "## 各阶段测评结果汇总"
    ]
    
    # 提取消息内容（跳过系统消息和工具调用消息）
    for msg in all_messages:
        if hasattr(msg, 'content') and msg.content:
            content_str = str(msg.content) if not isinstance(msg.content, str) else msg.content
            if content_str and len(content_str.strip()) > 50:  # 过滤掉过短的消息
                # 根据内容特征识别阶段
                if "规划" in content_str or "适用指标" in content_str or "不适用指标" in content_str:
                    content_parts.append("\n### 规划阶段测评结果")
                elif "物理和环境安全" in content_str or "身份鉴别（宜）" in content_str or "电子门禁" in content_str:
                    content_parts.append("\n### 物理和环境安全测评结果")
                elif "网络和通信安全" in content_str or "通信实体" in content_str or "重要数据的机密性" in content_str:
                    content_parts.append("\n### 网络和通信安全测评结果")
                elif "设备和计算安全" in content_str or "登录设备" in content_str or "远程管理" in content_str:
                    content_parts.append("\n### 设备和计算安全测评结果")
                elif "应用和数据安全" in content_str or "登录用户" in content_str or "重要数据存储" in content_str:
                    content_parts.append("\n### 应用和数据安全测评结果")
                elif "管理制度" in content_str or "密码应用安全管理制度" in content_str:
                    content_parts.append("\n### 管理制度测评结果")
                elif "人员管理" in content_str or "岗位责任" in content_str or "培训制度" in content_str:
                    content_parts.append("\n### 人员管理测评结果")
                elif "建设运行" in content_str or "密码应用方案" in content_str or "密钥安全管理策略" in content_str:
                    content_parts.append("\n### 建设运行测评结果")
                elif "应急处置" in content_str or "应急策略" in content_str or "事件处置" in content_str:
                    content_parts.append("\n### 应急处置测评结果")
                else:
                    continue
                
                content_parts.append(content_str[:2000])  # 限制每个阶段的输出长度
                content_parts.append("")
    
    # 添加最终说明
    content_parts.extend([
        "",
        "## 任务要求",
        "",
        "请基于以上所有阶段的测评结果：",
        "1. 统计总体数据：测评指标总数、不适用项数、符合项数、部分符合项数、不符合项数、风险等级分布（高风险、中风险、低风险项数）",
        "2. 按层面详细总结：物理和环境安全、网络和通信安全、设备和计算安全、应用和数据安全、管理制度、人员管理、建设运行、应急处置各层面的实现情况和测评结果",
        "3. 生成总体结论：基于所有层面的测评结果，给出系统的总体密码应用安全性评估结论",
        "4. 按照GB/T 39786-2021标准格式，参考以下模板生成完整的总体评价报告：",
        "",
        "本次信息系统商用密码应用安全性评估依据GB/T 39786-2021《信息安全技术 信息系统密码应用基本要求》的第三级别要求，选取的测评指标总数为41项，其中不适用项为[X]项，本次测评不涉及特殊指标。测评结果为：符合项[X]项，部分符合项[X]项，不符合项[X]项。其中，在部分符合和不符合项中：高风险项[X]项，中风险项[X]项，低风险项[X]项。",
        "",
        "请生成完整的总体评价报告。"
    ])

    messages = [
        {
            "role": "user", 
            "content": "\n".join(content_parts)
        }
    ]

    return Command(
        goto="resulting_agent", 
        update={"messages": [RemoveMessage(id=REMOVE_ALL_MESSAGES), *messages]},
        graph=Command.PARENT,
    )
