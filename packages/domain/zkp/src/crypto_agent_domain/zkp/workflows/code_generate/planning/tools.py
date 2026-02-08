"""ZKP 代码生成工作流工具集

工具设计原则：
1. 使用 crypto_agent_capabilities 提供的检索能力
2. 沙箱执行通过 core 层传入的 backend 进行，而非自行创建
3. 工具应简洁，复杂逻辑封装在 coding 子模块
4. 支持多库切换（arkworks/pysnark/halo2等）
5. RAG 相关依赖使用延迟导入，避免依赖冲突
"""
from __future__ import annotations

import json
import os
import re
from pathlib import Path
from typing import Annotated, Literal, Optional, TYPE_CHECKING

from langchain.tools import tool
from langchain_core.messages import RemoveMessage
from langchain_core.runnables import RunnableConfig
from langgraph.graph.message import REMOVE_ALL_MESSAGES
from langgraph.prebuilt import InjectedState
from langgraph.types import Command

from crypto_agent_domain.zkp.workflows.code_generate.coding.utils.utils import get_task_instruction
from .prompts import PROMPT_RECALL
from crypto_agent_capabilities.code_search.plugins.location_tools.repo_ops.repo_ops import set_current_issue

os.environ["HF_ENDPOINT"] = "https://hf-mirror.com/"

# ZKP 专用 Milvus 数据库（使用绝对路径，避免工作目录影响）
MILVUS_URI = str(
    (Path(__file__).resolve().parent.parent / "RAG" / "milvus_zkp_0.6b.db").resolve()
)
COLLECTION_NAME = "zkp_markdown_collection"

# 延迟初始化（避免导入时依赖冲突）
_vector_db = None
_embedding_model = None
_reranker_model = None
_reranker_tokenizer = None
_fallback_docs = None
_fallback_embeddings = None

def _lazy_init_rag():
    """延迟初始化 RAG 相关组件。
    
    这些依赖（langchain-milvus, langchain-huggingface）可能不在 v3 核心依赖中，
    采用延迟导入避免启动时报错。如果环境中未安装，recall 工具会返回降级结果。
    """
    global _vector_db, _embedding_model, _reranker_model, _reranker_tokenizer
    
    if _vector_db is not None:
        return True
    
    try:
        # 延迟导入 RAG 依赖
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
        
        Path(MILVUS_URI).parent.mkdir(parents=True, exist_ok=True)

        _vector_db = Milvus(
            embedding_function=_embedding_model,
            collection_name=COLLECTION_NAME,
            connection_args={"uri": MILVUS_URI},
        )
        return True
    except Exception as e:
        print(f"[ZKP] Milvus 初始化失败，尝试本地回退索引: {e}")
        return _build_fallback_index()


def _build_fallback_index() -> bool:
    """在本地构建简易向量索引（无 Milvus 依赖）。"""
    global _fallback_docs, _fallback_embeddings, _embedding_model, _reranker_model, _reranker_tokenizer

    if _fallback_docs is not None and _fallback_embeddings is not None:
        return True

    try:
        from langchain_text_splitters import MarkdownHeaderTextSplitter
        from langchain_core.documents import Document
        from langchain_huggingface import HuggingFaceEmbeddings
        import numpy as np

        fallback_model = os.environ.get(
            "RAG_FALLBACK_EMBEDDING", "sentence-transformers/all-MiniLM-L6-v2"
        )
        _embedding_model = HuggingFaceEmbeddings(
            model_name=fallback_model,
            model_kwargs={"device": os.environ.get("EMBEDDING_DEVICE", "cpu")},
            encode_kwargs={"normalize_embeddings": False},
        )
        _reranker_model = None
        _reranker_tokenizer = None

        doc_root = Path(__file__).resolve().parent / "RAG" / "doc" / "deepwiki"
        if not doc_root.exists():
            print(f"[ZKP] RAG 文档目录不存在: {doc_root}")
            return False

        headers_to_split_on = [
            ("#", "Header1"),
            ("##", "Header2"),
            ("###", "Header3"),
        ]
        markdown_splitter = MarkdownHeaderTextSplitter(
            headers_to_split_on=headers_to_split_on,
            strip_headers=False,
        )

        docs: list[Document] = []
        for md_file in doc_root.rglob("*.md"):
            try:
                content = md_file.read_text(encoding="utf-8")
            except Exception:
                continue
            for chunk in markdown_splitter.split_text(content):
                chunk.metadata["source"] = str(md_file)
                docs.append(Document(page_content=chunk.page_content, metadata=chunk.metadata))

        # 控制规模，避免首次构建过慢
        if len(docs) > 2000:
            docs = docs[:2000]

        if not docs:
            print("[ZKP] 未找到可用的 RAG 文档")
            return False

        embeddings = _embedding_model.embed_documents([d.page_content for d in docs])
        _fallback_docs = docs
        _fallback_embeddings = np.array(embeddings)
        return True
    except Exception as e:
        print(f"[ZKP] 本地回退索引构建失败: {e}")
        return False


