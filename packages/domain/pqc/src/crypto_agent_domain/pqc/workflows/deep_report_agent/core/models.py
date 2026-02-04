from __future__ import annotations

import os

from langchain_litellm import ChatLiteLLM
import requests
from litellm import embedding
from typing import List, Any, Optional, Dict


qwen3_max = ChatLiteLLM(
    model="openai/qwen3-max",
    api_base="https://dashscope.aliyuncs.com/compatible-mode/v1",
    api_key=os.getenv("QWEN_API_KEY"),
    streaming=False,
)


def qwen_text_embedding_v4(
    text: List[str],
    api_key: str | None = None,
) -> list[list[float]]:
    """Get text embeddings from Qwen V4 Embedding API.
    Args:
        text: The input text to be embedded.
        api_key: The API key for authentication. If None, will use the 'QWEN_API_KEY' environment variable.
    Returns:
        A list of embeddings (one per input), each embedding is a list of floats.
    """
    if api_key is None:
        api_key = os.getenv("QWEN_API_KEY")
    api_base = "https://dashscope.aliyuncs.com/compatible-mode/v1"
    embedding_response = embedding(
        input=text,
        model="openai/text-embedding-v4",
        encoding_format="float",
        api_base=api_base,
        api_key=api_key,
    )
    out: list[list[float]] = []
    for item in embedding_response.data:
        emb = (
            item.get("embedding")
            if isinstance(item, dict)
            else getattr(item, "embedding", None)
        )
        if isinstance(emb, list):
            out.append([float(x) for x in emb])
    return out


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


class QwenTextEmbeddingV4Embeddings:
    def __init__(self, *, api_key: str | None = None) -> None:
        self._api_key = api_key

    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        return qwen_text_embedding_v4(text=texts, api_key=self._api_key)

    def embed_query(self, text: str) -> List[float]:
        out = qwen_text_embedding_v4(text=[text], api_key=self._api_key)
        return out[0] if out else []


embed_model = QwenTextEmbeddingV4Embeddings()
rerank_model = qwen3_reranker
default_model = qwen3_max
