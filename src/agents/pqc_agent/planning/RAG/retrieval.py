import os
from operator import itemgetter

import torch
from langchain_core.documents import Document
from langchain_core.runnables import RunnablePassthrough
from langchain_milvus import Milvus

from models.embedding import qwen3_embedding_0___6b
from models.rerank import qwen3_reranker_0___6b

milvus_retriever = Milvus(
    embedding_function=qwen3_embedding_0___6b.model,
    collection_name="markdown_collection",
    connection_args={"uri": "./src/agents/pqc_agent/planning/RAG/milvus_0.6b.db"},
).as_retriever(search_type="similarity", search_kwargs={"k": 20})


def grade_doc(query: str, doc: Document) -> float:
    inputs = qwen3_reranker_0___6b.tokenizer(
        query,
        doc.page_content,
        truncation="only_second",
        max_length=4096,
        padding="max_length",
        return_tensors="pt",
    ).to(qwen3_reranker_0___6b.model.device)

    with torch.no_grad():
        outputs = qwen3_reranker_0___6b.model(**inputs)
        score = outputs.logits[0, -1, 0].item()
        return score


def rerank(inputs) -> list[Document]:
    print(inputs)
    keywords = inputs["keywords"]
    docs = inputs["docs"]
    k = inputs.get("k", 15)

    try:
        scored_docs = [
            (grade_doc(keywords, doc), doc) for doc in docs if doc.page_content.strip()
        ]
        scored_docs.sort(key=itemgetter(0), reverse=True)
        return [doc for (_, doc) in scored_docs[:k]]
    except Exception as e:
        print(f"重排序过程中出错: {str(e)}")
        return docs[:k]


# ----------------- 示例查询 -----------------
if __name__ == "__main__":
    query = "用户需求\n实现基于 Kyber 算法的网络的量子安全通信"

    chain = (
        RunnablePassthrough.assign(
            docs=itemgetter("keywords") | milvus_retriever.with_fallbacks([])
        )
        | rerank
    )
    results = chain.invoke({"keywords": query, "k": 15})
    
    print(f"查询: '{query}'")
    for i, doc in enumerate(results):
        print(f"\n结果 {i + 1}:")
        print(f"来源文件: {doc.metadata.get('source', '未知')}")
        print(f"内容: {doc.page_content[:200]}...")  # 只打印前200字符避免输出过长