def _simple_similarity_search(query: str, k: int = 15):
    """基于本地回退索引的简单相似度检索。"""
    import numpy as np

    if _fallback_docs is None or _fallback_embeddings is None:
        return []

    query_emb = np.array(_embedding_model.embed_query(query))
    doc_embs = _fallback_embeddings
    # 余弦相似度
    denom = (np.linalg.norm(doc_embs, axis=1) * np.linalg.norm(query_emb) + 1e-8)
    scores = (doc_embs @ query_emb) / denom
    top_idx = scores.argsort()[::-1][:k]
    return [_fallback_docs[i] for i in top_idx]


# 库清单配置系统
_library_manifest_cache: Optional[dict] = None


def _get_library_manifest() -> dict:
    """加载并缓存库清单配置（从 v2 迁移）。

    库清单定义了支持的 ZKP 库及其属性：
    - path: 仓库在 workspace 中的路径
    - language: 编程语言 (python/rust)
    - sandbox_available: 是否支持沙箱执行
    - index_version: 使用的索引版本

    Returns:
        dict: 库清单配置字典
    """
    global _library_manifest_cache
    if _library_manifest_cache is not None:
        return _library_manifest_cache

    manifest_path = Path(os.environ.get("WORKSPACE_PATH", "workspace")) / "library_manifest.json"

    # 默认清单（当文件不存在时使用）
    # 只支持 arkworks 和 pysnark 两个库
    default_manifest = {
        "arkworks": {
            "path": "workspace/repo/ZKP/arkworks",
            "language": "rust",
            "sandbox_available": True,
            "index_version": "v2.5",
            "description": "Rust ZKP toolkit: Groth16, KZG, curves",
        },
        "pysnark": {
            "path": "workspace/repo/ZKP/pysnark",
            "language": "python",
            "sandbox_available": True,
            "index_version": "v2.3",
            "description": "Python zkSNARK: basic circuits",
        },
    }

    try:
        if manifest_path.exists():
            with open(manifest_path, "r", encoding="utf-8") as f:
                raw_manifest = json.load(f)
                # 支持两种格式: 直接的库字典 或 包装在 "libraries" 键下
                if "libraries" in raw_manifest:
                    _library_manifest_cache = raw_manifest["libraries"]
                else:
                    _library_manifest_cache = raw_manifest
        else:
            _library_manifest_cache = default_manifest
    except Exception as e:
        print(f"[ZKP] 加载库清单失败，使用默认配置: {e}")
        _library_manifest_cache = default_manifest

    return _library_manifest_cache


def _get_library_info(library_name: str) -> dict:
    """获取特定库的配置信息（从 v2 迁移）。

    Args:
        library_name: 库名称 (arkworks, pysnark, etc.)

    Returns:
        dict: 包含 path, language, sandbox_available, index_version 的字典
    """
    manifest = _get_library_manifest()
    return manifest.get(library_name, manifest.get("arkworks"))  # 默认返回 arkworks


