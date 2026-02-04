from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any, Dict, List

from langgraph.graph import END, StateGraph
from pydantic import BaseModel
from typing import NotRequired, TypedDict

from ...core.config import DEFAULT_CONFIG
from ...core.models import default_model
from ...core.prompts import RESEARCH_QUERY_GEN_PROMPT
from ...core.states import ReportState, SourceItem
from ...core.search import SearchClient
from ...utils.markdown_sections import flatten_outline
from ...utils.source_ids import make_source_id
from ...utils.structured_output import invoke_structured


class _SearchQueries(BaseModel):
    """Schema for LLM-generated search queries."""

    queries: List[str]


def _get_query_language_instruction(cfg: Dict[str, Any]) -> str:
    """根据配置生成搜索查询语言指令。

    Args:
        cfg: 配置字典，包含 search_query_language 键

    Returns:
        语言指令字符串，用于注入 Prompt
    """
    lang = str(cfg.get("search_query_language", "en")).strip().lower()
    if lang == "en":
        return "Write all queries in English only"
    elif lang == "zh":
        return "Write all queries in Chinese (Simplified) only"
    else:  # "auto" or other
        return "Match the language of the report title"


@dataclass
class ResearchWorkItem:
    section_id: str
    topic: str
    queries: List[str]


def _maybe_append_current_date_to_queries(
    queries: List[str],
    *,
    enabled: bool,
    now: datetime,
) -> List[str]:
    if not enabled:
        return list(queries or [])

    date_str = now.date().isoformat()
    out: List[str] = []
    for q in list(queries or []):
        s = str(q or "").strip()
        if not s:
            continue
        if date_str in s:
            out.append(s)
            continue
        out.append(f"{s} {date_str}")
    return out


def _generate_queries_with_llm(
    report_title: str,
    section_title: str,
    section_summary: str,
    max_queries: int,
    query_language_instruction: str,
) -> List[str]:
    """Use LLM to generate diverse search queries for a section."""
    prompt = RESEARCH_QUERY_GEN_PROMPT.format(
        max_queries=max_queries,
        report_title=report_title,
        section_title=section_title,
        section_summary=section_summary or "",
        query_language_instruction=query_language_instruction,
    )
    try:
        out = invoke_structured(default_model, schema=_SearchQueries, prompt=prompt)
        return [
            str(q).strip() for q in out.queries if isinstance(q, str) and q.strip()
        ][:max_queries]
    except Exception:
        # Fallback: simple queries based on title
        pass
    return [f"{report_title} {section_title}"]


def make_research_plan(state: ReportState) -> Dict[str, Any]:
    cfg = {**DEFAULT_CONFIG.__dict__, **(state.config or {})}
    max_q = int(cfg.get("max_queries_per_section", 5))
    query_lang_instruction = _get_query_language_instruction(cfg)
    append_date = bool(cfg.get("research_append_current_date_to_queries", False))
    now = datetime.now(timezone.utc)

    items: List[ResearchWorkItem] = []
    for node in flatten_outline(state.outline_tree):
        queries = _generate_queries_with_llm(
            report_title=state.requirements.title,
            section_title=node.title,
            section_summary=node.summary or "",
            max_queries=max_q,
            query_language_instruction=query_lang_instruction,
        )
        queries = _maybe_append_current_date_to_queries(
            queries,
            enabled=append_date,
            now=now,
        )

        topic = " / ".join(
            [x for x in [state.requirements.title, node.title, node.summary] if x]
        ).strip()
        items.append(
            ResearchWorkItem(
                section_id=node.section_id,
                topic=topic or state.requirements.title,
                queries=queries,
            )
        )

    return {"items": items}


class ResearchItemState(TypedDict):
    cfg: NotRequired[Dict[str, Any]]
    item: NotRequired[ResearchWorkItem]
    search_client: NotRequired[SearchClient]

    section_id: NotRequired[str]
    topic: NotRequired[str]
    queries: NotRequired[List[str]]
    items: NotRequired[List[Dict[str, Any]]]
    tool_calls_used: NotRequired[int]
    issues: NotRequired[List[Dict[str, Any]]]
    _debug: NotRequired[Dict[str, Any]]


