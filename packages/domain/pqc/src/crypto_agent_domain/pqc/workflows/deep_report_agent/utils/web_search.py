from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Dict, List

from langchain_tavily import TavilySearch


def tavily_search(query: str, *, max_results: int = 5) -> List[Dict[str, Any]]:
    """Return normalized Tavily results.

    Thin wrapper that normalizes field names and degrades gracefully on errors.
    """

    try:
        tool = TavilySearch(max_results=max_results)
        res = tool.invoke({"query": query})
    except Exception as e:
        return [
            {
                "_error": True,
                "error": repr(e),
                "title": "",
                "url": "",
                "snippet": "",
                "raw_content": None,
                "retrieved_at": datetime.now(timezone.utc),
            }
        ]

    items: Any = res
    if isinstance(res, dict) and isinstance(res.get("results"), list):
        items = res.get("results")

    out: List[Dict[str, Any]] = []
    if not isinstance(items, list):
        return out

    for r in items:
        if not isinstance(r, dict):
            continue

        url = r.get("url", "")
        title = r.get("title", "")
        snippet = r.get("content", "")
        if r.get("snippet"):
            snippet = r.get("snippet", "")

        out.append(
            {
                "title": title,
                "url": url,
                "snippet": snippet,
                "raw_content": r.get("raw_content"),
                "retrieved_at": datetime.now(timezone.utc),
            }
        )

    return out
