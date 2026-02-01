import os
from typing import Any, Dict, List, Optional

import requests


def qwen3_reranker(
    query: str,
    documents: List[str],
    api_key: Optional[str] = None,
    model: str = "qwen3-rerank",
    top_n: Optional[int] = None,
    instruct: str = "Given a web search query, retrieve relevant passages that answer the query.",
) -> List[Dict[str, Any]]:
    """
    阿里云百炼 Rerank 简单封装

    Args:
        query: 查询文本
        documents: 待排序文档列表
        api_key: 百炼 API Key（默认从环境变量 QWEN_API_KEY 读取）
        model: 模型名称，默认 qwen3-rerank
        top_n: 返回前 N 个结果，默认全部返回
        instruct: 排序指令

    Returns:
        排序后的结果列表，每项包含 index, relevance_score, document
        示例：[{'index': 2, 'relevance_score': 0.95, 'document': '文本内容...'}, ...]
    """
    api_key = api_key or os.environ.get("QWEN_API_KEY")

    payload = {
        "model": model,
        "query": query,
        "documents": documents,
        "top_n": top_n or len(documents),
    }

    if instruct:
        payload["instruct"] = instruct

    resp = requests.post(
        "https://dashscope.aliyuncs.com/compatible-api/v1/reranks",
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        json=payload,
    )
    resp.raise_for_status()

    return resp.json()["results"]


if __name__ == "__main__":
    query = "What is the capital of France?"
    documents = [
        "Paris is the capital of France.",
        "Berlin is the capital of Germany.",
        "Madrid is the capital of Spain.",
    ]
    scores = qwen3_reranker(query, documents)
    print(scores)
