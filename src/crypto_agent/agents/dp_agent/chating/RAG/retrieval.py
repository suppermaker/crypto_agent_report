import os
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_milvus import Milvus
from transformers import AutoModelForCausalLM, AutoTokenizer
import torch

# ----------------- 初始化设置 -----------------
os.environ['HF_ENDPOINT'] = 'https://hf-mirror.com/'
#os.environ['HF_HUB_OFFLINE'] = '1'  # 启用离线模式

#MILVUS_URI = "./milvus_0.6b.db"
MILVUS_URI = os.path.join(os.path.dirname(__file__), "milvus_0.6b.db")
COLLECTION_NAME = "markdown_collection"

# 预加载模型（全局变量）
embedding_model = HuggingFaceEmbeddings(
    model_name="Qwen/Qwen3-Embedding-0.6B",
    model_kwargs={"device": "cuda:1", "local_files_only": True},
    encode_kwargs={"normalize_embeddings": False}
)

vector_db = Milvus(
    embedding_function=embedding_model,
    collection_name=COLLECTION_NAME,
    connection_args={"uri": MILVUS_URI},
)

rerank_model = AutoModelForCausalLM.from_pretrained(
    "Qwen/Qwen3-Reranker-0.6B",
    device_map="cuda:1",
    local_files_only=True,
    torch_dtype=torch.float16
).eval()

rerank_tokenizer = AutoTokenizer.from_pretrained(
    "Qwen/Qwen3-Reranker-0.6B",
    padding_side="right",
    local_files_only=True,
    pad_token="<|endoftext|>"
)

# ----------------- 查询函数 -----------------
def search_with_rerank(query: str, top_k: int = 10, rerank_top_k: int = 5):
    try:
        # 第一步：向量检索
        retrieved_docs = vector_db.similarity_search(query, k=top_k)
        print(f"向量检索返回 {len(retrieved_docs)} 个文档")
        if not retrieved_docs:
            print("未检索到任何文档")
            return []

        # 第二步：重排序
        scored_docs = []
        valid_docs = 0
        for doc in retrieved_docs:
            if not doc.page_content.strip():
                print("发现空文档内容")
                continue
            valid_docs += 1

            inputs = rerank_tokenizer(
                query,
                doc.page_content,
                truncation='only_second',
                max_length=4096,
                padding='max_length',
                return_tensors="pt"
            ).to(rerank_model.device)

            with torch.no_grad():
                outputs = rerank_model(**inputs)
                score = outputs.logits[0, -1, 0].item()

            scored_docs.append((score, doc))

        print(f"有效文档数: {valid_docs}, 重排序后文档数: {len(scored_docs)}")
        
        # 按分数排序并返回前k个结果
        scored_docs.sort(key=lambda x: x[0], reverse=True)
        result = [doc for (score, doc) in scored_docs[:rerank_top_k]]
        print(f"最终返回结果数: {len(result)}")
        return result

    except Exception as e:
        print(f"检索过程中出错: {str(e)}")
        return retrieved_docs[:rerank_top_k] if retrieved_docs else []

# ----------------- 示例查询 -----------------
if __name__ == "__main__":
    query = "用户需求\n为一个优化器添加隐私模块,使得它能满足差分隐私"
    results = search_with_rerank(query, top_k=20, rerank_top_k=10)

    print(f"查询: '{query}'")
    for i, doc in enumerate(results):
        print(f"\n结果 {i + 1}:")
        print(f"来源文件: {doc.metadata.get('source', '未知')}")
        print(f"内容: {doc.page_content[:200]}...")  # 只打印前200字符避免输出过长