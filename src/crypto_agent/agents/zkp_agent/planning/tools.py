import os
import re
from typing import Annotated, Literal

from langchain.tools import tool
from langchain_core.messages import RemoveMessage
from langchain_core.runnables import RunnableConfig
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_milvus import Milvus
from langgraph.graph.message import REMOVE_ALL_MESSAGES
from langgraph.prebuilt import InjectedState
from langgraph.types import Command
from transformers import AutoModelForCausalLM, AutoTokenizer
import torch

from ..coding.utils.utils import get_task_instruction
from .prompts import prompt_recall
from crypto_agent.toolkits.code_search.plugins.location_tools.repo_ops.repo_ops import set_current_issue

# ----------------- 初始化设置 -----------------
os.environ['HF_ENDPOINT'] = 'https://hf-mirror.com/'

# 使用本地模型路径（相对于项目根目录）
MODEL_CACHE_DIR = os.getenv("MODEL_PATH", "workspace/model_cache")
EMBEDDING_MODEL_PATH = os.getenv(
    "EMBEDDING_MODEL_PATH", 
    os.path.join(MODEL_CACHE_DIR, "qwen/Qwen3-Embedding-0.6B")
)
RERANKER_MODEL_PATH = os.getenv(
    "RERANKER_MODEL_PATH", 
    os.path.join(MODEL_CACHE_DIR, "qwen/Qwen3-Reranker-0.6B")
)

# 延迟加载：只在需要时才初始化这些变量
_embedding_model = None
_rerank_model = None
_rerank_tokenizer = None
_vector_db = None

def get_embedding_model():
    """延迟加载 embedding 模型"""
    global _embedding_model
    if _embedding_model is None:
        _embedding_model = HuggingFaceEmbeddings(
            model_name=EMBEDDING_MODEL_PATH,
            model_kwargs={"device": "cuda"},
            encode_kwargs={"normalize_embeddings": False}
        )
    return _embedding_model

def get_rerank_model():
    """延迟加载 rerank 模型"""
    global _rerank_model
    if _rerank_model is None:
        _rerank_model = AutoModelForCausalLM.from_pretrained(
            RERANKER_MODEL_PATH,
            device_map="auto",
            local_files_only=True,
            torch_dtype=torch.float16
        ).eval()
    return _rerank_model

def get_rerank_tokenizer():
    """延迟加载 rerank tokenizer"""
    global _rerank_tokenizer
    if _rerank_tokenizer is None:
        _rerank_tokenizer = AutoTokenizer.from_pretrained(
            RERANKER_MODEL_PATH,
            padding_side="right",
            local_files_only=True,
            pad_token="<|endoftext|>"
        )
    return _rerank_tokenizer

def get_vector_db():
    """延迟加载向量数据库"""
    global _vector_db
    if _vector_db is None:
        # 使用 Milvus Lite（本地文件数据库）
        # 数据库文件路径相对于 planning/RAG/ 目录
        current_dir = os.path.dirname(os.path.abspath(__file__))
        MILVUS_URI = os.path.join(current_dir, "RAG", "milvus_pysnarks_0.6b.db")
        COLLECTION_NAME = "pysnarks_collection"
        _vector_db = Milvus(
            embedding_function=get_embedding_model(),
            collection_name=COLLECTION_NAME,
            connection_args={"uri": MILVUS_URI}
        )
    return _vector_db

# ----------------- 查询函数 -----------------
@tool
def recall(keywords: str):
    """
    Search for relevant zero-knowledge proof documents in the vector database and return the top k results.
    Args:
        keywords: The keywords to search for ZKP-related content.
    Returns:
        A list of documents that are relevant to the zero-knowledge proof query.
    """
    try:
        # 延迟加载模型和数据库
        vector_db = get_vector_db()
        rerank_model = get_rerank_model()
        rerank_tokenizer = get_rerank_tokenizer()
        
        # 第一步：向量检索
        retrieved_docs = vector_db.similarity_search(keywords, k=20)
        if not retrieved_docs:
            # 如果没有检索到文档，返回提示信息而不是空列表
            return "目前知识库中没有相关文档。请基于您的专业知识来回答问题，或者建议用户提供更多具体信息。"

        # 第二步：重排序
        scored_docs = []
        for doc in retrieved_docs:
            if not doc.page_content.strip():
                continue

            inputs = rerank_tokenizer(
                keywords,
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

        # 按分数排序并返回前k个结果
        scored_docs.sort(key=lambda x: x[0], reverse=True)
        
        # 返回重排序后的结果
        return str([doc for _, doc in scored_docs[:15]]) + prompt_recall

    except Exception as e:
        print(f"检索过程中出错: {str(e)}")
        return f"知识库检索遇到问题: {str(e)}。请基于通用知识回答，或建议用户提供更多信息。"

# ----------------- 示例查询 -----------------
# if __name__ == "__main__":
#     query = "用户需求\n实现snark证明算法"
#     results = recall(query)

#     print(f"查询: '{query}'")
#     for i, doc in enumerate(results):
#         print(f"\n结果 {i + 1}:")
#         print(f"来源文件: {doc.metadata.get('source', '未知')}")
#         print(f"内容: {doc.page_content[:200]}...")  # 只打印前200字符避免输出过长


@tool
def transfer_to_coding_agent(state: Annotated[dict, InjectedState]) -> Command[
    Literal["coding_agent"]]:
    """Transfer to coding_agent."""
    INDEX_PATH = os.environ.get("INDEX_PATH")
    repo_name = "pysnark"
    os.environ['GRAPH_INDEX_DIR'] = f'{INDEX_PATH}/index/graph_index_v2.3'
    os.environ['BM25_INDEX_DIR'] = f'{INDEX_PATH}/index/BM25_index'

    # 收集完整的需求信息（包括多轮对话）
    conversation_history = []
    for msg in state["messages"]:
        # LangChain消息对象使用type属性而不是role
        msg_type = msg.type if hasattr(msg, 'type') else 'unknown'
        content = msg.content if hasattr(msg, 'content') else str(msg)
        
        # 只收集用户和助手的对话，过滤系统消息
        # LangChain的type值: 'human', 'ai', 'system', 'tool'等
        if msg_type in ['human', 'ai']:
            conversation_history.append(f"{msg_type}: {content}")
    
    # 将完整对话历史合并为需求说明
    full_problem_statement = "\n\n".join(conversation_history)

    custom_instance = {
        'instance_id': repo_name,
        'repo': repo_name,
        'base_commit': 'main',
        'problem_statement': full_problem_statement,  # 使用完整对话历史
        'patch': ''
    }

    print(f"正在初始化仓库上下文: {repo_name}")
    set_current_issue(instance_data=custom_instance)

    messages = [
        {
            "role": "user",
            "content": get_task_instruction(custom_instance, include_pr=True, include_hint=True),
        }
    ]

    return Command(
        goto="coding_agent",
        update={"messages": [RemoveMessage(id=REMOVE_ALL_MESSAGES), *messages]},
        graph=Command.PARENT,
    )