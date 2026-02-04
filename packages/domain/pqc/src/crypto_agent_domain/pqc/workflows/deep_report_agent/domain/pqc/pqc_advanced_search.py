"""PQC-specific advanced search building blocks.

This module intentionally lives under `domain/` because its current usage is
limited to the PQC domain search client.
"""

from __future__ import annotations
from dataclasses import dataclass, field
from concurrent.futures import ThreadPoolExecutor
import importlib.util
import logging
import os
from typing import Any, Dict, List, Optional, Sequence
from urllib.parse import urlparse, urlunparse

from pydantic import BaseModel, Field

from ...core.models import default_model, embed_model, rerank_model
from ...core.config import PROJECT_ROOT
from ...utils.structured_output import invoke_structured


# TODO 过滤的日志
_MILVUS_LOGGER = logging.getLogger("langchain_milvus.vectorstores.milvus")


class _SuppressAsyncMilvusClientInitWarning(logging.Filter):
    def filter(self, record: logging.LogRecord) -> bool:
        msg = record.getMessage()
        return (
            "Failed to initialize AsyncMilvusClient during Milvus initialization"
            not in msg
        )


if not any(
    isinstance(f, _SuppressAsyncMilvusClientInitWarning) for f in _MILVUS_LOGGER.filters
):
    _MILVUS_LOGGER.addFilter(_SuppressAsyncMilvusClientInitWarning())


def _safe_str(v: Any) -> str:
    return "" if v is None else str(v)


def _looks_like_local_path(uri: str) -> bool:
    u = str(uri or "").strip()
    if not u:
        return False
    if "://" in u:
        return False
    if u.endswith(".db"):
        return True
    if u.startswith(("/", "./", "../")):
        return True
    return os.path.exists(u)


def _get_milvus_vector_store(*, uri: str) -> tuple[Any, Dict[str, Any], str]:
    """Create infra MilvusVectorStore (preferred) for vector retrieval."""

    try:
        from crypto_agent_infra.storage.vector.milvus_store import MilvusVectorStore
    except Exception as e:
        return None, {}, f"missing_infra_milvus_store: {repr(e)}"

    db_name = (
        os.getenv("MILVUS_DB_NAME")
        or os.getenv("MILVUS_DATABASE")
        or os.getenv("MILVUS_DB")
        or "default"
    )
    user = os.getenv("MILVUS_USER") or os.getenv("MILVUS_USERNAME") or ""
    pwd = (
        os.getenv("MILVUS_PWD")
        or os.getenv("MILVUS_PASSWORD")
        or os.getenv("MILVUS_PASS")
        or ""
    )

    try:
        store = MilvusVectorStore(uri=uri, db_name=db_name, user=user, pwd=pwd)
    except Exception as e:
        return None, {"uri": uri, "db_name": db_name, "user": user}, repr(e)

    return (
        store,
        {
            "uri": uri,
            "db_name": db_name,
            "user": user,
        },
        "",
    )


def _canonicalize_url(url: str) -> str:
    u = (url or "").strip()
    if not u:
        return ""
    try:
        p = urlparse(u)
    except Exception:
        return u

    netloc = (p.netloc or "").strip().lower()
    if ":" in netloc:
        netloc = netloc.split(":", 1)[0]
    if netloc.startswith("www."):
        netloc = netloc[4:]

    path = (p.path or "").strip()
    if path != "/":
        path = path.rstrip("/")

    cleaned = p._replace(netloc=netloc, path=path, fragment="")
    return urlunparse(cleaned)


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


@dataclass(frozen=True)
class CuratedSearchItem:
    url: str
    title: str
    snippet: str = ""
    raw_content: Optional[str] = None
    domain: str = ""
    source_type: str = "paper"  # "paper" | "nist" | "web" | "vector"
    score: float = 0.0


@dataclass
class CuratedSearchResult:
    items: List[CuratedSearchItem] = field(default_factory=list)
    issues: List[Dict[str, Any]] = field(default_factory=list)
    debug: Dict[str, Any] = field(default_factory=dict)


class _LLMSelectedItem(BaseModel):
    candidate_id: int
    score: float = Field(ge=0.0, le=1.0, default=0.5)
    rationale: str = ""


class _LLMSearchCuration(BaseModel):
    selected: List[_LLMSelectedItem] = Field(default_factory=list)


