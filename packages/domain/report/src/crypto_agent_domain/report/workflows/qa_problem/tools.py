import re
from typing import Any, Dict

from langchain.tools import tool

from .prompts import QA_ANSWERING_GUIDE
from .rag.vector_store import get_question_by_id, search_questions


def _normalize_text(value: Any) -> str:
    text = str(value or "")
    text = text.replace("<br>", "\n").replace("<br/>", "\n").replace("<br />", "\n")
    return text.strip()


def _truncate(text: str, limit: int = 1200) -> str:
    if len(text) <= limit:
        return text
    return text[:limit] + "...(已截断)"


def _format_record(item: Dict[str, Any], score: float | None = None) -> str:
    doc_type = _normalize_text(item.get("doc_type")) or "knowledge"
    qid = _normalize_text(item.get("qid"))
    qtype = _normalize_text(item.get("qtype"))
    question = _normalize_text(item.get("question"))
    options = _normalize_text(item.get("options"))
    answer = _normalize_text(item.get("answer"))
    explanation = _normalize_text(item.get("explanation"))
    title = _normalize_text(item.get("title"))
    content = _truncate(_normalize_text(item.get("content")))
    source = _normalize_text(item.get("source"))
    header1 = _normalize_text(item.get("header1"))
    header2 = _normalize_text(item.get("header2"))

    lines = []
    if score is not None:
        lines.append(f"相关度: {score:.3f}")

    if qid:
        lines.extend(
            [
                "类型: 题库题目",
                f"题号: {qid}",
                f"题型: {qtype}",
                f"题目: {question}",
                f"选项: {options}",
                f"答案: {answer}",
            ]
        )
        if explanation:
            lines.append(f"解答: {explanation}")
    else:
        lines.append("类型: 流程/规范知识")
        if title:
            lines.append(f"标题: {title}")
        if header1 or header2:
            lines.append(f"章节: {header1} / {header2}".strip(" /"))
        if question:
            lines.append(f"主题: {question}")
        if content:
            lines.append(f"内容: {content}")
        if answer:
            lines.append(f"结论: {answer}")
        if explanation:
            lines.append(f"说明: {explanation}")
        if doc_type and doc_type != "knowledge":
            lines.append(f"文档类型: {doc_type}")

    if source:
        lines.append(f"来源: {source}")
    return "\n".join(lines)


@tool
def lookup_problem_by_id(qid: str) -> str:
    """
    通过题号精确查询题库中的题目。
    输入示例：Q00258
    """
    if not qid:
        return "题号为空，请提供形如 Q00001 的题号。"

    normalized = qid.strip().upper()
    if not re.fullmatch(r"Q\d{5}", normalized):
        return f"题号格式不正确: {qid}。请使用 Q00001 这种格式。"

    try:
        item = get_question_by_id(normalized)
    except Exception as exc:
        return f"题库检索服务不可用（{type(exc).__name__}），请检查 REPORT_QA_RETRIEVAL_BACKEND 及对应后端配置。"
    if item is None:
        return f"未在知识库中找到题号 {normalized}。"
    return _format_record(item)


def _search_impl(query: str, top_k: int) -> str:
    if not query or not query.strip():
        return "查询内容为空。"

    top_k = max(1, min(int(top_k), 20))
    rerank_top_n = max(1, min(top_k, 10))
    try:
        docs = search_questions(query=query, top_k=top_k, rerank_top_n=rerank_top_n)
    except Exception as exc:
        return f"题库检索服务不可用（{type(exc).__name__}），请检查 REPORT_QA_RETRIEVAL_BACKEND 及对应后端配置。"
    if not docs:
        return "知识库中未检索到相关内容。"

    outputs = []
    for i, doc in enumerate(docs, start=1):
        meta = doc.get("metadata") or {}
        score = doc.get("rerank_score", 0.0)
        outputs.append(f"[候选{i}]\n{_format_record(meta, score)}")

    return "\n\n---\n\n".join(outputs) + "\n\n" + QA_ANSWERING_GUIDE


@tool
def search_qa_knowledge(query: str, top_k: int = 8) -> str:
    """
    在密码测评知识库中做语义检索，适用于题库、流程、标准、规范等问题。
    """
    return _search_impl(query=query, top_k=top_k)


@tool
def search_problem_bank(query: str, top_k: int = 8) -> str:
    """
    兼容旧工具名：等价于 search_qa_knowledge。
    """
    return _search_impl(query=query, top_k=top_k)


@tool
def finish() -> str:
    """
    当问题已回答完成时调用。
    """
    return "QA task completed."
