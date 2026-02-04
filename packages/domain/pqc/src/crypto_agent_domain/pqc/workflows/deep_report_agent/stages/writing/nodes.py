from __future__ import annotations

import re
from datetime import datetime, timezone
from typing import Any, Dict, List

from langchain_core.messages import HumanMessage
from langchain.agents import create_agent

from ...core.config import DEFAULT_CONFIG
from ...core.models import default_model
from ...core.prompts import SECTION_DRAFT_TEXT_PROMPT
from ...core.states import OutlineNode, ReportState, SourceItem
from ..research.source_context import build_sources_context
from .factcheck import FactCheckResult, apply_factcheck_result_to_state
from .reviewers import run_source_alignment_check
from .revise import revise_section
from .section_plan import plan_writing_order_by_unit
from .states import WritingSectionState
from ...core.search import SearchClient, SearchItem
from ...core.tools import create_writing_tools
from .writer import (
    build_global_summary,
    summarize_section,
)
from ...utils.quarto_assets import (
    extract_quarto_assets,
    format_assets_for_prompt,
    merge_assets,
    namespace_quarto_crossrefs,
)
from ...utils.markdown_sections import (
    extract_body_from_wrapped_section,
    find_node_by_id,
    heading_level_for_outline,
    join_report_markdown,
    section_id_from_markdown,
    wrap_section_markdown,
)
from ...utils.markdown_normalize import normalize_markdown_for_pandoc
from ...utils.source_ids import make_source_id


