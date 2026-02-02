import os
import json
import re
import math
import threading
from pathlib import Path
from typing import Annotated, Literal
import sys
from dotenv import load_dotenv
import pathlib
from langchain.tools import tool
from langchain_core.messages import RemoveMessage
from langchain_core.runnables import RunnableConfig
from langchain_milvus import Milvus
from langgraph.graph.message import REMOVE_ALL_MESSAGES
from langgraph.prebuilt import InjectedState
from langgraph.types import Command
from langchain_core.documents import Document
import torch
from crypto_agent_capabilities.vector_search import vector_search_with_format_output
from crypto_agent_infra.storage.vector.milvus_store import MilvusVectorStore

from crypto_agent_domain.abe.workflows.code_generate.coding.utils.utils import get_task_instruction
from crypto_agent_domain.abe.workflows.code_generate.planning.prompts import prompt_recall, prompt_parse
from crypto_agent_capabilities.code_search.plugins.location_tools.repo_ops.repo_ops import set_current_issue


sys.path.append(str(pathlib.Path(__file__).parent.parent.parent))

# ----------------- 初始化设置 -----------------
load_dotenv(override=True)
os.environ['HF_ENDPOINT'] = 'https://hf-mirror.com/'




# 调试可以先用本地的milvus-lite数据库，正式上线部署前完成数据入库，换成部署的milvus数据库uri
#MILVUS_URI = 'packages/domain/abe/src/crypto_agent_domain/abe/workflows/code_generate/planning/RAG/milvus_0.6b.db'
MILVUS_URI = "https://milvus.db.cryptollm.net"
# 与入库时的collection名称保持一致
COLLECTION_NAME = "plan_markdown_collection"
# 实例化向量数据库
vector_store = MilvusVectorStore(
    uri=MILVUS_URI,
    # db_name="default",
    # user="",
    # pwd="",
    db_name="db_crypto_abe",
    user="user_crypto_abe",
    pwd="xidianDBA",
)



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

    return vector_search_with_format_output(
        keywords,
        vector_store=vector_store,
        collection_name=COLLECTION_NAME,
        prompt_after=prompt_recall,
    )
    