class _LLMQueryQuestions(BaseModel):
    query: str
    questions: List[str] = Field(default_factory=list)


class _LLMQuestionGen(BaseModel):
    items: List[_LLMQueryQuestions] = Field(default_factory=list)


def _build_question_gen_prompt(
    *,
    topic: str,
    queries: Sequence[str],
    questions_per_query: int,
) -> str:
    return "\n".join(
        [
            "You generate retrieval questions for a local vector database (RAG).",
            "",
            "Task:",
            "- For EACH input query, generate short, specific, standalone questions.",
            f"- Generate exactly {int(questions_per_query)} questions per query.",
            "",
            "Requirements:",
            "- Topic relevance: questions must match the intended meaning in Topic.",
            "- Coverage: vary sub-aspects, terminology, and phrasing; avoid duplicates.",
            "- Language: match the language of each query.",
            "- Do NOT add new queries; only generate questions.",
            "",
            f"Topic: {topic}",
            f"Queries: {list(queries)}",
        ]
    )


def generate_vector_questions(
    *,
    topic: str,
    queries: Sequence[str],
    questions_per_query: int,
    llm: Any,
) -> tuple[List[str], List[Dict[str, Any]], Dict[str, Any]]:
    qpp = max(1, int(questions_per_query or 1))

    cleaned_queries: List[str] = []
    seen_q: set[str] = set()
    for q in list(queries or []):
        s = str(q or "").strip()
        if not s:
            continue
        if s in seen_q:
            continue
        seen_q.add(s)
        cleaned_queries.append(s)

    if not cleaned_queries:
        return [], [], {"queries_in": 0, "questions_generated": 0}

    prompt = _build_question_gen_prompt(
        topic=topic,
        queries=cleaned_queries,
        questions_per_query=qpp,
    )

    issues: List[Dict[str, Any]] = []
    questions: List[str] = []
    try:
        out = invoke_structured(llm, schema=_LLMQuestionGen, prompt=prompt)
        by_query: Dict[str, List[str]] = {
            str(it.query or "").strip(): [
                str(x).strip()
                for x in list(it.questions or [])
                if isinstance(x, str) and x.strip()
            ][:qpp]
            for it in list(out.items or [])
            if isinstance(it, _LLMQueryQuestions)
        }

        for q in cleaned_queries:
            qs = by_query.get(q, [])
            if not qs:
                qs = [q]
            seen_local: set[str] = set()
            for x in qs[:qpp]:
                if x in seen_local:
                    continue
                seen_local.add(x)
                questions.append(x)
    except Exception as e:
        issues.append({"type": "question_gen_llm_error", "error": repr(e)})
        questions = list(cleaned_queries)

    uniq: List[str] = []
    seen: set[str] = set()
    for q in questions:
        s = str(q or "").strip()
        if not s or s in seen:
            continue
        seen.add(s)
        uniq.append(s)

    dbg = {
        "queries_in": len(cleaned_queries),
        "questions_per_query": qpp,
        "questions_generated": len(uniq),
    }
    return uniq, issues, dbg


def _build_curation_prompt(
    *,
    topic: str,
    queries: Sequence[str],
    candidates: Sequence[CuratedSearchItem],
    max_keep: int,
    title_max_chars: int = 200,
    snippet_max_chars: int = 300,
) -> str:
    lines: List[str] = []
    for i, c in enumerate(candidates, start=1):
        title = (c.title or "").strip()[:title_max_chars]
        snippet = (c.snippet or "").strip().replace("\n", " ")[:snippet_max_chars]
        lines.append(f"{i}. [{c.source_type}] {title} | {c.url} | {snippet}".strip())

    return "\n".join(
        [
            "You are a search result curator for technical report writing.",
            "",
            "Task:",
            f"- Given a Topic and a list of candidates, select up to {int(max_keep)} best sources.",
            "- Candidates may come from web search or a local vector database; keep only topic-relevant ones.",
            "",
            "Requirements:",
            "- Topic relevance: the source MUST be about the intended meaning in Topic.",
            "- Disambiguation: if a term is ambiguous , keep only sources matching the Topic context.",
            "- Deduplicate: remove near-duplicates that refer to the same content; keep the most relevant.",
            "- Ranking: order by topic relevance and usefulness for a technical report.",
            "- Output ONLY selected candidate ids; do not invent new urls.",
            "",
            f"Topic: {topic}",
            f"Queries: {list(queries)}",
            "",
            "Candidates:",
            *lines,
            "",
            "Output Format (JSON):",
            "Return a JSON object with a 'selected' array. Each item must have:",
            "- candidate_id: integer, the number from the candidate list above",
            "- score: float between 0.0 and 1.0, relevance score",
            "- rationale: string, brief explanation for selection",
            "",
            "Example:",
            '{"selected": [{"candidate_id": 1, "score": 0.9, "rationale": "Primary NIST source"}]}',
        ]
    )


