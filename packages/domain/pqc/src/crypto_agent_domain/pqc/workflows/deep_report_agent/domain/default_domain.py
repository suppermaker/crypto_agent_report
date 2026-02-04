from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List, Sequence
from urllib.parse import urlparse

from ..core.search import SearchClient, SearchItem, SearchResult
from ..utils.web_search import tavily_search


def _domain_of(url: str) -> str:
    u = (url or "").strip()
    if not u:
        return ""
    try:
        p = urlparse(u)
    except Exception:
        return ""
    netloc = (p.netloc or "").strip().lower()
    if ":" in netloc:
        netloc = netloc.split(":", 1)[0]
    if netloc.startswith("www."):
        netloc = netloc[4:]
    return netloc


@dataclass
class DefaultSearchClient(SearchClient):
    """Default (domain-agnostic) search client.

    Uses simple web search only (Tavily), without domain filtering,
    vector retrieval, or LLM-based curation.
    """

    def search(
        self,
        *,
        topic: str,
        queries: Sequence[str],
        max_results_per_query: int,
        max_keep: int,
        config: Dict[str, Any] | None = None,
        debug: bool = False,
    ) -> SearchResult:
        _ = (topic, config)  # topic is informational for simple web search

        max_results = max(1, int(max_results_per_query or 1))
        cap = int(max_keep or 0)

        tool_calls_used = 0
        issues: List[Dict[str, Any]] = []
        out: List[SearchItem] = []
        seen_urls: set[str] = set()
        dbg: Dict[str, Any] = {}
        per_query_counts: List[Dict[str, Any]] = []

        for q in list(queries or []):
            qq = str(q or "").strip()
            if not qq:
                continue

            raw = tavily_search(qq, max_results=max_results)
            tool_calls_used += 1

            added = 0
            for r in list(raw or []):
                if not isinstance(r, dict):
                    continue
                if r.get("_error") is True:
                    issues.append(
                        {
                            "type": "search_tool_error",
                            "query": qq,
                            "error": r.get("error", ""),
                        }
                    )
                    continue

                url = str(r.get("url", "") or "").strip()
                if not url or url in seen_urls:
                    continue
                seen_urls.add(url)

                title = str(r.get("title", "") or "").strip() or url
                snippet = str(r.get("snippet", "") or "").strip()
                raw_content_any = r.get("raw_content")
                raw_content = (
                    str(raw_content_any) if raw_content_any is not None else None
                )

                out.append(
                    SearchItem(
                        url=url,
                        title=title,
                        snippet=snippet,
                        raw_content=raw_content,
                        domain=_domain_of(url),
                        source_type="web",
                        score=0.0,
                    )
                )
                added += 1

                if cap > 0 and len(out) >= cap:
                    break

            if debug:
                per_query_counts.append(
                    {
                        "query": qq,
                        "max_results": max_results,
                        "added": added,
                    }
                )

            if cap > 0 and len(out) >= cap:
                break

        if debug:
            dbg = {
                "queries_in": len(
                    [q for q in list(queries or []) if str(q or "").strip()]
                ),
                "max_results_per_query": max_results,
                "max_keep": cap,
                "returned": len(out),
                "per_query": per_query_counts,
            }

        return SearchResult(
            items=out,
            tool_calls_used=int(tool_calls_used or 0),
            issues=issues,
            debug=dbg,
        )
