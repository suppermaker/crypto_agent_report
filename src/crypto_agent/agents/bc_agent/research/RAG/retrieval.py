import logging
from operator import itemgetter

import torch
from langchain_core.documents import Document
from langchain_milvus import Milvus
from langsmith import traceable
from langsmith.run_helpers import get_current_run_tree

from crypto_agent.models.embedding import qwen3_embedding_0___6b
from crypto_agent.models.rerank import qwen3_reranker_0___6b

logger = logging.getLogger(__name__)


RAG_DB_URI = "./src/crypto_agent/agents/bc_agent/research/RAG/milvus_0.6b.db"

milvus_retriever = Milvus(
    embedding_function=qwen3_embedding_0___6b.model,
    collection_name="markdown_collection",
    connection_args={"uri": RAG_DB_URI},
).as_retriever(search_type="similarity", search_kwargs={"k": 20})


def grade_doc(query: str, document: Document) -> float:
    """Return the reranker relevance score for `document` with respect to `query`.

    Args:
        query: Keyword string describing the desired content.
        document: Candidate document retrieved from the vector store.

    Returns:
        A relevance score produced by the reranker model.
    """
    inputs = qwen3_reranker_0___6b.tokenizer(
        query,
        document.page_content,
        truncation="only_second",
        max_length=4096,
        padding="max_length",
        return_tensors="pt",
    ).to(qwen3_reranker_0___6b.model.device)

    with torch.no_grad():
        outputs = qwen3_reranker_0___6b.model(**inputs)
        score = outputs.logits[0, -1, 0].item()
        return score


@traceable(run_type="embedding", name="Qwen3 Reranker")
def rerank(query: str, documents: list[Document], k: int = 15) -> list[Document]:
    """Order documents by descending relevance using the reranker score.

    Args:
        keywords: Keyword string describing the desired content.
        documents: List of candidate documents retrieved from the vector store.
        k: Number of top documents to return.

    Returns:
        List of the top-k most relevant documents.
    """

    try:
        scored_docs = [
            (grade_doc(query, doc), doc)
            for doc in documents
            if doc.page_content.strip()
        ]
        scored_docs.sort(key=itemgetter(0), reverse=True)
        return [doc for (_, doc) in scored_docs[:k]]
    except Exception:
        run = get_current_run_tree()
        run.add_event("Reranking failed, returning unranked documents.", metadata={})
        logging.warning(
            "Reranking failed, returning unranked documents.", exc_info=True
        )
        return documents[:k]