def curate_search_results(
    *,
    topic: str,
    candidates: Sequence[Dict[str, Any]],
    max_keep: int,
    queries: Sequence[str] = (),
    llm: Any = None,
    debug: bool = False,
    apply_domain_policy: bool = True,
    domain_policy: Any = None,
    infer_source_type: Any = None,
    title_max_chars: int = 200,
    snippet_max_chars: int = 300,
) -> CuratedSearchResult:
    llm = default_model if llm is None else llm
    max_keep_i = max(0, int(max_keep or 0))

    normalized: List[CuratedSearchItem] = []
    seen: set[str] = set()
    dropped_domain = 0
    dropped_empty_url = 0

    for r in list(candidates or []):
        if not isinstance(r, dict):
            continue
        url = _safe_str(r.get("url")).strip()
        if not url:
            dropped_empty_url += 1
            continue

        canon = _canonicalize_url(url)
        if canon and canon in seen:
            continue
        if canon:
            seen.add(canon)

        domain = _domain_of(url)
        st = str(r.get("source_type") or "").strip()
        if not st:
            if infer_source_type is not None:
                try:
                    st = str(infer_source_type(domain, url) or "").strip()
                except Exception:
                    st = ""
        source_type = st or "web"

        if apply_domain_policy:
            allowed = True
            if domain_policy is not None:
                try:
                    allowed = bool(domain_policy(domain, url)[0])
                except Exception:
                    allowed = True
            if not allowed:
                dropped_domain += 1
                continue

        title = _safe_str(r.get("title")).strip()
        snippet = _safe_str(r.get("snippet") or r.get("content")).strip()
        raw_content_any = r.get("raw_content")
        raw_content = (
            _safe_str(raw_content_any) if raw_content_any is not None else None
        )

        normalized.append(
            CuratedSearchItem(
                url=url,
                title=title,
                snippet=snippet,
                raw_content=raw_content,
                domain=domain,
                source_type=source_type,
                score=0.0,
            )
        )

    if not normalized:
        return CuratedSearchResult(
            items=[],
            issues=[],
            debug={
                "candidates_in": len(list(candidates or [])),
                "normalized": 0,
                "dropped_domain": dropped_domain,
                "dropped_empty_url": dropped_empty_url,
            }
            if debug
            else {},
        )

    prompt = _build_curation_prompt(
        topic=topic,
        queries=queries,
        candidates=normalized,
        max_keep=max_keep_i if max_keep_i > 0 else len(normalized),
        title_max_chars=title_max_chars,
        snippet_max_chars=snippet_max_chars,
    )

    issues: List[Dict[str, Any]] = []
    selected_items: List[CuratedSearchItem] = []

    try:
        out = invoke_structured(llm, schema=_LLMSearchCuration, prompt=prompt)
        id_to_item = {i: c for i, c in enumerate(normalized, start=1)}

        seen_ids: set[int] = set()
        for it in list(out.selected or []):
            try:
                cid_raw: object = getattr(it, "candidate_id", 0)
                if not isinstance(cid_raw, (int, str)):
                    continue
                cid = int(cid_raw)
            except Exception:
                continue
            if cid <= 0 or cid not in id_to_item or cid in seen_ids:
                continue
            seen_ids.add(cid)
            base = id_to_item[cid]
            selected_items.append(
                CuratedSearchItem(
                    url=base.url,
                    title=base.title,
                    snippet=base.snippet,
                    raw_content=base.raw_content,
                    domain=base.domain,
                    source_type=base.source_type,
                    score=float(getattr(it, "score", 0.0) or 0.0),
                )
            )
            if max_keep_i > 0 and len(selected_items) >= max_keep_i:
                break

    except Exception as e:
        issues.append({"type": "search_curation_llm_error", "error": repr(e)})

    if not selected_items:
        take = normalized if max_keep_i <= 0 else normalized[:max_keep_i]
        selected_items = [
            CuratedSearchItem(
                url=c.url,
                title=c.title,
                snippet=c.snippet,
                raw_content=c.raw_content,
                domain=c.domain,
                source_type=c.source_type,
                score=c.score,
            )
            for c in take
        ]

    dbg: Dict[str, Any] = {}
    if debug:
        dbg = {
            "candidates_in": len(list(candidates or [])),
            "normalized": len(normalized),
            "selected": len(selected_items),
            "dropped_domain": dropped_domain,
            "dropped_empty_url": dropped_empty_url,
        }

    return CuratedSearchResult(items=selected_items, issues=issues, debug=dbg)