@tool
def transfer_to_coding_agent(state: Annotated[dict, InjectedState], config: RunnableConfig) -> Command[
    Literal["coding_agent"]]:
    """Transfer to coding_agent."""
    INDEX_PATH = os.environ.get("INDEX_PATH")
    repo_name = config.get("configurable", {}).get("repo_name", "charm-dev")
    os.environ['GRAPH_INDEX_DIR'] = f'{INDEX_PATH}/index/graph_index_v2.3'
    os.environ['BM25_INDEX_DIR'] = f'{INDEX_PATH}/index/BM25_index'

    # Try to include a structured policy JSON if present in the latest message
    latest_content = state["messages"][-1].content if state and state.get("messages") else ""
    # Also check previous messages to detect user's choice of "1" or "2"
    all_messages = state.get("messages", []) if state else []
    all_content = " ".join([msg.content for msg in all_messages[-5:]]) if all_messages else ""
    policy_json = None
    
    # Extract user requirement from message history
    # Look for "## 用户需求" section in planning output, or use the first user message
    problem_statement = latest_content
    user_requirement = ""
    detected_model = None  # Track detected model type
    
    # Try to extract user requirement from planning output
    if "## 用户需求" in latest_content:
        # Extract the user requirement section
        lines = latest_content.split('\n')
        in_user_requirement = False
        requirement_lines = []
        for line in lines:
            if "## 用户需求" in line:
                in_user_requirement = True
                continue
            elif in_user_requirement and line.startswith("##"):
                break
            elif in_user_requirement:
                requirement_lines.append(line)
                # Check for explicit model declaration in user requirement
                if "加密模型：KP-ABE" in line or "加密模型: KP-ABE" in line:
                    detected_model = "KP-ABE"
                elif "加密模型：CP-ABE" in line or "加密模型: CP-ABE" in line:
                    detected_model = "CP-ABE"
                elif "加密模型：Multi-Authority" in line or "加密模型: Multi-Authority" in line or "加密模型：多权威" in line:
                    detected_model = "Multi-Authority"
        if requirement_lines:
            user_requirement = '\n'.join(requirement_lines).strip()
    
    # If no user requirement found in latest message, look for the first user message
    if not user_requirement:
        for msg in all_messages:
            if hasattr(msg, 'type') and msg.type == 'human':
                user_requirement = msg.content
                break
            elif isinstance(msg, dict) and msg.get('role') == 'user':
                user_requirement = msg.get('content', '')
                break
    
    # Combine user requirement with planning output if available
    if user_requirement and latest_content:
        # If latest_content is just "(KP-ABE)" or similar short text, use user_requirement
        if len(latest_content.strip()) < 50 and ("(KP-ABE)" in latest_content or "(CP-ABE)" in latest_content):
            problem_statement = user_requirement + "\n\n" + latest_content
        elif "## 用户需求" in latest_content:
            problem_statement = latest_content
        else:
            problem_statement = user_requirement + "\n\n规划结果:\n" + latest_content
    elif user_requirement:
        problem_statement = user_requirement
    
    # Check if user wants to generate ABE directly
    # Priority: detected_model from user requirement > explicit user input > content analysis
    
    # First, check if we detected model from user requirement section
    if detected_model == "KP-ABE":
        policy_json = json.dumps({
            "model": "KP-ABE",
            "logic": "属性A AND (属性B OR 属性C)",
            "attributes": ["属性A", "属性B", "属性C"],
            "functional_requirements": "实现KP-ABE数据加密和解密功能",
            "input_format": "JSON格式，包含密文属性集合和明文数据",
            "output_format": "JSON格式，包含密文数据和密文属性集合"
        }, ensure_ascii=False)
    elif detected_model == "CP-ABE":
        policy_json = json.dumps({
            "model": "CP-ABE",
            "logic": "属性A AND (属性B OR 属性C)",
            "attributes": ["属性A", "属性B", "属性C"],
            "functional_requirements": "实现数据加密和解密功能",
            "input_format": "JSON格式，包含属性和明文数据",
            "output_format": "JSON格式，包含密文数据和访问策略"
        }, ensure_ascii=False)
    # Check for explicit user input (more reliable than content analysis)
    elif (latest_content.strip() == "2" or 
          "生成KP-ABE" in user_requirement or 
          latest_content.strip() == "1" or
          "生成CP-ABE" in user_requirement or
          latest_content.strip() == "3" or
          "生成Multi-Authority" in user_requirement or "生成多权威" in user_requirement):
        if latest_content.strip() == "2" or "生成KP-ABE" in user_requirement:
            policy_json = json.dumps({
                "model": "KP-ABE",
                "logic": "属性A AND (属性B OR 属性C)",
                "attributes": ["属性A", "属性B", "属性C"],
                "functional_requirements": "实现KP-ABE数据加密和解密功能",
                "input_format": "JSON格式，包含密文属性集合和明文数据",
                "output_format": "JSON格式，包含密文数据和密文属性集合"
            }, ensure_ascii=False)
        elif latest_content.strip() == "1" or "生成CP-ABE" in user_requirement:
            policy_json = json.dumps({
                "model": "CP-ABE",
                "logic": "属性A AND (属性B OR 属性C)",
                "attributes": ["属性A", "属性B", "属性C"],
                "functional_requirements": "实现数据加密和解密功能",
                "input_format": "JSON格式，包含属性和明文数据",
                "output_format": "JSON格式，包含密文数据和访问策略"
            }, ensure_ascii=False)
        elif latest_content.strip() == "3" or "生成Multi-Authority" in user_requirement or "生成多权威" in user_requirement:
            policy_json = json.dumps({
                "model": "Multi-Authority",
                "logic": "属性A@AuthorityA AND (属性B@AuthorityB OR 属性C@AuthorityC)",
                "attributes": ["属性A@AuthorityA", "属性B@AuthorityB", "属性C@AuthorityC"],
                "functional_requirements": "实现多权威属性加密和解密功能",
                "authority_list": ["AuthorityA", "AuthorityB", "AuthorityC"],
                "input_format": "JSON格式，包含属性@权威和明文数据",
                "output_format": "JSON格式，包含密文数据、访问策略和属性@权威信息"
            }, ensure_ascii=False)
        else:
            policy_json = json.dumps({
                "model": "CP-ABE",
                "logic": "属性A AND (属性B OR 属性C)",
                "attributes": ["属性A", "属性B", "属性C"],
                "functional_requirements": "实现数据加密和解密功能",
                "input_format": "JSON格式，包含属性和明文数据",
                "output_format": "JSON格式，包含密文数据和访问策略"
            }, ensure_ascii=False)
    # Last resort: check for model mentions in user requirement (not in all_content to avoid false positives)
    elif "加密模型：KP-ABE" in user_requirement or "加密模型: KP-ABE" in user_requirement:
        policy_json = json.dumps({
            "model": "KP-ABE",
            "logic": "属性A AND (属性B OR 属性C)",
            "attributes": ["属性A", "属性B", "属性C"],
            "functional_requirements": "实现KP-ABE数据加密和解密功能",
            "input_format": "JSON格式，包含密文属性集合和明文数据",
            "output_format": "JSON格式，包含密文数据和密文属性集合"
        }, ensure_ascii=False)
    elif "加密模型：CP-ABE" in user_requirement or "加密模型: CP-ABE" in user_requirement:
        policy_json = json.dumps({
            "model": "CP-ABE",
            "logic": "属性A AND (属性B OR 属性C)",
            "attributes": ["属性A", "属性B", "属性C"],
            "functional_requirements": "实现数据加密和解密功能",
            "input_format": "JSON格式，包含属性和明文数据",
            "output_format": "JSON格式，包含密文数据和访问策略"
        }, ensure_ascii=False)
    else:
        try:
            json_candidates = re.findall(r"\{[\s\S]*\}", latest_content)
            if json_candidates:
                candidate = json_candidates[-1]
                json.loads(candidate)
                policy_json = candidate
        except Exception:
            policy_json = None

    custom_instance = {
        'instance_id': repo_name,
        'repo': repo_name,
        'base_commit': 'main',
        'problem_statement': problem_statement,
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
    if policy_json:
        messages.append({
            "role": "user",
            "content": "POLICY_JSON:\n" + policy_json,
        })

    return Command(
        goto="coding_agent",
        update={
            "messages": [RemoveMessage(id=REMOVE_ALL_MESSAGES), *messages],
            "phase": "coding",
        },
        graph=Command.PARENT,
    )
