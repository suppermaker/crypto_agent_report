import os
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_milvus import Milvus
from transformers import AutoModelForCausalLM, AutoTokenizer
import torch

# ----------------- 初始化设置 -----------------
os.environ['HF_ENDPOINT'] = 'https://hf-mirror.com/'

MILVUS_URI = "./milvus_pysnarks_0.6b.db"
COLLECTION_NAME = "pysnarks_collection"

# 预加载模型（全局变量）
embedding_model = HuggingFaceEmbeddings(
    model_name="/home/baichui/ml/ZkpAgent/model_cache/qwen/Qwen3-Embedding-0.6B",
    model_kwargs={"device": "cuda"},
    encode_kwargs={"normalize_embeddings": False}
)

vector_db = Milvus(
    embedding_function=embedding_model,
    collection_name=COLLECTION_NAME,
    connection_args={"uri": MILVUS_URI},
)

rerank_model = AutoModelForCausalLM.from_pretrained(
    "/home/baichui/ml/ZkpAgent/model_cache/qwen/Qwen3-Reranker-0.6B",
    device_map="cuda",
    local_files_only=True,
    torch_dtype=torch.float16
).eval()

rerank_tokenizer = AutoTokenizer.from_pretrained(
    "/home/baichui/ml/ZkpAgent/model_cache/qwen/Qwen3-Reranker-0.6B",
    padding_side="right",
    local_files_only=True,
    pad_token="<|endoftext|>"
)

# ----------------- 查询函数 -----------------
def search_pysnarks_docs(query: str, top_k: int = 10, rerank_top_k: int = 5):
    """
    在pysnarks文档中搜索相关内容
    
    Args:
        query: 查询字符串
        top_k: 初次检索返回的文档数量
        rerank_top_k: 重排序后返回的文档数量
    
    Returns:
        List[Dict]: 包含内容、评分、源文件等信息的文档列表
    """
    try:
        # 第一步：向量检索
        retrieved_docs = vector_db.similarity_search(query, k=top_k)
        if not retrieved_docs:
            return []

        # 第二步：重排序
        scored_docs = []
        for doc in retrieved_docs:
            # 构建重排序输入
            input_text = f"查询: {query}\n文档: {doc.page_content}"
            inputs = rerank_tokenizer(
                input_text, 
                return_tensors="pt", 
                truncation=True, 
                max_length=512,
                padding=True
            ).to("cuda")  # 添加.to("cuda")因为模型在GPU上
            
            # 计算相关性评分
            with torch.no_grad():
                outputs = rerank_model(**inputs)
                # 修复：正确提取评分，取最后一个token的logit
                logits = outputs.logits[:, -1, :]  # 取最后一个位置的logits
                # 如果是二分类，取第二个类别的概率；否则取平均值
                if logits.shape[-1] >= 2:
                    score = torch.sigmoid(logits[:, 1]).item()  # 取正类概率
                else:
                    score = torch.sigmoid(logits.mean()).item()  # 取平均值
            
            scored_docs.append({
                'content': doc.page_content,
                'score': score,
                'metadata': doc.metadata,
                'source': doc.metadata.get('source', ''),
                'filename': doc.metadata.get('filename', '')
            })
        
        # 按评分排序并返回前N个
        scored_docs.sort(key=lambda x: x['score'], reverse=True)
        return scored_docs[:rerank_top_k]
    
    except Exception as e:
        print(f"检索错误: {e}")
        return []

def test_search():
    """测试搜索功能"""
    print("🔍 测试PySNARKs文档检索功能")
    print("-" * 50)
    
    test_queries = [
        "如何使用@snark装饰器",
        "支持的后端系统有哪些",
        "证明生成流程",
        "安装和配置方法",
        "zkinterface是什么"
    ]
    
    for query in test_queries:
        print(f"\n查询: {query}")
        results = search_pysnarks_docs(query, top_k=5, rerank_top_k=3)
        
        if results:
            for i, result in enumerate(results, 1):
                print(f"  {i}. 评分: {result['score']:.3f}")
                print(f"     文件: {result['filename']}")
                print(f"     内容: {result['content'][:100]}...")
        else:
            print("  未找到相关文档")
        print("-" * 30)

if __name__ == "__main__":
    test_search()