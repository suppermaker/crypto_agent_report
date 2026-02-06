import logging
from typing import Any, Dict, List, Optional

from crypto_agent_infra.llm.embedding.qwen import qwen_text_embedding_v4
from crypto_agent_infra.llm.rerank.qwen import qwen3_reranker
from crypto_agent_infra.storage.vector.milvus_store import MilvusVectorStore

logger = logging.getLogger(__name__)


def vector_search_with_format_output(
    query: str,
    vector_store: MilvusVectorStore,
    collection_name: str = "default_collection",
    top_k: int = 15,
    rerank_top_n: int = 10,
    prompt_after: str = "",
) -> str:
    """
    在向量数据库中搜索与查询相关的文档。

    Args:
        query: 搜索查询语句
        vector_store: 指定使用的向量存储实例
        collection_name: 可选，指定搜索的集合名称
        top_k: 可选，初始向量检索数量，默认15
        rerank_top_n: 可选，重排序后返回的文档数量，默认10
        prompt_after: 可选，附加在结果后的提示信息

    Returns:
        相关文档的文本内容，用换行分隔
    """

    results = vector_search_with_rerank(
        keywords=query,
        vector_store=vector_store,
        collection_name=collection_name,
        top_k=top_k,
        rerank_top_n=rerank_top_n,
    )

    if not results:
        return "未找到相关文档。"

    # 格式化输出
    formatted_results = []
    for i, doc in enumerate(results, 1):
        content = doc.get("page_content", "")
        score = doc.get("rerank_score", 0)
        source = doc.get("metadata", {}).get("source", "未知来源")
        formatted_results.append(
            f"[{i}] (相关度: {score:.3f}) 来源: {source}\n{content}\n"
        )

    return "\n---\n".join(formatted_results) + prompt_after


def vector_search_with_rerank(
    keywords: str,
    vector_store: MilvusVectorStore,
    collection_name: str,
    embed_fn=qwen_text_embedding_v4,
    top_k: int = 25,
    rerank_top_n: int = 15,
    output_fields: Optional[List[str]] = None,
    filter_expr: Optional[str] = None,
    vector_field: str = "vector",
) -> List[Dict[str, Any]]:
    """
    从向量数据库中召回相关文档，并使用 Qwen3 Reranker 进行重排序。

    Args:
        keywords: 搜索关键词
        vector_store: MilvusVectorStore 实例
        collection_name: 集合名称
        embed_fn: embedding 函数，默认 qwen_text_embedding_v4
        top_k: 初始向量检索数量
        rerank_top_n: 重排序后返回的文档数量
        output_fields: 需要返回的字段列表，None 则返回所有字段
        filter_expr: Milvus 过滤表达式，例如 "field_name > 100"

    Returns:
        List[Dict]: 重排序后的文档列表，每个文档包含：
            - page_content: 文本内容
            - metadata: 元数据
            - score: 重排序分数
            - vector_score: 原始向量相似度分数（如有）
    """
    if not keywords or not keywords.strip():
        logger.warning("Empty query provided to recall function")
        return []

    try:
        # 1. 生成查询向量
        query_vector = embed_fn([keywords])
        if not query_vector or len(query_vector) == 0:
            logger.error("Failed to generate query embedding")
            return []

        # 2. 向量检索 - 获取候选文档
        search_results = vector_store.search(
            col_name=collection_name,
            vectors=[query_vector[0]],  # Milvus search 接受 List[List[float]]
            limit=top_k,
            filter_expr=filter_expr,
            output_fields=output_fields or ["*"],
            vector_field=vector_field,
        )

        # search_results 是 List[List[VectorSearchResult]]
        candidates = []
        for hit_list in search_results:  # 每个查询对应一个 hit_list
            for hit in hit_list:
                content = (
                    hit.metadata.get("text")
                    or hit.metadata.get("content")
                    or hit.metadata.get("page_content", "")
                )
                if content and content.strip():
                    candidates.append(
                        {
                            "page_content": content,
                            "metadata": {
                                k: v
                                for k, v in hit.metadata.items()
                                if k
                                not in {
                                    "text",
                                    "content",
                                    "page_content",
                                    vector_field,
                                    # Backward-compat: common vector field names
                                    "embedding",
                                    "vector",
                                }
                            },
                            "vector_score": hit.score,
                            "id": hit.id,
                        }
                    )

        if not candidates:
            logger.info(f"No documents found for query: {keywords}")
            return []

        logger.info(f"Retrieved {len(candidates)} candidates from vector store")

        # 3. Rerank 重排序
        doc_contents = [doc["page_content"] for doc in candidates]
        rerank_results = qwen3_reranker(
            query=keywords,
            documents=doc_contents,
            top_n=min(rerank_top_n, len(candidates)),
        )

        # 4. 根据重排序结果重组文档
        final_docs = []
        seen_ids = set()

        for result in rerank_results:
            idx = result.get("index")
            if idx is None or idx < 0 or idx >= len(candidates):
                continue

            # 避免重复
            doc_id = candidates[idx].get("id")
            if doc_id in seen_ids:
                continue
            seen_ids.add(doc_id)

            doc = candidates[idx].copy()
            doc["rerank_score"] = result.get("score", 0.0)
            final_docs.append(doc)

        logger.info(f"Returning {len(final_docs)} documents after reranking")

        return final_docs

    except Exception as e:
        logger.error(f"Error in recall function: {str(e)}", exc_info=True)
        # 异常时返回空列表，避免阻塞主流程
        return []