def _rerank_yes_no_scores(
    *,
    query: str,
    passages: Sequence[str],
    max_passage_chars: int = 3500,
) -> List[float]:
    q = str(query or "").strip()
    if not q:
        return [0.0 for _ in list(passages or [])]

    docs: List[str] = []
    for p in list(passages or []):
        s = str(p or "").strip()
        if max_passage_chars > 0 and len(s) > max_passage_chars:
            s = s[:max_passage_chars]
        docs.append(s)

    if not docs:
        return []

    try:
        results: Any = rerank_model(query=q, documents=docs, top_n=len(docs))
    except Exception:
        return [0.0 for _ in docs]

    scores = [0.0 for _ in docs]
    if isinstance(results, list):
        for r in results:
            if not isinstance(r, dict):
                continue
            try:
                idx_raw: object = r.get("index")
                score_raw: object = r.get("relevance_score")
                if not isinstance(idx_raw, (int, str)):
                    continue
                if not isinstance(score_raw, (int, float, str)):
                    continue
                idx = int(str(idx_raw))
                score = float(str(score_raw))
            except Exception:
                continue
            if 0 <= idx < len(scores):
                if score < 0.0:
                    score = 0.0
                elif score > 1.0:
                    score = 1.0
                scores[idx] = score

    return scores