def run_research_item(state: ResearchItemState) -> Dict[str, Any]:
    cfg = state.get("cfg") or {}
    item = state.get("item")
    search_client = state.get("search_client")
    if not isinstance(item, ResearchWorkItem):
        return {
            "section_id": "",
            "topic": "",
            "queries": [],
            "items": [],
            "tool_calls_used": 0,
            "issues": [],
        }

    max_results_per_query = int(cfg.get("max_research_results_per_query", 5))
    explicit_cap = int(cfg.get("max_sources_per_section", 0) or 0)
    min_cap = int(cfg.get("research_min_sources_per_section_cap", 0) or 0)
    computed_cap = max(min_cap, len(item.queries) * max_results_per_query)
    max_keep = explicit_cap if explicit_cap > 0 else computed_cap

    t0 = datetime.now(timezone.utc)
    if search_client is None:
        return {
            "section_id": item.section_id,
            "topic": item.topic,
            "queries": list(item.queries or []),
            "items": [],
            "tool_calls_used": 0,
            "issues": [{"type": "research_search_client_missing"}],
        }

    search = search_client.search(
        topic=item.topic,
        queries=item.queries,
        max_results_per_query=max_results_per_query,
        max_keep=max_keep,
        debug=bool(cfg.get("debug_research", False)),
        config=cfg,
    )
    t1 = datetime.now(timezone.utc)

    debug = bool(cfg.get("debug_research", False))
    out_items: List[Dict[str, Any]] = []
    for s in list(search.items or []):
        out_items.append(
            {
                "title": s.title,
                "url": s.url,
                "snippet": s.snippet,
                "raw_content": s.raw_content,
                "score": s.score,
                "domain": s.domain,
                "source_type": s.source_type,
            }
        )

    payload: Dict[str, Any] = {
        "section_id": item.section_id,
        "topic": item.topic,
        "queries": list(item.queries or []),
        "items": out_items,
        "tool_calls_used": int(search.tool_calls_used or 0),
        "issues": list(search.issues or []),
    }

    if debug:
        sample_urls = [
            str(x.get("url", "")).strip() for x in out_items[:3] if x.get("url")
        ]
        dbg = dict(search.debug or {})
        dbg.update(
            {
                "max_results_per_query": max_results_per_query,
                "max_keep": max_keep,
                "returned": len(out_items),
                "sample_urls": sample_urls,
                "elapsed_ms": int((t1 - t0).total_seconds() * 1000),
            }
        )
        payload["_debug"] = dbg

    return payload


def reduce_research(state: ReportState, results: List[Dict[str, Any]]) -> ReportState:
    cfg = {**DEFAULT_CONFIG.__dict__, **(state.config or {})}
    debug = bool(cfg.get("debug_research", False))

    # Preserve any pre-populated sources (e.g., memory://important_context/*)
    # so they remain citeable throughout the pipeline.
    preserved_sources = [
        s
        for s in list(state.sources or [])
        if str(getattr(s, "url", "") or "").startswith("memory://")
    ]

    state.sources = list(preserved_sources)
    state.citations_by_section = {}

    if debug:
        state.issues_log.append(
            {
                "type": "research_debug_reduce_start",
                "chunks": len(results),
            }
        )

    dropped_non_dict = 0
    dropped_no_section_id = 0
    dropped_items_not_list = 0
    total_items_seen = 0
    added_sources = 0

    for chunk in results:
        if not isinstance(chunk, dict):
            dropped_non_dict += 1
            continue

        payload: Dict[str, Any] = chunk
        for k in ("run", "output", "result", "data"):
            v = payload.get(k)
            if isinstance(v, dict):
                payload = v
                break

        section_id = payload.get("section_id") or payload.get("sid") or ""
        if not isinstance(section_id, str):
            section_id = str(section_id)

        if debug and payload.get("_debug"):
            state.issues_log.append(
                {
                    "type": "research_debug_chunk",
                    "section_id": section_id,
                    "debug": payload.get("_debug"),
                }
            )

        issues_any: Any = payload.get("issues")
        if isinstance(issues_any, list) and issues_any:
            state.issues_log.append(
                {
                    "type": "research_search_issues",
                    "section_id": section_id,
                    "issues": issues_any,
                }
            )

        if not section_id:
            dropped_no_section_id += 1
            continue

        items_any: Any = payload.get("items")
        if items_any is None:
            items_any = payload.get("results")
        if items_any is None:
            items_any = []

        items = items_any
        if not isinstance(items, list):
            dropped_items_not_list += 1
            if debug:
                state.issues_log.append(
                    {
                        "type": "research_debug_items_not_list",
                        "section_id": section_id,
                        "items_type": type(items).__name__,
                    }
                )
            continue

        total_items_seen += len(items)
        buf = state.citations_by_section.setdefault(section_id, [])

        for r in items:
            if not isinstance(r, dict):
                continue

            url = str(r.get("url", "")).strip()
            if not url:
                continue

            sid = make_source_id()
            state.sources.append(
                SourceItem(
                    source_id=sid,
                    title=str(r.get("title", "")).strip() or url,
                    url=url,
                    snippet=str(r.get("snippet", "")).strip(),
                    raw_content=r.get("raw_content"),
                    score=float(r.get("score", 0.0) or 0.0),
                )
            )
            buf.append(sid)
            added_sources += 1

    if debug:
        state.issues_log.append(
            {
                "type": "research_debug_reduce_stats",
                "chunks": len(results),
                "dropped_non_dict": dropped_non_dict,
                "dropped_no_section_id": dropped_no_section_id,
                "dropped_items_not_list": dropped_items_not_list,
                "total_items_seen": total_items_seen,
                "added_sources": added_sources,
            }
        )

    state.phase = "research"
    return state


