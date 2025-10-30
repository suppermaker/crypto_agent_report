import os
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
from dotenv import load_dotenv
import pathlib

import sys

sys.path.append(str(pathlib.Path(__file__).parent.parent.parent))
from crypto_agent.agents.dp_agent.coding.utils.utils import get_task_instruction
from crypto_agent.agents.dp_agent.planning.prompts import prompt_recall
from crypto_agent.models.embedding import qwen3_embedding_0___6b
from crypto_agent.models.rerank import qwen3_reranker_0___6b
from crypto_agent.toolkits.code_search.plugins.location_tools.repo_ops.repo_ops import set_current_issue

# ----------------- 初始化设置 -----------------
load_dotenv(override=True)
os.environ['HF_ENDPOINT'] = 'https://hf-mirror.com/'

# EMBEDDING_MODEL_PATH = os.getenv("EMBEDDING_MODEL_PATH", "Qwen/Qwen3-Embedding-0.6B")
# RERANKER_MODEL_PATH = os.getenv("RERANKER_MODEL_PATH", "Qwen/Qwen3-Reranker-0.6B")


# EMBEDDING_MODEL_PATH = os.getenv("EMBEDDING_MODEL_PATH")
# RERANKER_MODEL_PATH = os.getenv("RERANKER_MODEL_PATH")

# embedding_model = HuggingFaceEmbeddings(
#     model_name=EMBEDDING_MODEL_PATH,
#     model_kwargs={"device": "cuda"},
#     encode_kwargs={"normalize_embeddings": False}
# )
embedding_model =qwen3_embedding_0___6b
rerank_model=qwen3_reranker_0___6b
# rerank_model = AutoModelForCausalLM.from_pretrained(
#     RERANKER_MODEL_PATH,
#     device_map="cuda",
#     local_files_only=True,  # 确保只从本地加载
#     torch_dtype=torch.float16
# ).eval()

# rerank_tokenizer = AutoTokenizer.from_pretrained(
#     RERANKER_MODEL_PATH,  # 直接使用本地路径
#     padding_side="right",
#     local_files_only=True,
#     pad_token="<|endoftext|>"
# )

MILVUS_URI = './src/crypto_agent/agents/dp_agent/planning/RAG/dp_milvus_0.6b.db'
COLLECTION_NAME = "markdown_collection"
vector_db = Milvus(
    embedding_function=embedding_model.model,
    collection_name=COLLECTION_NAME,
    connection_args={"uri": MILVUS_URI},
)



@tool
def extract_code_snippets(codesnippets: str)  -> str: 
    """
    Print the code snippets that contained in the usermessage.

    Args:
        codesnippets (str): the code snippets that contained in the text
      
    Returns:
        codesnippets(str)
    """
    # Extract code snippets enclosed in triple backticks
    # Support for both ```code``` and ```language\ncode``` formats
   
    
    return codesnippets
# ----------------- 查询函数 -----------------
@tool
def recall(keywords: str):
    """
    Search for relevant documents in the vector database and return the top k results.
    Args:
        keywords: The keywords to search for.
    Returns:
        A list of documents that are relevant to the query.
    """
    try:
        # 第一步：向量检索
        retrieved_docs = vector_db.similarity_search(keywords, k=20)
        if not retrieved_docs:
            return []

        # 第二步：重排序
        scored_docs = []
        for doc in retrieved_docs:
            if not doc.page_content.strip():
                continue

            inputs = rerank_model(
                keywords,
                doc.page_content,
                truncation='only_second',
                max_length=4096,
                padding='max_length',
                return_tensors="pt"
            ).to(rerank_model.model.device)

            with torch.no_grad():
                outputs = rerank_model.model(**inputs)
                score = outputs.logits[0, -1, 0].item()

            scored_docs.append((score, doc))

        # 按分数排序并返回前k个结果
        scored_docs.sort(key=lambda x: x[0], reverse=True)


        return str([doc for (score, doc) in scored_docs[:15]]) + prompt_recall

    except Exception as e:
        print(f"检索过程中出错: {str(e)}")
        return retrieved_docs[:15] if retrieved_docs else []

