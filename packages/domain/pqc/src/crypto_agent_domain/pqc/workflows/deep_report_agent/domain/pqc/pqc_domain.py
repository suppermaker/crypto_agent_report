from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, Sequence, Tuple
from urllib.parse import urlparse

from ...core.config import PROJECT_ROOT
from ...core.models import default_model
from ...core.search import SearchClient, SearchItem, SearchResult
from .pqc_advanced_search import AdvancedWebSearchResult, advanced_web_search


# Domain-specific defaults for PQC search.
# These keys are intentionally NOT defined in core/config.py.
_PQC_DOMAIN_DEFAULTS: Dict[str, Any] = {
    # Optional local vector retrieval
    # Web search (Tavily) is enabled by default; can be disabled via state.config.
    "research_tavily_search_enabled": True,
    "research_vector_search_enabled": True,
    "research_milvus_uri": "https://milvus.db.cryptollm.net",
    # Milvus connection params (do NOT use env vars in domain logic)
    # NOTE: keep pwd empty by default; override via state.config in runtime.
    "research_milvus_db_name": "db_crypto_pqc",
    "research_milvus_user": "user_crypto_pqc",
    "research_milvus_pwd": "xidianDBA",
    "research_milvus_collection": "papers_collection",
    "research_vector_top_k_per_question": 8,
    "research_vector_rerank_k": 8,
    "research_vector_snippet_max_chars": 400,
    "research_curation_title_max_chars": 200,
    "research_curation_snippet_max_chars": 300,
}


_NIST_DOMAIN_SUFFIX = "nist.gov"

# Academic / paper-first sources (keep this intentionally strict).
_ACADEMIC_DOMAIN_SUFFIXES: Tuple[str, ...] = (
    "arxiv.org",
    "eprint.iacr.org",
    "ia.cr",
    "doi.org",
    "dl.acm.org",
    "ieeexplore.ieee.org",
    "link.springer.com",
    "sciencedirect.com",
    "onlinelibrary.wiley.com",
    "tandfonline.com",
    "nature.com",
    "science.org",
    "jstor.org",
    "openreview.net",
    "proceedings.mlr.press",
    "aclanthology.org",
    "drops.dagstuhl.de",
    "hal.science",
)

_ACADEMIC_TLD_SUFFIXES_FOR_PDF: Tuple[str, ...] = (
    "edu",
    "ac.uk",
    "ac.jp",
    "ac.cn",
    "edu.cn",
)


def _matches_domain_suffix(domain: str, suffix: str) -> bool:
    d = (domain or "").strip().lower()
    s = (suffix or "").strip().lower()
    if not d or not s:
        return False
    return d == s or d.endswith("." + s)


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


def _is_pdf_url(url: str) -> bool:
    u = (url or "").lower().strip()
    if not u:
        return False
    try:
        p = urlparse(u)
    except Exception:
        return u.endswith(".pdf")
    return (p.path or "").lower().endswith(".pdf")


def _is_milvus_url(url: str) -> bool:
    u = (url or "").strip()
    if not u:
        return False
    try:
        return (urlparse(u).scheme or "").lower() == "milvus"
    except Exception:
        return False


def _domain_policy(domain: str, url: str) -> tuple[bool, str]:
    """PQC domain allowlist policy.

    Returns:
        (allowed, source_type)
        - source_type: "nist" | "paper" | "vector" | "blocked"
    """

    if _is_milvus_url(url):
        return True, "vector"

    if _matches_domain_suffix(domain, _NIST_DOMAIN_SUFFIX):
        return True, "nist"

    for s in _ACADEMIC_DOMAIN_SUFFIXES:
        if _matches_domain_suffix(domain, s):
            return True, "paper"

    if _is_pdf_url(url):
        for tld in _ACADEMIC_TLD_SUFFIXES_FOR_PDF:
            if _matches_domain_suffix(domain, tld):
                return True, "paper"

    return False, "blocked"


def _infer_source_type(domain: str, url: str) -> str:
    allowed, st = _domain_policy(domain, url)
    if allowed:
        return st
    return "web"


def pqc_search(
    *,
    topic: str,
    queries: Sequence[str],
    max_results_per_query: int,
    max_keep: int,
    llm: Any = None,
    debug: bool = False,
    questions_per_query: int = 3,
    vector_top_k_per_question: int = 8,
    vector_rerank_k: int = 8,
    config: Dict[str, Any] | None = None,
) -> AdvancedWebSearchResult:
    """PQC search orchestration (web + optional local vector retrieval).

    Domain-specific policy is applied during curation (NIST + academic allowlist).
    """

    llm = default_model if llm is None else llm
    cfg: Dict[str, Any] = dict(_PQC_DOMAIN_DEFAULTS)
    cfg.update(dict(config or {}))

    return advanced_web_search(
        topic=str(topic or "").strip(),
        queries=list(queries or []),
        max_results_per_query=int(max_results_per_query or 0),
        max_keep=int(max_keep or 0),
        llm=llm,
        debug=bool(debug),
        apply_domain_policy=True,
        domain_policy=_domain_policy,
        infer_source_type=_infer_source_type,
        config=cfg,
    )


@dataclass
class PQCSearchClient(SearchClient):
    """Default PQC domain search client."""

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
        res = pqc_search(
            topic=str(topic or "").strip(),
            queries=list(queries or []),
            max_results_per_query=int(max_results_per_query or 0),
            max_keep=int(max_keep or 0),
            config=config,
            debug=bool(debug),
        )

        items = [
            SearchItem(
                url=str(it.url or "").strip(),
                title=str(it.title or "").strip(),
                snippet=str(it.snippet or ""),
                raw_content=it.raw_content,
                domain=str(it.domain or "") or _domain_of(str(it.url or "")),
                source_type=str(it.source_type or "web"),
                score=float(it.score or 0.0),
            )
            for it in list(getattr(res, "items", []) or [])
        ]

        return SearchResult(
            items=items,
            tool_calls_used=int(getattr(res, "tool_calls_used", 0) or 0),
            issues=list(getattr(res, "issues", []) or []),
            debug=dict(getattr(res, "debug", {}) or {}),
        )