def run_research_subgraph(
    state: ReportState, *, search_client: SearchClient
) -> ReportState:
    cfg = {**DEFAULT_CONFIG.__dict__, **(state.config or {})}
    debug = bool(cfg.get("debug_research", False))

    plan = make_research_plan(state)
    items: List[ResearchWorkItem] = plan["items"]

    if debug:
        state.issues_log.append(
            {
                "type": "research_debug_plan",
                "items": len(items),
                "sample": [
                    {
                        "section_id": it.section_id,
                        "queries_total": len(list(it.queries or [])),
                        "queries_head": list(it.queries or [])[:2],
                    }
                    for it in items[:5]
                ],
            }
        )

    max_calls = int(cfg.get("max_total_tool_calls", 60))
    remaining = max(0, max_calls - state.counters.total_tool_calls)
    sections_before = len(items)
    queries_before = sum(len(list(it.queries or [])) for it in items)

    trimmed: List[ResearchWorkItem] = []
    budget = int(remaining)
    for it in items:
        if budget <= 0:
            break
        qs = [q for q in list(it.queries or []) if isinstance(q, str) and q.strip()]
        qs = qs[:budget]
        if not qs:
            continue
        trimmed.append(
            ResearchWorkItem(section_id=it.section_id, topic=it.topic, queries=qs)
        )
        budget -= len(qs)

    items = trimmed
    sections_after = len(items)
    queries_after = sum(len(list(it.queries or [])) for it in items)

    if debug:
        state.issues_log.append(
            {
                "type": "research_debug_budget",
                "max_total_tool_calls": max_calls,
                "already_used": state.counters.total_tool_calls,
                "remaining": remaining,
                "sections_before": sections_before,
                "sections_after": sections_after,
                "queries_before": queries_before,
                "queries_after": queries_after,
            }
        )

    sg = StateGraph(ResearchItemState)
    sg.add_node("run", run_research_item)
    sg.set_entry_point("run")
    sg.add_edge("run", END)
    app = sg.compile()

    inputs: List[ResearchItemState] = [
        {"cfg": cfg, "item": it, "search_client": search_client} for it in items
    ]
    outputs: List[Dict[str, Any]] = app.batch(inputs)

    if debug:
        state.issues_log.append(
            {
                "type": "research_debug_batch_done",
                "inputs": len(inputs),
                "outputs": len(outputs),
            }
        )

    used = 0
    for ch in outputs:
        if not isinstance(ch, dict):
            continue
        sid = ch.get("section_id")
        inc = int(ch.get("tool_calls_used", 0) or 0)
        used += inc
        if not sid:
            continue
        state.counters.research_queries_by_section[sid] = (
            state.counters.research_queries_by_section.get(sid, 0) + inc
        )
    state.counters.total_tool_calls += used

    return reduce_research(state, outputs)