def _detect_language(text: str) -> str:
    """根据文本内容检测编程语言（从 v2 迁移）。

    检测逻辑（优先级从高到低）：
    1. 显式语言声明: "用 Rust"、"用 Python"
    2. 库名关键词: arkworks → rust, pysnark → python
    3. 代码特征: fn/struct → rust, def/class → python

    Args:
        text: 要分析的文本内容

    Returns:
        str: "rust" 或 "python"
    """
    text_lower = text.lower()
    
    # 优先级 1: 显式语言声明（自然语言中的语言指定）
    rust_explicit = [
        r"\brust\b",           # "用 Rust 实现"
        r"\b用\s*rust\b",      # "用rust"
        r"\brustlang\b",
    ]
    python_explicit = [
        r"\bpython\b",         # "用 Python 实现"
        r"\b用\s*python\b",    # "用python"
        r"\bpy\b",
    ]
    
    for p in rust_explicit:
        if re.search(p, text_lower):
            return "rust"
    for p in python_explicit:
        if re.search(p, text_lower):
            return "python"
    
    # 优先级 2: 库名关键词（只支持 arkworks 和 pysnark）
    # 注意：groth16/r1cs 是通用概念，不作为语言判断依据
    rust_libs = ["arkworks", "ark-ff", "ark-ec", "ark-groth16", "ark_"]
    python_libs = ["pysnark", "@snark", "privval"]
    
    for lib in rust_libs:
        if lib in text_lower:
            return "rust"
    for lib in python_libs:
        if lib in text_lower:
            return "python"
    
    # 优先级 3: 代码特征（检测代码片段）
    rust_code_patterns = [
        r"\bfn\s+\w+",  # fn function_name
        r"\bstruct\s+\w+",  # struct Name
        r"\bimpl\s+",  # impl
        r"\buse\s+\w+::",  # use crate::
        r"\bmod\s+\w+",  # mod module
        r"\bpub\s+(fn|struct|mod|use)",  # pub declarations
        r"\blet\s+mut\b",  # let mut
        r"::<[^>]+>",  # turbofish ::<T>
        r"\.unwrap\(\)",  # .unwrap()
        r"#\[derive",  # #[derive(...)]
    ]

    python_code_patterns = [
        r"\bdef\s+\w+\s*\(",  # def func(
        r"\bclass\s+\w+[:\(]",  # class Name: or class Name(
        r"\bimport\s+\w+",  # import module
        r"\bfrom\s+\w+\s+import",  # from x import
        r"\bself\.",  # self.
        r"__init__",  # __init__
        r"@\w+",  # decorators
    ]

    rust_score = sum(1 for p in rust_code_patterns if re.search(p, text))
    python_score = sum(1 for p in python_code_patterns if re.search(p, text))

    return "rust" if rust_score > python_score else "python"


def _detect_library_from_text(text: str) -> str:
    """根据文本内容检测目标库。

    只支持两个库：
    - arkworks: Rust ZKP (ark-ff, ark-ec, ark-groth16, ark-relations)
    - pysnark: Python ZKP (@snark, PrivVal)

    检测优先级：
    1. 明确指定的语言（python/rust）
    2. 库特定关键词
    3. 默认根据语言推断

    Args:
        text: 要分析的文本内容

    Returns:
        str: "arkworks" 或 "pysnark"
    """
    text_lower = text.lower()

    # 优先级1：明确指定语言
    # Python 明确指定
    if any(kw in text_lower for kw in ["用python", "python实现", "python写", "pysnark", "py_snark", "@snark", "privval"]):
        return "pysnark"
    
    # Rust 明确指定
    if any(kw in text_lower for kw in ["用rust", "rust实现", "rust写", "arkworks", "ark-ff", "ark-ec", "ark-groth16", "ark_"]):
        return "arkworks"
    
    # 优先级2：语言关键词（宽松匹配）
    # 检查是否在句子开头或作为独立词
    if re.search(r'\bpython\b', text_lower):
        return "pysnark"
    if re.search(r'\brust\b', text_lower):
        return "arkworks"

    # 优先级3：根据语言推断默认库
    lang = _detect_language(text)
    return "arkworks" if lang == "rust" else "pysnark"