def _merge_md_into_issues(issues: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    out: List[Dict[str, Any]] = []
    for it in issues:
        if not isinstance(it, dict):
            continue
        it2 = dict(it)
        if it2.get("severity") is None:
            it2["severity"] = "medium"
        out.append(it2)
    return out


def _anchor_id_for_section_id(section_id: str) -> str:
    sid = str(section_id or "").strip()
    if not sid:
        return ""
    cleaned: List[str] = []
    for ch in sid:
        cleaned.append(ch if ch.isalnum() else "-")
    anchor = "sec-" + "".join(cleaned)
    return re.sub(r"-+", "-", anchor).strip("-")


def _collect_subtree_section_ids(node: OutlineNode) -> List[str]:
    out: List[str] = []
    queue: List[OutlineNode] = [node]
    while queue:
        n = queue.pop(0)
        sid = str(getattr(n, "section_id", "") or "").strip()
        if sid:
            out.append(sid)
        queue.extend(list(getattr(n, "children", []) or []))
    return out


def _collect_subtree_important_context_source_ids(node: OutlineNode) -> List[str]:
    out: List[str] = []
    queue: List[OutlineNode] = [node]
    seen: set[str] = set()
    while queue:
        n = queue.pop(0)
        ids = list(getattr(n, "important_context_source_ids", []) or [])
        for x in ids:
            sid = str(x or "").strip()
            if not sid or sid in seen:
                continue
            seen.add(sid)
            out.append(sid)
        queue.extend(list(getattr(n, "children", []) or []))
    return out


def _merge_allowed_sources(*sources_lists: List[str]) -> List[str]:
    merged: List[str] = []
    seen: set[str] = set()
    for lst in sources_lists:
        for x in list(lst or []):
            sid = str(x or "").strip()
            if not sid or sid in seen:
                continue
            seen.add(sid)
            merged.append(sid)
    return merged


def _truncate_tail(text: str, *, max_chars: int) -> tuple[str, bool]:
    t = str(text or "")
    cap = int(max_chars or 0)
    if cap <= 0 or len(t) <= cap:
        return t, False
    truncated = t[-cap:]
    prefix = "... (context truncated; keeping the most recent content)\n\n"
    return prefix + truncated, True


def _find_top_level_section(
    tree: List[OutlineNode], section_id: str
) -> OutlineNode | None:
    sid = str(section_id or "").strip()
    if not sid:
        return None
    for top in list(tree or []):
        if top.section_id == sid:
            return top
        for ch in list(getattr(top, "children", []) or []):
            if getattr(ch, "section_id", "") == sid:
                return top
    return None


def _written_section_ids(report_state: ReportState) -> set[str]:
    out: set[str] = set()
    for sid, summ in (report_state.section_summaries or {}).items():
        if str(sid or "").strip() and str(summ or "").strip():
            out.add(str(sid).strip())
    return out


def _join_written_sections(report_state: ReportState, section_ids: List[str]) -> str:
    parts: List[str] = []
    for sid in section_ids:
        md = str((report_state.section_markdown or {}).get(sid, "") or "").strip()
        if md:
            parts.append(md)
    return "\n\n---\n\n".join(parts).strip()


def _build_full_written_sections_context(
    *, report_state: ReportState, exclude_section_id: str
) -> str:
    written_ids = _written_section_ids(report_state)
    if not written_ids:
        return ""

    ordered_ids = list(report_state.section_order or [])
    if ordered_ids:
        ids = [
            sid
            for sid in ordered_ids
            if sid in written_ids and sid != str(exclude_section_id or "").strip()
        ]
    else:
        ids = sorted(
            [sid for sid in written_ids if sid != str(exclude_section_id or "").strip()]
        )
    return _join_written_sections(report_state, ids)


def _build_chapter_written_context(
    *, report_state: ReportState, chapter: OutlineNode | None, exclude_section_id: str
) -> str:
    if chapter is None:
        return ""

    written_ids = _written_section_ids(report_state)
    if not written_ids:
        return ""

    chapter_ids = [str(getattr(chapter, "section_id", "") or "").strip()] + [
        str(getattr(ch, "section_id", "") or "").strip()
        for ch in list(getattr(chapter, "children", []) or [])
    ]
    chapter_ids = [
        sid
        for sid in chapter_ids
        if sid and sid in written_ids and sid != str(exclude_section_id or "").strip()
    ]
    return _join_written_sections(report_state, chapter_ids)


def _format_other_chapters_titles_and_summaries(
    *,
    tree: List[OutlineNode],
    current_chapter_id: str,
    section_summaries: Dict[str, str],
) -> str:
    lines: List[str] = []
    cur = str(current_chapter_id or "").strip()
    summaries = dict(section_summaries or {})

    for top in list(tree or []):
        sid = str(getattr(top, "section_id", "") or "").strip()
        if not sid or sid == cur:
            continue

        title = str(getattr(top, "title", "") or "").strip()
        lines.append(f"{sid} {title}".strip())

        top_summ = str(summaries.get(sid, "") or "").strip()
        if top_summ:
            lines.append(f"  Summary: {top_summ}".strip())
            continue

        child_lines: List[str] = []
        for ch in list(getattr(top, "children", []) or []):
            ch_id = str(getattr(ch, "section_id", "") or "").strip()
            ch_title = str(getattr(ch, "title", "") or "").strip()
            ch_summ = str(summaries.get(ch_id, "") or "").strip()
            if ch_id and ch_summ:
                child_lines.append(f"  - {ch_id} {ch_title}: {ch_summ}".strip())
        lines.extend(child_lines)

    return "\n".join(lines).strip()


def plan_sections(state: WritingSectionState) -> WritingSectionState:
    report_state: ReportState = state["report_state"]

    cfg = {**DEFAULT_CONFIG.__dict__, **(report_state.config or {})}
    raw_unit = cfg.get("writing_unit_level", 2)
    try:
        unit_level = int(raw_unit)
    except Exception:
        unit_level = 2
    if unit_level not in (1, 2):
        report_state.issues_log.append(
            {
                "type": "writing_unit_level_invalid",
                "value": raw_unit,
                "fallback": 2,
            }
        )
        unit_level = 2

    state["section_order"] = plan_writing_order_by_unit(
        report_state.outline_tree, unit_level=unit_level
    )
    state["current_section_idx"] = 0

    state["max_review_rounds"] = int(cfg.get("max_section_revision_rounds", 3))
    return state


def select_next_section(state: WritingSectionState) -> WritingSectionState:
    if state["current_section_idx"] >= len(state["section_order"]):
        return state

    state["current_section_id"] = state["section_order"][state["current_section_idx"]]
    state["current_review_round"] = 0
    state["current_issues"] = []
    state["current_section_md"] = ""
    # 重置 Agent 相关状态
    state["agent_search_count"] = 0
    state["agent_new_source_ids"] = []
    return state


def _extract_final_markdown_from_agent(messages: list) -> str:
    """从 Agent 消息历史中提取最终的 Markdown 输出。

    遍历消息历史（从后往前），找到第一条不包含 tool_calls 的 AI 消息，
    提取其 content 作为最终输出。

    Args:
        messages: Agent 返回的消息列表

    Returns:
        最终的 Markdown 字符串
    """
    for msg in reversed(messages):
        # 跳过工具调用消息和工具返回消息
        if hasattr(msg, "tool_calls") and getattr(msg, "tool_calls", None):
            continue
        # 跳过 ToolMessage 类型
        msg_type = type(msg).__name__
        if msg_type == "ToolMessage":
            continue
        # 提取 AI 消息的 content
        if hasattr(msg, "content"):
            content = str(msg.content).strip()
            if content:
                return content
    return ""


def _sync_new_sources_to_report_state(
    report_state: ReportState,
    section_id: str,
    new_items: List[SearchItem],
) -> List[str]:
    """将 Agent 搜索到的新来源同步到全局状态。

    Args:
        report_state: 主报告状态
        section_id: 当前章节 ID
        new_items: 搜索到的新来源列表

    Returns:
        新增来源的 source_id 列表
    """
    existing_urls = {s.url for s in report_state.sources}
    new_source_ids: List[str] = []

    for item in new_items:
        if item.url in existing_urls:
            continue

        source_id = make_source_id(prefix="src_")
        new_source = SourceItem(
            source_id=source_id,
            url=item.url,
            title=item.title,
            snippet=item.snippet,
            raw_content=item.raw_content or "",
            retrieved_at=datetime.now(timezone.utc),
            score=item.score,
        )
        report_state.sources.append(new_source)
        existing_urls.add(item.url)
        new_source_ids.append(source_id)

        # 更新 citations_by_section
        if section_id not in report_state.citations_by_section:
            report_state.citations_by_section[section_id] = []
        report_state.citations_by_section[section_id].append(source_id)

    return new_source_ids


def _write_with_agent(
    *,
    search_client: SearchClient,
    state: WritingSectionState,
    report_state: ReportState,
    node: OutlineNode,
    cfg: Dict[str, Any],
    sources_context: str,
    assets_context: str,
    context_text: str,
    transition_context: str,
    chapter_outline_context: str,
    effective_detail_level: str,
    allowed_sources: List[str],
) -> str:
    """使用 ReAct Agent 模式进行章节写作。

    Agent 可以在写作过程中自主决定是否调用搜索工具获取额外资料。

    Args:
        state: 写作子图状态
        report_state: 主报告状态
        node: 当前章节的大纲节点
        cfg: 配置字典
        sources_context: 已有来源上下文字符串
        assets_context: 已有资产上下文字符串
        context_text: 已写内容上下文
        transition_context: 过渡段落上下文
        chapter_outline_context: 章节大纲上下文
        effective_detail_level: 有效的详细程度级别
        allowed_sources: 允许引用的来源 ID 列表

    Returns:
        生成的章节 body Markdown 内容
    """
    # 收集 Agent 搜索到的新来源（通过闭包）
    collected_items: List[SearchItem] = []
    search_count: int = 0
    max_search = int(cfg.get("agent_max_search_per_section", 3))

    def on_search_results(items: List[SearchItem], tool_calls_used: int) -> None:
        nonlocal search_count
        search_count += tool_calls_used
        collected_items.extend(items)
        # 更新全局工具调用计数
        report_state.counters.total_tool_calls += tool_calls_used

    # 构建工具列表
    tools = create_writing_tools(
        search_client=search_client,
        on_search_results=on_search_results,
        config=cfg,
    )

    # 构建 System Prompt
    system_prompt = (
        SECTION_DRAFT_TEXT_PROMPT
        + "\n\n"
        + "## Available Tools\n"
        + "You have access to a search tool for finding additional evidence when needed.\n"
        + "- `search_sources`: Search for additional evidence when the provided sources are insufficient.\n"
        + "\n"
        + "## Writing Process\n"
        + "1. First, review the provided research sources carefully.\n"
        + "2. If you need additional citations, technical details, or supporting evidence "
        + "that are NOT covered in the provided sources, use the search tool.\n"
        + "3. After gathering sufficient information, write the section content.\n"
        + "4. When you are done writing, output ONLY the final Markdown content WITHOUT any tool calls.\n"
        + "\n"
        + "## Important Rules\n"
        + f"- You can search at most {max_search} times for this section.\n"
        + "- Prefer using the provided sources over searching for new ones.\n"
        + "- Do NOT output tool calls in your final response - just the Markdown content.\n"
        + "- Follow all the formatting rules in the system prompt above.\n"
    )

    # 构建 User Prompt
    user_prompt = (
        (
            f"Research sources (use as evidence):\n{sources_context}\n\n"
            if sources_context
            else ""
        )
        + (
            f"Existing crossref assets (tables/figures/equations; reuse if possible):\n{assets_context}\n\n"
            if assets_context
            else ""
        )
        + f"Language: {report_state.requirements.language}\n"
        + f"Title: {report_state.requirements.title}\n"
        + f"Section: {node.section_id} {node.title}\n"
        + f"Outline level (1-2): {max(1, min(2, int(getattr(node, 'level', 1) or 1)))}\n"
        + f"Section summary: {node.summary}\n"
        + f"Detail level (this section): {effective_detail_level}\n"
        + (transition_context + "\n" if transition_context else "")
        + (chapter_outline_context + "\n" if chapter_outline_context else "")
        + (f"Context (from report so far):\n{context_text}\n" if context_text else "")
        + f"Allowed source ids: {allowed_sources}\n"
        + f"Default detail level (report): {getattr(report_state.requirements, 'detail_level', 'normal')}\n"
        + "\n---\n"
        + "Now write the section body. Output ONLY the Markdown content when done."
    )

    # 创建 ReAct Agent
    max_iterations = int(cfg.get("agent_max_iterations", 5))

    try:
        agent = create_agent(
            model=default_model,
            tools=tools,
            system_prompt=system_prompt,
        )

        # 运行 Agent
        agent_result = agent.invoke(
            {"messages": [HumanMessage(content=user_prompt)]},
            config={"recursion_limit": max_iterations * 2 + 1},
        )

        # 提取最终 Markdown
        body_md_raw = _extract_final_markdown_from_agent(
            agent_result.get("messages", [])
        )

    except Exception as e:
        print(e)
        # Agent 执行失败，回退到传统模式
        report_state.issues_log.append(
            {
                "type": "agent_execution_error",
                "section_id": node.section_id,
                "error": str(e),
                "fallback": "direct_llm_call",
            }
        )
        # 回退：直接调用 LLM
        fallback_prompt = (
            SECTION_DRAFT_TEXT_PROMPT
            + "\n\n"
            + (f"Research sources:\n{sources_context}\n\n" if sources_context else "")
            + f"Section: {node.section_id} {node.title}\n"
            + f"Section summary: {node.summary}\n"
            + f"Detail level: {effective_detail_level}\n"
            + (f"Context:\n{context_text}\n" if context_text else "")
        )
        msg = default_model.invoke(fallback_prompt)
        body_md_raw = str(getattr(msg, "content", msg) or "").strip()

    # 同步新来源到全局状态
    if collected_items:
        new_ids = _sync_new_sources_to_report_state(
            report_state=report_state,
            section_id=node.section_id,
            new_items=collected_items,
        )
        state["agent_new_source_ids"] = new_ids

    state["agent_search_count"] = search_count

    return body_md_raw


def write_single_section(state: WritingSectionState) -> WritingSectionState:
    report_state: ReportState = state["report_state"]
    cfg = {**DEFAULT_CONFIG.__dict__, **(report_state.config or {})}

    node = find_node_by_id(report_state.outline_tree, state["current_section_id"])
    if node is None:
        report_state.issues_log.append(
            {
                "type": "write_section_error",
                "section_id": state["current_section_id"],
                "error": "outline node not found",
            }
        )
        return state

    raw_unit = cfg.get("writing_unit_level", 2)
    try:
        unit_level = int(raw_unit)
    except Exception:
        unit_level = 2
    if unit_level not in (1, 2):
        unit_level = 2

    is_transition = (
        unit_level >= 2
        and int(getattr(node, "level", 1) or 1) == 1
        and bool(getattr(node, "children", []))
    )
    effective_detail_level = str(getattr(node, "detail_level", "normal") or "normal")
    if is_transition:
        effective_detail_level = "brief"

    allowed_sources = report_state.citations_by_section.get(node.section_id, [])
    allowed_sources = _merge_allowed_sources(
        allowed_sources,
        list(getattr(node, "important_context_source_ids", []) or []),
    )
    # Merge sources from subtree when:
    # - Coarse writing mode (unit_level=1) for level-1 sections with children, OR
    # - Transition paragraphs (is_transition=True, i.e., unit_level>=2 level-1 with children)
    # This ensures level-1 intro/transition paragraphs have access to child section sources.
    if (
        (unit_level == 1 or is_transition)
        and int(getattr(node, "level", 1) or 1) == 1
        and bool(getattr(node, "children", []))
    ):
        # Merge allowed sources from the whole chapter subtree.
        merged: List[str] = []
        for sid in _collect_subtree_section_ids(node):
            merged = _merge_allowed_sources(
                merged,
                report_state.citations_by_section.get(sid, []),
            )
        merged = _merge_allowed_sources(
            merged,
            _collect_subtree_important_context_source_ids(node),
        )
        allowed_sources = merged

    sources_context = ""
    if bool(cfg.get("inject_sources_in_writing", True)):
        sources_context = build_sources_context(
            report_state.sources,
            allowed_sources,
            max_sources=int(cfg.get("max_sources_in_prompt", 12)),
            max_content_chars=int(cfg.get("max_source_content_chars", 2000)),
            prefer_raw_content=bool(cfg.get("prefer_raw_content", True)),
        )

    mode_raw = str(
        cfg.get("writing_context_mode", "chapter_and_summaries") or ""
    ).strip()
    if mode_raw not in {"full_written_sections", "chapter_and_summaries"}:
        report_state.issues_log.append(
            {
                "type": "writing_context_mode_invalid",
                "section_id": node.section_id,
                "value": mode_raw,
                "fallback": "chapter_and_summaries",
            }
        )
    writing_context_mode = (
        mode_raw
        if mode_raw in {"full_written_sections", "chapter_and_summaries"}
        else "chapter_and_summaries"
    )

    assets_context = ""
    if writing_context_mode != "full_written_sections" and bool(
        cfg.get("inject_assets_in_writing", True)
    ):
        assets_context = format_assets_for_prompt(
            report_state.generated_assets,
            max_items=int(cfg.get("max_assets_in_prompt", 30)),
        )

    transition_context = ""
    if is_transition:
        subsections: List[str] = []
        for ch in list(getattr(node, "children", []) or []):
            sid = str(getattr(ch, "section_id", "") or "").strip()
            if not sid:
                continue
            anchor = _anchor_id_for_section_id(sid)
            ref = f"@{anchor}" if anchor else ""
            title = str(getattr(ch, "title", "") or "").strip()
            subsections.append(
                f"- {sid} {title}{f' (ref {ref})' if ref else ''}".strip()
            )
        if subsections:
            transition_context = (
                "This is a level-1 TRANSITION section (container) with level-2 subsections.\n"
                "Subsections (already drafted earlier in this run):\n"
                + "\n".join(subsections)
                + "\n\n"
                + "Transition writing rules (STRICT):\n"
                + "- Write 1-3 short paragraphs that bridge and preview the subsections.\n"
                + "- Do NOT include any subheadings.\n"
                + "- Do NOT include lists, tables, figures, or display equations.\n"
                + "- Avoid introducing new facts; keep it high-level and connective.\n"
                + "- When referencing a subsection, use its section crossref (e.g., @sec-1-2).\n"
            )

    chapter_outline_context = ""
    if (
        unit_level == 1
        and int(getattr(node, "level", 1) or 1) == 1
        and bool(getattr(node, "children", []))
    ):
        subsections: List[str] = []
        for ch in list(getattr(node, "children", []) or []):
            sid = str(getattr(ch, "section_id", "") or "").strip()
            if not sid:
                continue
            title = str(getattr(ch, "title", "") or "").strip()
            anchor = _anchor_id_for_section_id(sid)
            ref = f"@{anchor}" if anchor else ""
            subsections.append(
                f"- {sid} {title}{f' (ref {ref})' if ref else ''}".strip()
            )
        if subsections:
            chapter_outline_context = (
                "This is a level-1 CHAPTER section. The outline contains level-2 subtopics.\n"
                "Cover these subtopics in order using paragraphs (do NOT add subheadings):\n"
                + "\n".join(subsections)
                + "\n"
            )

    context_blocks: List[str] = []
    if writing_context_mode == "full_written_sections":
        history_raw = _build_full_written_sections_context(
            report_state=report_state, exclude_section_id=node.section_id
        )
        history_raw_len = len(history_raw)
        history, truncated = _truncate_tail(
            history_raw,
            max_chars=int(cfg.get("writing_full_history_max_chars", 120000)),
        )
        if truncated:
            report_state.issues_log.append(
                {
                    "type": "writing_context_truncated",
                    "section_id": node.section_id,
                    "mode": writing_context_mode,
                    "kind": "full_written_sections",
                    "max_chars": int(cfg.get("writing_full_history_max_chars", 120000)),
                    "original_chars": history_raw_len,
                }
            )
        if history.strip():
            context_blocks.append(
                f"Already written sections (full text):\n{history}".strip()
            )
    else:
        chapter = _find_top_level_section(report_state.outline_tree, node.section_id)
        chapter_id = (
            str(getattr(chapter, "section_id", "") or "").strip() if chapter else ""
        )

        other_raw = _format_other_chapters_titles_and_summaries(
            tree=report_state.outline_tree,
            current_chapter_id=chapter_id,
            section_summaries=report_state.section_summaries,
        )
        other_raw_len = len(other_raw)
        other, other_truncated = _truncate_tail(
            other_raw,
            max_chars=int(cfg.get("writing_other_sections_outline_max_chars", 16000)),
        )
        if other_truncated:
            report_state.issues_log.append(
                {
                    "type": "writing_context_truncated",
                    "section_id": node.section_id,
                    "mode": writing_context_mode,
                    "kind": "other_sections_outline",
                    "max_chars": int(
                        cfg.get("writing_other_sections_outline_max_chars", 16000)
                    ),
                    "original_chars": other_raw_len,
                }
            )
        if other.strip():
            context_blocks.append(
                f"Other chapters (titles; written ones include summaries):\n{other}".strip()
            )

        chapter_ctx_raw = _build_chapter_written_context(
            report_state=report_state,
            chapter=chapter,
            exclude_section_id=node.section_id,
        )
        chapter_ctx_raw_len = len(chapter_ctx_raw)
        chapter_ctx, chapter_truncated = _truncate_tail(
            chapter_ctx_raw,
            max_chars=int(cfg.get("writing_chapter_context_max_chars", 60000)),
        )
        if chapter_truncated:
            report_state.issues_log.append(
                {
                    "type": "writing_context_truncated",
                    "section_id": node.section_id,
                    "mode": writing_context_mode,
                    "kind": "current_chapter_full_text",
                    "max_chars": int(
                        cfg.get("writing_chapter_context_max_chars", 60000)
                    ),
                    "original_chars": chapter_ctx_raw_len,
                }
            )
        if chapter_ctx.strip():
            label = (
                f"Current chapter context (full text; {chapter_id}):"
                if chapter_id
                else "Current chapter context (full text):"
            )
            context_blocks.append(f"{label}\n{chapter_ctx}".strip())

    context_text = "\n\n".join(
        [c for c in context_blocks if str(c or "").strip()]
    ).strip()

    # ==================== Agent 模式写作 ====================
    # 根据配置决定使用 Agent 模式还是传统单次调用模式
    agent_enabled = bool(cfg.get("writing_agent_enabled", True))

    if agent_enabled:
        search_client_any = state.get("search_client")
        if search_client_any is None:
            raise RuntimeError(
                "missing search_client in WritingSectionState; construct the writing node via stages.writing.factory.make_write_sections_node(search_client)"
            )
        search_client: SearchClient = search_client_any
        body_md_raw = _write_with_agent(
            search_client=search_client,
            state=state,
            report_state=report_state,
            node=node,
            cfg=cfg,
            sources_context=sources_context,
            assets_context=assets_context,
            context_text=context_text,
            transition_context=transition_context,
            chapter_outline_context=chapter_outline_context,
            effective_detail_level=effective_detail_level,
            allowed_sources=allowed_sources,
        )
    else:
        # 传统单次 LLM 调用模式（回退兼容）
        prompt = (
            SECTION_DRAFT_TEXT_PROMPT
            + "\n\n"
            + (
                f"Research sources (use as evidence):\n{sources_context}\n\n"
                if sources_context
                else ""
            )
            + (
                f"Existing crossref assets (tables/figures/equations; reuse if possible):\n{assets_context}\n\n"
                if assets_context
                else ""
            )
            + f"Language: {report_state.requirements.language}\n"
            + f"Title: {report_state.requirements.title}\n"
            + f"Section: {node.section_id} {node.title}\n"
            + f"Outline level (1-2): {max(1, min(2, int(getattr(node, 'level', 1) or 1)))}\n"
            + f"Section summary: {node.summary}\n"
            + f"Detail level (this section): {effective_detail_level}\n"
            + (transition_context + "\n" if transition_context else "")
            + (chapter_outline_context + "\n" if chapter_outline_context else "")
            + (
                f"Context (from report so far):\n{context_text}\n"
                if context_text
                else ""
            )
            + f"Allowed source ids: {allowed_sources}\n"
            + f"Default detail level (report): {getattr(report_state.requirements, 'detail_level', 'normal')}\n"
        )

        msg = default_model.invoke(prompt)
        body_md_raw = str(getattr(msg, "content", msg) or "").strip()
    # Normalize common LLM markdown issues (code-fenced markdown, math delimiters).
    body_md = normalize_markdown_for_pandoc(body_md_raw).strip()

    # Safety net: LLM may violate prompt and output heading lines; strip them to avoid
    # duplicate headers after wrap_section_markdown.
    body_md = extract_body_from_wrapped_section(body_md).strip()

    # Safety net: namespace crossrefs to avoid collisions after report merge.
    if bool(cfg.get("namespace_quarto_asset_ids", True)):
        body_md = namespace_quarto_crossrefs(
            text=body_md, section_id=node.section_id
        ).strip()

    lvl = heading_level_for_outline(
        outline_level=int(getattr(node, "level", 1) or 1),
        report_title=report_state.requirements.title,
    )

    section_md = wrap_section_markdown(
        section_id=node.section_id,
        heading=node.title,
        level=lvl,
        body=body_md,
    )
    report_state.section_drafts[node.section_id] = body_md
    report_state.section_markdown[node.section_id] = section_md

    # Update global asset registry for downstream sections.
    report_state.generated_assets = merge_assets(
        report_state.generated_assets,
        extract_quarto_assets(text=section_md, section_id=node.section_id),
    )

    state["current_section_md"] = section_md
    return state


def _enabled_reviewers(state: WritingSectionState) -> set[str]:
    report_state: ReportState = state["report_state"]
    cfg = {**DEFAULT_CONFIG.__dict__, **(report_state.config or {})}
    raw = cfg.get("section_reviewers", DEFAULT_CONFIG.section_reviewers)

    enabled: set[str]
    if isinstance(raw, (list, tuple)):
        enabled = {str(x) for x in raw}
    else:
        enabled = {str(raw)} if raw else set()

    return enabled


def review_prepare(state: WritingSectionState) -> WritingSectionState:
    section_md = str(state.get("current_section_md") or "").strip()
    if not section_md:
        state["review_allowed_sources"] = []
        state["review_tool_remaining"] = 0
        state["review_outputs"] = {}
        return state

    report_state: ReportState = state["report_state"]
    cfg = {**DEFAULT_CONFIG.__dict__, **(report_state.config or {})}

    node = find_node_by_id(report_state.outline_tree, state["current_section_id"])

    allowed_sources = report_state.citations_by_section.get(
        state["current_section_id"], []
    )

    # Merge important_context sources explicitly attached to this node.
    if node is not None:
        allowed_sources = _merge_allowed_sources(
            allowed_sources,
            list(getattr(node, "important_context_source_ids", []) or []),
        )

    # Merge sources from subtree for level-1 sections with children (transition paragraphs)
    # Same logic as write_single_section to ensure consistency during review.
    if node is not None:
        raw_unit = cfg.get("writing_unit_level", 2)
        try:
            unit_level = int(raw_unit)
        except Exception:
            unit_level = 2
        if unit_level not in (1, 2):
            unit_level = 2

        is_transition = (
            unit_level >= 2
            and int(getattr(node, "level", 1) or 1) == 1
            and bool(getattr(node, "children", []))
        )
        if (
            (unit_level == 1 or is_transition)
            and int(getattr(node, "level", 1) or 1) == 1
            and bool(getattr(node, "children", []))
        ):
            merged: List[str] = []
            for sid in _collect_subtree_section_ids(node):
                merged = _merge_allowed_sources(
                    merged,
                    report_state.citations_by_section.get(sid, []),
                )
            merged = _merge_allowed_sources(
                merged,
                _collect_subtree_important_context_source_ids(node),
            )
            allowed_sources = merged

    cap = int(cfg.get("max_total_tool_calls", 60))
    tool_remaining = max(0, cap - int(report_state.counters.total_tool_calls or 0))

    state["review_allowed_sources"] = list(allowed_sources)
    state["review_tool_remaining"] = int(tool_remaining)
    state["review_outputs"] = {}
    return state


def review_math_node(state: WritingSectionState) -> Dict[str, Any]:
    if "review_math" not in _enabled_reviewers(state):
        return {"review_outputs": {"review_math": None}}

    # TODO: Re-implement math review logic
    return {"review_outputs": {"review_math": None}}


def review_consistency_node(state: WritingSectionState) -> Dict[str, Any]:
    if "review_consistency" not in _enabled_reviewers(state):
        return {"review_outputs": {"review_consistency": None}}

    # TODO: Re-implement consistency review logic
    return {"review_outputs": {"review_consistency": None}}


def review_search_verification_node(state: WritingSectionState) -> Dict[str, Any]:
    enabled = _enabled_reviewers(state)
    if "review_search_verification" not in enabled:
        return {"review_outputs": {"review_search_verification": None}}

    section_md = str(state.get("current_section_md") or "")
    if not section_md.strip():
        return {"review_outputs": {"review_search_verification": None}}

    report_state: ReportState = state["report_state"]
    search_client_any = state.get("search_client")
    if search_client_any is None:
        raise RuntimeError(
            "missing search_client in WritingSectionState; construct the writing node via stages.writing.factory.make_write_sections_node(search_client)"
        )
    search_client: SearchClient = search_client_any
    try:
        from .factcheck import run_fact_verifiability_check

        res = run_fact_verifiability_check(
            search_client=search_client,
            section_id=str(state.get("current_section_id") or ""),
            section_markdown=section_md,
            allowed_source_ids=list(state.get("review_allowed_sources", [])),
            tool_calls_remaining=int(state.get("review_tool_remaining", 0) or 0),
            config=report_state.config,
        )
        return {"review_outputs": {"review_search_verification": res}}
    except Exception as e:
        report_state.issues_log.append(
            {
                "type": "review_exception",
                "section_id": str(state.get("current_section_id") or ""),
                "round": state.get("current_review_round", 0),
                "reviewer": "review_search_verification",
                "error": repr(e),
            }
        )
        return {"review_outputs": {"review_search_verification": None}}


def review_source_alignment_node(state: WritingSectionState) -> Dict[str, Any]:
    enabled = _enabled_reviewers(state)
    if "review_source_alignment" not in enabled:
        return {"review_outputs": {"review_source_alignment": None}}

    section_md = str(state.get("current_section_md") or "")
    if not section_md.strip():
        return {"review_outputs": {"review_source_alignment": None}}

    report_state: ReportState = state["report_state"]
    cfg = {**DEFAULT_CONFIG.__dict__, **(report_state.config or {})}
    allowed_sources = set(state.get("review_allowed_sources", []))
    try:
        res = run_source_alignment_check(
            section_md,
            sources=[s for s in report_state.sources if s.source_id in allowed_sources],
            max_queries=int(cfg.get("max_factcheck_queries_per_section", 6)),
        )
        return {"review_outputs": {"review_source_alignment": res}}
    except Exception as e:
        report_state.issues_log.append(
            {
                "type": "review_exception",
                "section_id": str(state.get("current_section_id") or ""),
                "round": state.get("current_review_round", 0),
                "reviewer": "review_source_alignment",
                "error": repr(e),
            }
        )
        return {"review_outputs": {"review_source_alignment": None}}


def merge_review(state: WritingSectionState) -> WritingSectionState:
    section_md = str(state.get("current_section_md") or "").strip()
    if not section_md:
        state["current_issues"] = []
        return state

    report_state: ReportState = state["report_state"]
    cfg = {**DEFAULT_CONFIG.__dict__, **(report_state.config or {})}
    enabled = _enabled_reviewers(state)
    outputs: Dict[str, Any] = dict(state.get("review_outputs", {}) or {})

    fact_issues: List[Dict[str, Any]] = []
    if "review_search_verification" in enabled:
        fc_res = outputs.get("review_search_verification")
        if isinstance(fc_res, FactCheckResult):
            fact_issues = apply_factcheck_result_to_state(
                report_state,
                section_id=str(state.get("current_section_id") or ""),
                result=fc_res,
            )

    issues: List[Dict[str, Any]] = []

    if "review_math" in enabled:
        math_res = outputs.get("review_math")
        if math_res is not None:
            issues.extend(_merge_md_into_issues(getattr(math_res, "issues", []) or []))

    if "review_search_verification" in enabled:
        issues.extend(fact_issues)

    if "review_source_alignment" in enabled:
        facts_res = outputs.get("review_source_alignment")
        if facts_res is not None:
            issues.extend(_merge_md_into_issues(getattr(facts_res, "issues", []) or []))

    if "review_consistency" in enabled:
        cons_res = outputs.get("review_consistency")
        if cons_res is not None:
            issues.extend(_merge_md_into_issues(getattr(cons_res, "issues", []) or []))

    state["current_issues"] = issues

    if issues and bool(cfg.get("debug_research", True)):
        report_state.issues_log.append(
            {
                "type": "section_review",
                "section_id": str(state.get("current_section_id") or ""),
                "round": state.get("current_review_round", 0),
                "issues": issues,
            }
        )

    return state


def revise_section_node(state: WritingSectionState) -> WritingSectionState:
    report_state: ReportState = state["report_state"]
    node = find_node_by_id(report_state.outline_tree, state["current_section_id"])
    if node is None or not str(state.get("current_section_md") or "").strip():
        return state

    cfg = {**DEFAULT_CONFIG.__dict__, **(report_state.config or {})}

    raw_unit = cfg.get("writing_unit_level", 2)
    try:
        unit_level = int(raw_unit)
    except Exception:
        unit_level = 2
    if unit_level not in (1, 2):
        unit_level = 2

    is_transition = (
        unit_level >= 2
        and int(getattr(node, "level", 1) or 1) == 1
        and bool(getattr(node, "children", []))
    )
    effective_detail_level = str(getattr(node, "detail_level", "normal") or "normal")
    if is_transition:
        effective_detail_level = "brief"

    allowed_sources = report_state.citations_by_section.get(
        state["current_section_id"], []
    )

    # Merge important_context sources explicitly attached to this node.
    allowed_sources = _merge_allowed_sources(
        allowed_sources,
        list(getattr(node, "important_context_source_ids", []) or []),
    )
    # Merge sources from subtree for level-1 sections with children (transition paragraphs)
    # Same logic as write_single_section to ensure consistency during revision.
    if (
        (unit_level == 1 or is_transition)
        and int(getattr(node, "level", 1) or 1) == 1
        and bool(getattr(node, "children", []))
    ):
        merged: List[str] = []
        for sid in _collect_subtree_section_ids(node):
            merged = _merge_allowed_sources(
                merged,
                report_state.citations_by_section.get(sid, []),
            )
        merged = _merge_allowed_sources(
            merged,
            _collect_subtree_important_context_source_ids(node),
        )
        allowed_sources = merged

    draft_text = report_state.section_drafts.get(state["current_section_id"], "")

    writing_context_mode = str(
        cfg.get("writing_context_mode", "chapter_and_summaries") or ""
    ).strip()
    assets_prompt = ""
    if writing_context_mode != "full_written_sections" and bool(
        cfg.get("inject_assets_in_writing", True)
    ):
        assets_prompt = format_assets_for_prompt(
            report_state.generated_assets,
            max_items=int(cfg.get("max_assets_in_prompt", 30)),
        )

    revised_md = revise_section(
        section_id=str(state.get("current_section_id") or ""),
        section_heading=str(getattr(node, "title", "") or ""),
        outline_level=int(getattr(node, "level", 1) or 1),
        heading_level=heading_level_for_outline(
            outline_level=int(getattr(node, "level", 1) or 1),
            report_title=report_state.requirements.title,
        ),
        section_markdown=str(state.get("current_section_md") or ""),
        issues=state.get("current_issues", []),
        detail_level=effective_detail_level,
        allowed_source_ids=allowed_sources,
        sources=[s for s in report_state.sources if s.source_id in allowed_sources],
        language=report_state.requirements.language,
        cfg_overrides=report_state.config,
        draft_text=draft_text,
        assets_prompt=assets_prompt,
    )

    if bool(cfg.get("namespace_quarto_asset_ids", True)):
        # Re-apply namespacing after revise in case the model introduced new ids.
        # Note: operate on the full wrapped section so references stay consistent.
        revised_md = namespace_quarto_crossrefs(
            text=revised_md, section_id=str(state.get("current_section_id") or "")
        )

    state["current_section_md"] = revised_md
    report_state.section_markdown[state["current_section_id"]] = revised_md
    report_state.section_drafts[state["current_section_id"]] = (
        extract_body_from_wrapped_section(revised_md).strip()
    )

    # Refresh global asset registry from the revised section.
    report_state.generated_assets = merge_assets(
        report_state.generated_assets,
        extract_quarto_assets(
            text=revised_md, section_id=str(state.get("current_section_id") or "")
        ),
    )

    state["current_review_round"] = int(state.get("current_review_round", 0) or 0) + 1
    report_state.counters.section_revision_rounds[state["current_section_id"]] = state[
        "current_review_round"
    ]
    return state


def summarize_section_node(state: WritingSectionState) -> WritingSectionState:
    report_state: ReportState = state["report_state"]
    section_md = str(state.get("current_section_md") or "").strip()
    if not section_md:
        return state

    # 检查 writing_context_mode，如果是 full_written_sections 则跳过 LLM 摘要生成
    cfg = {**DEFAULT_CONFIG.__dict__, **(report_state.config or {})}
    mode = str(cfg.get("writing_context_mode", "chapter_and_summaries") or "").strip()

    if mode != "full_written_sections":
        # 仅在 chapter_and_summaries 模式下生成摘要
        summary = summarize_section(
            section_md,
            language=report_state.requirements.language,
            cfg=report_state.config,
        )
        report_state.section_summaries[state["current_section_id"]] = summary

    # 无论哪种模式都需要推进状态
    state["completed_sections"].append(section_md)
    state["current_section_idx"] = int(state.get("current_section_idx", 0) or 0) + 1
    return state


def build_global_summary_node(state: WritingSectionState) -> WritingSectionState:
    report_state: ReportState = state["report_state"]
    sections = list(state.get("completed_sections", []))
    report_state.section_markdown = {
        **report_state.section_markdown,
        **{
            section_id_from_markdown(s): s
            for s in sections
            if section_id_from_markdown(s)
        },
    }
    ordered_ids = list(report_state.section_order or [])
    if ordered_ids:
        sections = [
            report_state.section_markdown.get(sid, "")
            for sid in ordered_ids
            if (report_state.section_markdown.get(sid, "") or "").strip()
        ]

    report_state.report_markdown = join_report_markdown(
        title=report_state.requirements.title,
        sections=sections,
    )
    report_state.global_summary = build_global_summary(
        report_title=report_state.requirements.title,
        section_markdown_list=sections,
    )
    report_state.phase = "write"
    return state


def route_after_review(state: WritingSectionState) -> str:
    if state.get("current_issues") and int(
        state.get("current_review_round", 0) or 0
    ) < int(state.get("max_review_rounds", 0) or 0):
        return "revise"
    return "summarize"


def route_after_revise(state: WritingSectionState) -> str:
    """revise 后判断是否达到修订上限，达到则直接 summarize，否则继续 review。"""
    if int(state.get("current_review_round", 0) or 0) >= int(
        state.get("max_review_rounds", 0) or 0
    ):
        return "summarize"
    return "review"


def route_next_section(state: WritingSectionState) -> str:
    if int(state.get("current_section_idx", 0) or 0) >= len(
        state.get("section_order", [])
    ):
        return "done"
    return "next"
