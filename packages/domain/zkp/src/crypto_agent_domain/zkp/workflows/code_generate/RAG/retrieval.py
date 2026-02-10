"""ZKP RAG Retrieval 模块。

提供向量检索和重排序功能，使用延迟导入避免依赖冲突。
"""
import os
from typing import List, Optional, TYPE_CHECKING

os.environ["HF_ENDPOINT"] = "https://hf-mirror.com/"

# Milvus 配置
MILVUS_URI = "packages/domain/zkp/src/crypto_agent_domain/zkp/workflows/code_generate/RAG/milvus_zkp_0.6b.db"
COLLECTION_NAME = "zkp_markdown_collection"

# 延迟初始化（避免导入时依赖冲突）
_vector_db = None
_embedding_model = None
_reranker_model = None
_reranker_tokenizer = None
_rag_initialized = False


def _lazy_init_rag() -> bool:
    """延迟初始化 RAG 相关组件。"""
    global _vector_db, _embedding_model, _reranker_model, _reranker_tokenizer, _rag_initialized
    
    if _rag_initialized:
        return _vector_db is not None
    
    _rag_initialized = True
    
    try:
        from langchain_milvus import Milvus
        from langchain_huggingface import HuggingFaceEmbeddings
        
        # 使用通用的 HuggingFace embeddings
        embedding_model_name = os.environ.get(
            "ZKP_EMBEDDING_MODEL", 
            "sentence-transformers/all-MiniLM-L6-v2"
        )
        _embedding_model = HuggingFaceEmbeddings(
            model_name=embedding_model_name,
            model_kwargs={"device": os.environ.get("EMBEDDING_DEVICE", "cpu")},
            encode_kwargs={"normalize_embeddings": False},
        )
        
        # Reranker 暂时禁用（可选功能）
        _reranker_model = None
        _reranker_tokenizer = None
        
        _vector_db = Milvus(
            embedding_function=_embedding_model,
            collection_name=COLLECTION_NAME,
            connection_args={"uri": MILVUS_URI},
        )
        return True
    except ImportError as e:
        print(f"[ZKP RAG] 依赖未安装: {e}")
        return False
    except Exception as e:
        print(f"[ZKP RAG] 初始化失败: {e}")
        return False


def retrieve_and_rerank(
    query: str,
    k_retrieve: int = 25,
    k_return: int = 15,
    library_filter: Optional[str] = None,
) -> List[str]:
    """
    检索并重排序 ZKP 相关文档。

    Args:
        query: 查询关键词。
        k_retrieve: 初始检索数量。
        k_return: 最终返回数量。
        library_filter: 可选的库过滤器（'arkworks', 'circom', 'halo2', 'gnark'）。

    Returns:
        重排序后的文档内容列表。
    """
    if not _lazy_init_rag():
        print("[ZKP RAG] RAG 系统未就绪，返回空结果")
        return []
    
    try:
        # 第一步：向量检索
        if library_filter:
            # 带过滤条件的检索
            retrieved_docs = _vector_db.similarity_search(
                query,
                k=k_retrieve,
                filter={"library": library_filter},
            )
        else:
            retrieved_docs = _vector_db.similarity_search(query, k=k_retrieve)

        if not retrieved_docs:
            return []

        # 如果没有 reranker，直接返回检索结果
        if _reranker_model is None:
            return [doc.page_content for doc in retrieved_docs[:k_return]]

        # 第二步：重排序（如果可用）
        import torch
        scored_docs = []
        for doc in retrieved_docs:
            if not doc.page_content.strip():
                continue

            inputs = _reranker_tokenizer(
                query,
                doc.page_content,
                truncation="only_second",
                max_length=4096,
                padding="max_length",
                return_tensors="pt",
            ).to(_reranker_model.device)

            with torch.no_grad():
                outputs = _reranker_model(**inputs)
                score = outputs.logits[0, -1, 0].item()

            scored_docs.append((score, doc))

        # 按分数排序并返回
        scored_docs.sort(key=lambda x: x[0], reverse=True)

        return [doc.page_content for (score, doc) in scored_docs[:k_return]]

    except Exception as e:
        print(f"[ZKP RAG] 检索过程中出错: {str(e)}")
        return []


def simple_retrieve(query: str, k: int = 10) -> List[str]:
    """
    简单向量检索（不使用重排序）。

    Args:
        query: 查询关键词。
        k: 返回数量。

    Returns:
        检索到的文档内容列表。
    """
    if not _lazy_init_rag():
        return []
    
    try:
        retrieved_docs = _vector_db.similarity_search(query, k=k)
        return [doc.page_content for doc in retrieved_docs]
    except Exception as e:
        print(f"[ZKP RAG] 简单检索出错: {str(e)}")
        return []