def milvus_vector_search(
    *,
    questions: Sequence[str],
    milvus_uri: str = str(PROJECT_ROOT / "workspace/milvus_0.6b.db"),
    collection_name: str = "markdown_collection",
    top_k_per_question: int = 8,
    rerank_k: int = 8,
    snippet_max_chars: int = 400,
    rerank_max_passage_chars: int = 3500,
) -> tuple[List[Dict[str, Any]], List[Dict[str, Any]], Dict[str, Any]]:
    uri = str(milvus_uri or "").strip()
    if not uri:
        return [], [{"type": "vector_search_error", "error": "missing_milvus_uri"}], {}
    if _looks_like_local_path(uri) and not os.path.exists(uri):
        return (
            [],
            [{"type": "vector_search_error", "error": f"milvus_db_not_found: {uri}"}],
            {},
        )

    cleaned_questions: List[str] = []
    seen_q: set[str] = set()
    for q in list(questions or []):
        s = str(q or "").strip()
        if not s or s in seen_q:
            continue
        seen_q.add(s)
        cleaned_questions.append(s)

    if not cleaned_questions:
        return [], [], {"questions_in": 0, "candidates_out": 0}

    issues: List[Dict[str, Any]] = []

    store, store_dbg, store_err = _get_milvus_vector_store(uri=uri)
    if store is None:
        issues.append({"type": "vector_search_connect_error", "error": store_err})
        return [], issues, {"store": store_dbg} if store_dbg else {}

    per_question_retrieved = 0
    per_question_reranked = 0
    out: List[Dict[str, Any]] = []

    for q in cleaned_questions:
        try:
            q_vec: List[float] = embed_model.embed_query(q)
        except Exception as e:
            issues.append(
                {"type": "vector_search_embed_error", "query": q, "error": repr(e)}
            )
            continue
        if not q_vec:
            issues.append({"type": "vector_search_embed_empty", "query": q})
            continue

        try:
            res: Any = store.search(
                str(collection_name or "markdown_collection"),
                vectors=[q_vec],
                limit=max(1, int(top_k_per_question or 1)),
                output_fields=["*"],
            )
        except Exception as e:
            issues.append(
                {"type": "vector_search_query_error", "query": q, "error": repr(e)}
            )
            continue

        hits: List[Any] = []
        if isinstance(res, list) and res:
            first = res[0]
            if isinstance(first, list):
                hits = list(first)

        passages: List[str] = []
        docs_meta: List[Dict[str, Any]] = []
        docs_ids: List[str] = []
        for h in hits:
            meta = getattr(h, "metadata", None)
            meta_d = meta if isinstance(meta, dict) else {}
            text = (
                meta_d.get("text")
                or meta_d.get("content")
                or meta_d.get("page_content")
                or ""
            )
            if not isinstance(text, str) or not text.strip():
                continue
            hid = getattr(h, "id", None)
            docs_ids.append(str(hid) if hid is not None else "")
            passages.append(text)
            docs_meta.append(meta_d)

        per_question_retrieved += len(passages)

        rerank_top = max(1, int(rerank_k or 1))
        try:
            scores = _rerank_yes_no_scores(
                query=q,
                passages=passages[:rerank_top],
                max_passage_chars=rerank_max_passage_chars,
            )
        except Exception as e:
            issues.append({"type": "vector_rerank_error", "query": q, "error": repr(e)})
            scores = [0.0 for _ in passages[:rerank_top]]

        per_question_reranked += len(scores)

        for i, score in enumerate(scores):
            meta = docs_meta[i] if i < len(docs_meta) else {}
            source = str(meta.get("source") or meta.get("url") or "").strip()
            pk = str(
                meta.get("pk")
                or meta.get("id")
                or meta.get("milvus_id")
                or (docs_ids[i] if i < len(docs_ids) else "")
                or ""
            ).strip()
            url = source or (
                f"milvus://{collection_name}/{pk}"
                if pk
                else f"milvus://{collection_name}/{q}#{i}"
            )

            h1 = str(meta.get("Header1") or meta.get("header1") or "").strip()
            h2 = str(meta.get("Header2") or meta.get("header2") or "").strip()
            title = h2 or h1 or (source if source else url)

            content = passages[i]
            snippet = content.strip().replace("\n", " ")[:snippet_max_chars]
            out.append(
                {
                    "title": title,
                    "url": url,
                    "snippet": snippet,
                    "raw_content": content,
                    "score": float(score),
                    "source_type": "vector",
                    "domain": _domain_of(url),
                }
            )

    dedup: Dict[str, Dict[str, Any]] = {}
    for it in out:
        url = str(it.get("url", "")).strip()
        if not url:
            continue
        key = _canonicalize_url(url)
        prev = dedup.get(key)
        if prev is None or float(it.get("score", 0.0) or 0.0) > float(
            prev.get("score", 0.0) or 0.0
        ):
            dedup[key] = it

    merged = sorted(
        dedup.values(), key=lambda x: float(x.get("score", 0.0) or 0.0), reverse=True
    )
    dbg = {
        "store": store_dbg,
        "questions_in": len(cleaned_questions),
        "top_k_per_question": int(top_k_per_question or 0),
        "rerank_k": int(rerank_k or 0),
        "retrieved_total": per_question_retrieved,
        "reranked_total": per_question_reranked,
        "candidates_out": len(merged),
    }
    return merged, issues, dbg


def _vector_search_available(*, milvus_uri: str) -> tuple[bool, str]:
    uri = str(milvus_uri or "").strip()
    if not uri:
        return False, "missing_milvus_uri"
    if not os.path.exists(uri):
        return False, f"milvus_db_not_found: {uri}"
    if importlib.util.find_spec("pymilvus") is None:
        return False, "missing_pymilvus"
    return True, ""


@dataclass
class AdvancedWebSearchResult:
    items: List[CuratedSearchItem] = field(default_factory=list)
    tool_calls_used: int = 0
    issues: List[Dict[str, Any]] = field(default_factory=list)
    debug: Dict[str, Any] = field(default_factory=dict)


