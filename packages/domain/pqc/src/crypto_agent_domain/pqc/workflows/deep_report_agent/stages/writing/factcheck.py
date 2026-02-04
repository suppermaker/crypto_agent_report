from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

from ...core.config import DEFAULT_CONFIG
from ...core.models import default_model
from ...core.prompts import FACTCHECK_EVAL_PROMPT, FACTCHECK_PLAN_PROMPT
from ...core.states import ReportState, SourceItem
from pydantic import BaseModel, Field, RootModel

from ...core.search import SearchClient
from ...utils.structured_output import invoke_structured
from ...utils.source_ids import make_source_id


class _FactCheckPlanItem(BaseModel):
    claim: str
    query: str


class _FactCheckPlan(RootModel[List[_FactCheckPlanItem]]):
    pass


class _FactCheckEval(BaseModel):
    verdict: str = "insufficient"
    detail: str = ""
    suggested_fix: str | None = None
    recommended_citations: List[str] = Field(default_factory=list)


@dataclass
class FactCheckResult:
    section_id: str
    issues: List[Dict[str, Any]]
    tool_calls_used: int = 0
    factcheck_queries_used: int = 0
    ingest_candidates: List[Dict[str, Any]] = field(default_factory=list)


def _merged_cfg(config: Optional[Dict[str, Any]]) -> Dict[str, Any]:
    return {**DEFAULT_CONFIG.__dict__, **(config or {})}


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
        return "Match the language of the report content"


def _upsert_source(
    state: ReportState, *, url: str, title: str, snippet: str, score: float = 0.0
) -> str | None:
    url = (url or "").strip()
    if not url:
        return None

    for s in state.sources:
        if s.url.strip() == url:
            return s.source_id

    src = SourceItem(
        source_id=make_source_id(),
        title=(title or "").strip() or url,
        url=url,
        snippet=(snippet or "").strip(),
        score=float(score or 0.0),
    )
    state.sources.append(src)
    return src.source_id


def plan_fact_checks(
    *,
    section_id: str,
    section_markdown: str,
    max_claims: int = 6,
    config: Optional[Dict[str, Any]] = None,
) -> List[Dict[str, str]]:
    cfg = _merged_cfg(config)
    query_lang_instruction = _get_query_language_instruction(cfg)

    payload = {
        "section_id": section_id,
        "section_markdown": section_markdown,
    }
    out = invoke_structured(
        default_model,
        schema=_FactCheckPlan,
        prompt=FACTCHECK_PLAN_PROMPT.format(
            max_claims=max_claims,
            query_language_instruction=query_lang_instruction,
        )
        + "\n\n"
        + str(payload),
    )
    return [{"claim": it.claim, "query": it.query} for it in (out.root or [])]


