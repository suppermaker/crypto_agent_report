"""
ABE retrieval script (vector search + rerank).

Usage:
    python scripts/data_pipelines/abe/retrieval.py

Requires:
    - QWEN_API_KEY
    - Milvus DB created by test.py or your own pipeline
"""
import os
from typing import List, Dict, Any

from crypto_agent_capabilities.vector_search import vector_search_with_rerank
from crypto_agent_infra.storage.vector.milvus_store import MilvusVectorStore


MILVUS_URI = os.getenv("MILVUS_URI", "./local_test.db")
COLLECTION_NAME = os.getenv("MILVUS_COLLECTION", "markdown_collection")


def search_with_rerank(query: str, top_k: int = 20, rerank_top_n: int = 10) -> List[Dict[str, Any]]:
    store = MilvusVectorStore(uri=MILVUS_URI, db_name="default", user="", pwd="")
    return vector_search_with_rerank(
        keywords=query,
        vector_store=store,
        collection_name=COLLECTION_NAME,
        top_k=top_k,
        rerank_top_n=rerank_top_n,
        output_fields=["text", "source", "file_name", "Header1", "Header2"],
    )


if __name__ == "__main__":
    query = "ABE policy encryption and decryption flow"
    results = search_with_rerank(query, top_k=20, rerank_top_n=10)

    print(f"Query: {query}")
    for i, doc in enumerate(results, 1):
        meta = doc.get("metadata", {})
        print(f"\nResult {i}:")
        print(f"Source: {meta.get('source', 'unknown')}")
        print(f"Score: {doc.get('rerank_score', 0.0):.4f}")
        content = doc.get("page_content", "")
        print(content[:200] + ("..." if len(content) > 200 else ""))
