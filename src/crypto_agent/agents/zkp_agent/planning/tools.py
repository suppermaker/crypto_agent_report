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
def transfer_to_coding_agent(state: Annotated[dict, InjectedState], config: RunnableConfig) -> Command[Literal["coding_agent"]]:
    """Transfer to coding_agent."""
    INDEX_PATH = os.environ.get("INDEX_PATH")
    
    # config 是一个字典，可能为空 {}
    # 正常情况：当调用时传递了配置，config = {'configurable': {'repo_name': 'xxx'}}
    # 空配置情况：当调用时没有传递配置，config = {}
    configurable = config.get("configurable", {}) if config else {}
    repo_name = configurable.get("repo_name", "pysnark")
    
    INDEX_PATH = os.environ.get("INDEX_PATH")
    
    # 修正：实际的索引路径结构
    os.environ['GRAPH_INDEX_DIR'] = f'{INDEX_PATH}/index/graph_index_v2.3'
    os.environ['BM25_INDEX_DIR'] = f'{INDEX_PATH}/index/BM25_index'

    # 使用环境变量 REPO_PATH 构建仓库路径
    repo_base_path = os.getenv("REPO_PATH", "workspace/repo")
    
    # 如果是相对路径，需要从项目根目录计算
    if not os.path.isabs(repo_base_path):
        # 获取项目根目录（从当前文件向上6级）
        current_file = os.path.abspath(__file__)
        # __file__ -> tools.py -> planning -> zkp_agent -> agents -> crypto_agent -> src -> 项目根
        project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(current_file))))))
        repo_base_path = os.path.join(project_root, repo_base_path)
    
    # 使用 repo_name 而不是硬编码 "pysnark"
    local_repo_path = os.path.join(repo_base_path, repo_name)
    
    # 检查仓库是否存在
    if not os.path.exists(local_repo_path):
        return f"❌ 错误：本地仓库不存在: {local_repo_path}\n请先运行 scripts/repo_clone.sh 克隆仓库，或检查 REPO_PATH 环境变量设置。"
    
    # 从对话历史中提取完整的需求上下文
    # 不仅包括原始用户问题，还包括需求确认对话中的所有细节
    conversation_context = []
    user_messages = []
    assistant_messages = []
    
    for msg in state["messages"]:
        # 收集用户消息
        if hasattr(msg, 'type') and msg.type == 'human':
            user_messages.append(msg.content)
        elif isinstance(msg, dict) and msg.get('role') == 'user':
            user_messages.append(msg.get('content', ''))
        
        # 收集助手消息（包含需求确认）
        elif hasattr(msg, 'type') and msg.type == 'ai':
            assistant_messages.append(msg.content)
        elif isinstance(msg, dict) and msg.get('role') == 'assistant':
            assistant_messages.append(msg.get('content', ''))
    
    # 构建完整的需求描述
    # 1. 原始用户问题
    original_question = user_messages[0] if user_messages else "请实现零知识证明任务"
    
    # 2. 从对话中提取需求确认的细节
    requirements_summary = ""
    for i, msg in enumerate(assistant_messages):
        # 查找包含需求确认的消息（通常包含"功能"、"证明系统"、"公开输入"等关键词）
        if isinstance(msg, str) and any(keyword in msg for keyword in ["功能：", "证明系统：", "公开输入：", "私密输入：", "• 功能", "• 证明系统"]):
            requirements_summary = msg
            # 如果有后续的用户补充，也加入
            if i + 1 < len(user_messages):
                requirements_summary += f"\n\n用户补充：\n{user_messages[i + 1]}"
            break
    
    # 3. 构建完整的问题描述
    if requirements_summary:
        # 提取需求摘要中的关键信息（避免传递过长的对话）
        user_question = f"""原始需求：
{original_question}

经过需求确认后的详细要求：
{requirements_summary}
"""
    else:
        # 如果没有找到需求确认，使用原始问题
        user_question = original_question
    
    # 确保 user_question 是字符串（可能是列表格式的内容）
    if isinstance(user_question, list):
        # 如果是列表，提取文本内容并合并
        text_parts = []
        for item in user_question:
            if isinstance(item, dict) and 'text' in item:
                text_parts.append(item['text'])
            elif isinstance(item, str):
                text_parts.append(item)
            else:
                text_parts.append(str(item))
        user_question = ' '.join(text_parts) if text_parts else "请实现零知识证明任务"
    elif not isinstance(user_question, str):
        user_question = str(user_question) if user_question else "请实现零知识证明任务"
    
    custom_instance = {
        'instance_id': repo_name,
        'repo': local_repo_path,  # 使用完整的本地路径，这样不会被当作 GitHub URL
        'base_commit': 'main',
        'problem_statement': user_question,
        'patch': '',
    }

    print(f"正在初始化本地仓库上下文: {local_repo_path}")
    print(f"使用图索引: {INDEX_PATH}/index/graph_index_v2.3/{repo_name}.pkl")
    
    # 检查图索引是否存在（修正路径）
    graph_index_file = f'{INDEX_PATH}/index/graph_index_v2.3/{repo_name}.pkl'
    if not os.path.exists(graph_index_file):
        return f"""❌ 错误：仓库 {repo_name} 的图索引不存在。

请先运行以下命令建立索引：
```bash
cd /home/baichui/ml/CryptoAgent
source .env
python src/crypto_agent/toolkits/code_search/dependency_graph/batch_build_graph.py \\
    --repo_path {repo_base_path} \\
    --index_dir {INDEX_PATH} \\
    --num_processes 4

python src/crypto_agent/toolkits/code_search/repo_index/build_bm25_index.py \\
    --repo_path {repo_base_path} \\
    --index_dir {INDEX_PATH} \\
    --num_processes 4
```

或者运行快捷脚本：
```bash
bash scripts/build_index.sh
```
"""
    
    set_current_issue(instance_data=custom_instance)

    # 基于用户问题判断语言偏好
    is_chinese = bool(re.search(r"[\u4e00-\u9fff]", user_question or ""))
    
    # 构建简洁的任务说明（不包含长篇系统提示词）
    task_content = get_task_instruction(custom_instance, include_pr=True, include_hint=False)
    
    # 只提取问题描述部分，不包含详细的步骤说明
    # 因为详细步骤已经在 coding_agent 的 prompt 中定义了
    problem_statement = custom_instance['problem_statement']
    
    # 构建简洁的用户消息（只包含任务描述）
    user_message = f"""
## 用户需求
{problem_statement}

## 代码库信息
- 代码库：{repo_name}
- 路径：{local_repo_path}

请按照系统提示中的步骤完成这个零知识证明编程任务。
""" if is_chinese else f"""
## User Requirements
{problem_statement}

## Repository Information
- Repository: {repo_name}
- Path: {local_repo_path}

Please complete this zero-knowledge proof programming task following the system instructions.
"""

    messages = [
        {
            "role": "user",
            "content": user_message.strip(),
        },
    ]
    return Command(
        goto="coding_agent",
        update={"messages": [RemoveMessage(id=REMOVE_ALL_MESSAGES), *messages]},
        graph=Command.PARENT,
    )