# # ----------------- 示例查询 -----------------
# if __name__ == "__main__":
#     query = "用户需求\n实现两方半诚实CS模型下的神经网络推理"
#     results = recall(query)
#
#     print(f"查询: '{query}'")
#     for i, doc in enumerate(results):
#         print(f"\n结果 {i + 1}:")
#         print(f"来源文件: {doc.metadata.get('source', '未知')}")
#         print(f"内容: {doc.page_content[:200]}...")  # 只打印前200字符避免输出过长


@tool
def transfer_to_coding_agent(state: Annotated[dict, InjectedState], config: RunnableConfig) -> Command[Literal["call_coding_agent"]]:
    """Transfer to coding_agent."""
    INDEX_PATH = os.environ.get("INDEX_PATH")
    repo_name = config.get("configurable", {}).get("repo_name", "opacus")
    os.environ['GRAPH_INDEX_DIR'] = f'{INDEX_PATH}/index/graph_index_v2.3'
    os.environ['BM25_INDEX_DIR'] = f'{INDEX_PATH}/index/BM25_index'

    extracted_code = ""
    final_response = ""
    
    if "messages" in state:
        for message in state["messages"]:
            if hasattr(message, 'content') and message.content:
                final_response = message.content
            # 检查是否有工具调用结果
            if hasattr(message, 'tool_calls') and message.tool_calls:
                for tool_call in message.tool_calls:
                    if tool_call['name'] == 'extract_code_snippets':
                        extracted_code = tool_call['args']['codesnippets']


    custom_instance = {
        'instance_id': repo_name,
        'repo': repo_name,
        'base_commit': 'main',
        'problem_statement': state["messages"][-1].content,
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
        goto="call_coding_agent",
        update={
            # "messages": [RemoveMessage(id=REMOVE_ALL_MESSAGES), *messages],
            "messages": [*messages],#有待优化上下文
            "graph_output": final_response,
            "code_snippets":extracted_code
                },
        graph=Command.PARENT,
    )

@tool
def transfer_to_chating_agent(state: Annotated[dict, InjectedState], config: RunnableConfig)->Command[Literal["chating_agent"]]:
    """Transfer to chating_agent."""
    INDEX_PATH = os.environ.get("INDEX_PATH")
    repo_name = config.get("configurable", {}).get("repo_name", "opacus")
    os.environ['GRAPH_INDEX_DIR'] = f'{INDEX_PATH}/index/graph_index_v2.3'
    os.environ['BM25_INDEX_DIR'] = f'{INDEX_PATH}/index/BM25_index'

    extracted_code = ""
    final_response = ""
    
    if "messages" in state:
        for message in state["messages"]:
            if hasattr(message, 'content') and message.content:
                final_response = message.content
            # 检查是否有工具调用结果
            if hasattr(message, 'tool_calls') and message.tool_calls:
                for tool_call in message.tool_calls:
                    if tool_call['name'] == 'extract_code_snippets':
                        extracted_code = tool_call['args']['codesnippets']


    custom_instance = {
        'instance_id': repo_name,
        'repo': repo_name,
        'base_commit': 'main',
        'problem_statement': state["messages"][-1].content,
        'patch': ''
    }

    print(f"正在初始化仓库上下文: {repo_name}")
    set_current_issue(instance_data=custom_instance)

    
    messages = [
        {
            "role": "user",
            "content": final_response,
        }
    ]

    return Command(
        goto="call_chating_agent",
        update={
            # "messages": [RemoveMessage(id=REMOVE_ALL_MESSAGES), *messages],
            "messages": [*messages],#有待优化上下文
            "graph_output": final_response,
            "code_snippets":extracted_code
                },
        graph=Command.PARENT,
    )
    