@tool
def recall(keywords: str):
    """
    Search for relevant ZKP documents in the vector database and return the top k results.

    Args:
        keywords: The keywords to search for (e.g., "Groth16 proof", "Arkworks constraint").

    Returns:
        A list of documents that are relevant to the query.
    """
    # 尝试延迟初始化 RAG
    if not _lazy_init_rag():
        return f"[recall] RAG 系统未就绪（Milvus/本地索引不可用），跳过检索\n{PROMPT_RECALL}"
    
    try:
        # 第一步：向量检索
        if _vector_db is not None:
            retrieved_docs = _vector_db.similarity_search(keywords, k=25)
        else:
            retrieved_docs = _simple_similarity_search(keywords, k=25)
        if not retrieved_docs:
            return f"[recall] 未找到相关文档\n{PROMPT_RECALL}"

        # 第二步：重排序（若可用）
        if _reranker_model is None or _reranker_tokenizer is None:
            return str(retrieved_docs[:15]) + PROMPT_RECALL

        import torch
        scored_docs = []
        for doc in retrieved_docs:
            if not doc.page_content.strip():
                continue

            inputs = _reranker_tokenizer(
                keywords,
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

        # 按分数排序并返回前k个结果
        scored_docs.sort(key=lambda x: x[0], reverse=True)

        return str([doc for (score, doc) in scored_docs[:15]]) + PROMPT_RECALL

    except Exception as e:
        print(f"[ZKP] 检索过程中出错: {str(e)}")
        return f"[recall] 检索出错: {e}\n{PROMPT_RECALL}"


@tool
def transfer_to_coding_agent(
    state: Annotated[dict, InjectedState],
    config: RunnableConfig,
) -> Command[Literal["coding_agent"]]:
    """Transfer to coding_agent for ZKP code generation.

    此工具负责：
    1. 从对话内容检测目标库和编程语言
    2. 设置相应的索引路径（根据库的 index_version）
    3. 检查沙箱可用性并给出提示
    4. 初始化仓库上下文
    5. **自动执行代码搜索并将结果注入上下文**
    6. 转交控制权给 coding_agent
    """
    from crypto_agent_capabilities.code_search import search_code_snippets
    
    # 计算项目根目录的绝对路径（从当前文件向上追溯到 CryptoAgent-v3.x）
    # 当前文件位于: packages/domain/zkp/src/crypto_agent_domain/zkp/workflows/code_generate/planning/tools.py
    PROJECT_ROOT = Path(__file__).resolve().parents[9]  # 向上9层到达 CryptoAgent-v3.x
    
    # 优先使用环境变量，如果是相对路径则转换为绝对路径
    INDEX_PATH_ENV = os.environ.get("INDEX_PATH", "workspace/index_instance")
    if not os.path.isabs(INDEX_PATH_ENV):
        INDEX_PATH = str(PROJECT_ROOT / INDEX_PATH_ENV)
    else:
        INDEX_PATH = INDEX_PATH_ENV

    # 提取对话内容用于检测
    first_message = state["messages"][0].content if state["messages"] else ""
    last_message = state["messages"][-1].content if state["messages"] else ""
    combined_text = f"{first_message}\n{last_message}"

    # 从 config 获取用户指定的库，或自动检测
    user_specified_library = config.get("configurable", {}).get("repo_name", None)

    if user_specified_library:
        detected_library = user_specified_library
    else:
        detected_library = _detect_library_from_text(combined_text)

    # 获取库配置
    library_info = _get_library_info(detected_library)
    repo_name = detected_library
    language = library_info.get("language", "rust")
    index_version = library_info.get("index_version", "v2.3")
    sandbox_available = library_info.get("sandbox_available", True)

    # 设置索引路径（v2 特性：不同库使用不同版本的索引）
    # 索引结构:
    #   BM25: INDEX_PATH/{repo_name}/{instance_id}/corpus.jsonl
    #   Graph: INDEX_PATH/{repo_name}/graph_index_{version}/{instance_id}.pkl
    index_repo_name = "arkworks" if language == "rust" else "pysnark"
    graph_index_version = "v2.5" if language == "rust" else "v2.3"
    graph_index_dir = f"{INDEX_PATH}/{index_repo_name}/graph_index_{graph_index_version}"
    bm25_index_dir = f"{INDEX_PATH}/{index_repo_name}"
    
    os.environ["GRAPH_INDEX_DIR"] = graph_index_dir
    os.environ["BM25_INDEX_DIR"] = bm25_index_dir
    os.environ["CURRENT_LIBRARY"] = detected_library
    os.environ["CURRENT_LANGUAGE"] = language
    
    # 调试输出
    print(f"[ZKP] 检测到库: {detected_library} (language={language})")
    print(f"[ZKP] PROJECT_ROOT: {PROJECT_ROOT}")
    print(f"[ZKP] INDEX_PATH: {INDEX_PATH}")
    print(f"[ZKP] GRAPH_INDEX_DIR: {graph_index_dir}")
    print(f"[ZKP] BM25_INDEX_DIR: {bm25_index_dir}")
    print(f"[ZKP] 索引文件存在: {os.path.exists(graph_index_dir)}")

    # 构建问题描述，包含库信息和沙箱状态
    sandbox_warning = ""
    if not sandbox_available:
        manifest = _get_library_manifest()
        alternatives = [
            name for name, info in manifest.items()
            if info.get("sandbox_available", False) and info.get("language") == language
        ]
        sandbox_warning = (
            f"\n\n⚠️ 注意：{detected_library} 库的沙箱执行功能暂不可用。"
            f"代码将无法在线运行验证。"
            f"\n可选替代库: {', '.join(alternatives) if alternatives else '无'}"
        )

    problem_statement = (
        f"## 任务信息\n"
        f"**目标库**: {detected_library} ({library_info.get('description', '')})\n"
        f"**编程语言**: {language}\n"
        f"**沙箱状态**: {'✅ 可用' if sandbox_available else '❌ 不可用'}\n"
        f"{sandbox_warning}\n\n"
        f"## 用户需求\n"
        f"{first_message}\n\n"
        f"## 补充说明\n"
        f"{last_message}"
    )

    custom_instance = {
        "instance_id": index_repo_name,  # 与索引子目录名匹配 ({repo}/arkworks|pysnark/ 和 graph_index/{repo}.pkl)
        "repo": repo_name,
        "base_commit": "main",
        "problem_statement": problem_statement,
        "patch": "",
        "language": language,
        "sandbox_available": sandbox_available,
    }

    print(f"[ZKP] 正在初始化仓库上下文: {repo_name} (language={language}, index={index_version})")
    print(f"[ZKP] instance_id={index_repo_name}, 预期索引路径:")
    print(f"[ZKP]   BM25: {bm25_index_dir}/{index_repo_name}/corpus.jsonl")
    print(f"[ZKP]   Graph: {graph_index_dir}/{index_repo_name}.pkl")
    set_current_issue(instance_data=custom_instance)

    # 自动执行代码搜索并注入结果
    search_context = ""
    try:
        print(f"[ZKP] 自动执行代码搜索...")
        
        # 根据语言选择搜索模式和搜索词
        # ⚠️ 重要：必须提供 search_terms 才能返回实际代码内容！
        if language == "rust":
            search_pattern = "**/benches/*.rs"
            # 搜索通用的 arkworks 模式，确保返回有用的代码示例
            search_terms = ["impl ConstraintSynthesizer", "Groth16"]
        else:
            search_pattern = "**/*.py"
            search_terms = ["@snark", "PrivVal"]
        
        search_result = search_code_snippets.invoke({
            "file_path_or_pattern": search_pattern,
            "search_terms": search_terms
        })
        
        if search_result and "错误" not in search_result:
            # 限制搜索结果长度，避免上下文过长
            max_search_len = 12000
            if len(search_result) > max_search_len:
                search_result = search_result[:max_search_len] + "\n\n... (结果已截断，使用 search_code_snippets 获取更多)"
            
            search_context = f"""

## 🔍 代码参考（自动搜索结果）

以下是从 {detected_library} 代码库自动搜索到的示例代码。
**重要**：请参考这些代码中的 `use` 语句和代码模式，不要自己猜测导入路径！

{search_result}

---
"""
            print(f"[ZKP] ✅ 代码搜索成功，注入 {len(search_result)} 字符的示例代码")
        else:
            print(f"[ZKP] ⚠️ 代码搜索返回空或错误: {search_result[:200] if search_result else 'None'}")
            search_context = """

## ⚠️ 代码搜索提示

自动代码搜索未返回结果。请手动调用 search_code_snippets 工具：
```
search_code_snippets(file_path_or_pattern="**/benches/*.rs", search_terms=[])
```
"""
    except Exception as e:
        print(f"[ZKP] ❌ 代码搜索失败: {e}")
        search_context = f"""

## ⚠️ 代码搜索失败

自动搜索出错: {str(e)[:200]}

请手动调用 search_code_snippets 工具获取代码参考。
"""

    # 构建带有搜索结果的任务指令
    task_instruction = get_task_instruction(custom_instance, include_pr=True, include_hint=True)
    enhanced_instruction = task_instruction + search_context

    # 使用 HumanMessage 类而不是字典，确保类型正确
    from langchain_core.messages import HumanMessage
    
    messages = [
        HumanMessage(content=enhanced_instruction),
    ]

    # 🔧 关键修复：设置 _transfer_to_coding 标记，让父图的路由逻辑能检测到转交意图
    return Command(
        goto="coding_agent",
        update={
            "messages": [RemoveMessage(id=REMOVE_ALL_MESSAGES), *messages],
            "_transfer_to_coding": True,  # 显式转交标记
        },
        graph=Command.PARENT,
    )


@tool
def ask_user(question: str) -> str:
    """向用户提问并获取回答。

    当需要用户提供更多信息才能继续执行时使用此工具。
    例如：需要确认证明系统类型、约束细节、或安全假设等。
    """
    return "等待用户回答..."