def run_fact_verifiability_check(
    *,
    search_client: SearchClient,
    section_id: str,
    section_markdown: str,
    allowed_source_ids: List[str],
    tool_calls_remaining: int,
    config: Optional[Dict[str, Any]] = None,
) -> FactCheckResult:
    cfg = _merged_cfg(config)
    max_claims = int(cfg.get("max_factcheck_claims", 6))
    max_q = int(cfg.get("max_factcheck_queries_per_section", 1))
    max_results = int(cfg.get("max_research_results_per_query", 5))
    max_ingest_per_query = int(cfg.get("max_factcheck_results_to_ingest", 5))

    _ = allowed_source_ids

    """
    fact_verification_prompt: 本节点用于章节事实和证据核查，侧重查证章节关键论断的可实证性，防止凭空捏造。
    """
    plan = plan_fact_checks(
        section_id=section_id,
        section_markdown=section_markdown,
        max_claims=max_claims,
        config=config,
    )[:max_q]
    issues: List[Dict[str, Any]] = []
    ingest_candidates: List[Dict[str, Any]] = []

    tool_calls_used = 0

    for item in plan:
        if tool_calls_used >= max(0, int(tool_calls_remaining or 0)):
            issues.append(
                {
                    "type": "factcheck",
                    "section_id": section_id,
                    "severity": "medium",
                    "claim": item.get("claim", ""),
                    "query": item.get("query", ""),
                    "verdict": "insufficient",
                    "detail": "Tool-call budget reached; unable to verify via search.",
                }
            )
            continue

        query = f"{item['query']}"

        search = search_client.search(
            topic=str(item.get("claim", "")).strip() or query,
            queries=[query],
            max_results_per_query=max_results,
            max_keep=max_results,
            config=cfg,
        )
        tool_calls_used += int(search.tool_calls_used or 0)

        ranked = search.items
        for r in ranked[:max_ingest_per_query]:
            ingest_candidates.append(
                {
                    "url": str(r.url).strip(),
                    "title": str(r.title or r.url),
                    "snippet": str(r.snippet or ""),
                    "score": float(r.score or 0.0),
                }
            )

        payload = {
            "section_id": section_id,
            # "section_markdown": section_markdown,
            "claim": item["claim"],
            "query": query,
            "evidence": [
                {
                    "title": r.title,
                    "url": r.url,
                    "snippet": r.snippet,
                }
                for r in ranked
            ],
        }
        fact_verification_prompt = FACTCHECK_EVAL_PROMPT + "\n\n" + str(payload)
        data = invoke_structured(
            default_model,
            schema=_FactCheckEval,
            prompt=fact_verification_prompt,
        )

        verdict = str(data.verdict or "insufficient").lower()
        if verdict not in ("supported", "contradicted", "insufficient"):
            verdict = "insufficient"

        if verdict == "supported":
            continue

        severity = "high" if verdict == "contradicted" else "medium"
        issues.append(
            {
                "type": "factcheck",
                "section_id": section_id,
                "severity": severity,
                "claim": item["claim"],
                "query": query,
                "verdict": verdict,
                "detail": str(data.detail or ""),
                "suggested_fix": data.suggested_fix,
                "suggested_citation_urls": [
                    str(r.url).strip()
                    for r in ranked[:max_ingest_per_query]
                    if str(r.url).strip()
                ],
                "evidence": [
                    {
                        "title": r.get("title"),
                        "url": r.get("url"),
                        "snippet": r.get("snippet"),
                    }
                    for r in payload["evidence"]
                ],
            }
        )

    return FactCheckResult(
        section_id=section_id,
        issues=issues,
        tool_calls_used=tool_calls_used,
        factcheck_queries_used=tool_calls_used,
        ingest_candidates=ingest_candidates,
    )


def apply_factcheck_result_to_state(
    state: ReportState, *, section_id: str, result: FactCheckResult
) -> List[Dict[str, Any]]:
    state.counters.total_tool_calls += int(result.tool_calls_used or 0)
    state.counters.factcheck_queries_by_section[section_id] = (
        state.counters.factcheck_queries_by_section.get(section_id, 0)
        + int(result.factcheck_queries_used or 0)
    )

    url_to_sid: Dict[str, str] = {}
    for it in list(result.ingest_candidates or []):
        if not isinstance(it, dict):
            continue
        url = str(it.get("url", "")).strip()
        if not url:
            continue
        sid = _upsert_source(
            state,
            url=url,
            title=str(it.get("title", "") or url),
            snippet=str(it.get("snippet", "")),
            score=float(it.get("score", 0.0) or 0.0),
        )
        if sid:
            url_to_sid[url] = sid

    if url_to_sid:
        lst = state.citations_by_section.setdefault(section_id, [])
        for sid in url_to_sid.values():
            if sid not in lst:
                lst.append(sid)

    issues: List[Dict[str, Any]] = []
    for it in list(result.issues or []):
        if not isinstance(it, dict):
            continue
        it2 = dict(it)
        urls = it2.pop("suggested_citation_urls", None)
        if isinstance(urls, list):
            sids: List[str] = []
            for u in urls:
                sid = url_to_sid.get(str(u).strip())
                if sid and sid not in sids:
                    sids.append(sid)
            it2["suggested_citations"] = sids
        issues.append(it2)
    return issues