def advanced_web_search(
    *,
    topic: str,
    queries: Sequence[str],
    max_results_per_query: int,
    max_keep: int,
    llm: Any,
    debug: bool,
    apply_domain_policy: bool,
    domain_policy: Any,
    infer_source_type: Any,
    config: Dict[str, Any],
) -> AdvancedWebSearchResult:
    """Orchestrate Tavily + optional Milvus vector retrieval + curation."""

    max_results = max(1, int(max_results_per_query or 1))

    def _run_tavily() -> tuple[List[Dict[str, Any]], List[Dict[str, Any]], int]:
        from ...utils.web_search import tavily_search

        raw: List[Dict[str, Any]] = []
        issues: List[Dict[str, Any]] = []
        tool_calls_used = 0
        for q in list(queries or []):
            qq = str(q or "").strip()
            if not qq:
                continue
            res = tavily_search(qq, max_results=max_results)
            tool_calls_used += 1
            for r in list(res or []):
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
                raw.append(r)
        return raw, issues, tool_calls_used

    def _run_vector() -> tuple[
        List[Dict[str, Any]], List[Dict[str, Any]], Dict[str, Any]
    ]:
        if not bool(config.get("research_vector_search_enabled", False)):
            return [], [], {"enabled": False} if debug else {}

        questions, q_issues, q_dbg = generate_vector_questions(
            topic=str(topic or "").strip(),
            queries=list(queries or []),
            questions_per_query=max(1, int(config.get("questions_per_query", 3) or 3)),
            llm=llm,
        )

        vec, v_issues, v_dbg = milvus_vector_search(
            questions=questions,
            milvus_uri=str(
                config.get("research_milvus_uri")
                or str(PROJECT_ROOT / "workspace/milvus_0.6b.db")
            ),
            collection_name=str(
                config.get("research_milvus_collection") or "markdown_collection"
            ),
            top_k_per_question=int(
                config.get("research_vector_top_k_per_question", 8) or 8
            ),
            rerank_k=int(config.get("research_vector_rerank_k", 8) or 8),
            snippet_max_chars=int(
                config.get("research_vector_snippet_max_chars", 400) or 400
            ),
            rerank_max_passage_chars=int(
                config.get("research_rerank_passage_max_chars", 3500) or 3500
            ),
        )

        cap = max(0, int(max_keep or 0))
        if cap > 0 and len(vec) > cap:
            vec = vec[:cap]

        dbg: Dict[str, Any] = {}
        if debug:
            dbg = {"enabled": True, "question_gen": q_dbg, "vector_search": v_dbg}
        return vec, [*q_issues, *v_issues], dbg

    tavily_raw: List[Dict[str, Any]] = []
    tavily_issues: List[Dict[str, Any]] = []
    tool_calls_used = 0
    vector_raw: List[Dict[str, Any]] = []
    vector_issues: List[Dict[str, Any]] = []
    vector_debug: Dict[str, Any] = {}

    with ThreadPoolExecutor(max_workers=2) as ex:
        f_tavily = ex.submit(_run_tavily)
        f_vector = ex.submit(_run_vector)

        try:
            tavily_raw, tavily_issues, tool_calls_used = f_tavily.result()
        except Exception as e:
            tavily_raw = []
            tavily_issues = [{"type": "search_tool_error", "error": repr(e)}]
            tool_calls_used = 0

        try:
            vector_raw, vector_issues, vector_debug = f_vector.result()
        except Exception as e:
            vector_raw = []
            vector_issues = [{"type": "vector_search_error", "error": repr(e)}]
            vector_debug = {}

    merged_candidates = [*tavily_raw, *vector_raw]

    curated = curate_search_results(
        topic=str(topic or "").strip(),
        candidates=merged_candidates,
        max_keep=max(0, int(max_keep or 0)),
        queries=list(queries or []),
        llm=llm,
        debug=bool(debug),
        apply_domain_policy=apply_domain_policy,
        domain_policy=domain_policy,
        infer_source_type=infer_source_type,
        title_max_chars=int(
            config.get("research_curation_title_max_chars", 200) or 200
        ),
        snippet_max_chars=int(
            config.get("research_curation_snippet_max_chars", 300) or 300
        ),
    )

    dbg: Dict[str, Any] = dict(curated.debug or {})
    if debug and vector_debug:
        dbg["vector"] = vector_debug

    return AdvancedWebSearchResult(
        items=curated.items,
        tool_calls_used=int(tool_calls_used or 0),
        issues=[
            *list(tavily_issues or []),
            *list(vector_issues or []),
            *list(curated.issues or []),
        ],
        debug=dbg,
    )
