from __future__ import annotations

import os
import re
from pathlib import Path
from typing import Any, Iterable, List, Literal
from urllib.parse import unquote
from urllib.parse import urlsplit

from langchain.tools import tool

try:
    from dotenv import load_dotenv  # type: ignore
except Exception:  # pragma: no cover
    load_dotenv = None  # type: ignore[assignment]

try:
    from tavily import TavilyClient  # type: ignore
except Exception:  # pragma: no cover
    TavilyClient = None  # type: ignore[misc,assignment]

try:
    from langchain_tavily import TavilySearch  # type: ignore
except Exception:  # pragma: no cover
    TavilySearch = None  # type: ignore[misc,assignment]

_tavily_client: Any | None = None
_tavily_client_key: str | None = None
_tavily_client_url: str | None = None
_root_env_loaded = False


def _domain_blacklist() -> list[str]:
    """Return a list of blacklisted domains (lowercased, without scheme/path)."""
    # Hard-coded defaults for obvious spam/NSFW clickbait domains.
    defaults = [
        "fgprtgzj.cc",
        # Common CN clickbait/NSFW/aggregator domains (non-exhaustive).
        "91porn.com",
        "pornhub.com",
        "xvideos.com",
        "xhamster.com",
        "xnxx.com",
        "fc2.com",
        "t66y.com",
        "cl.2048x3.net",
        "cl.1024x2.net",
    ]
    extra = os.getenv("RESEARCH_DOMAIN_BLACKLIST", "").strip()
    if not extra:
        return defaults
    items = [x.strip().lower() for x in extra.split(",") if x.strip()]
    # include defaults even when env var is provided
    return sorted(set(defaults + items))


def _is_blacklisted_url(url: str | None) -> bool:
    u = (url or "").strip()
    if not u:
        return False
    try:
        netloc = urlsplit(u).netloc.lower()
    except Exception:
        netloc = ""
    if not netloc:
        return False
    if netloc.startswith("www."):
        netloc = netloc[4:]
    for bad in _domain_blacklist():
        if not bad:
            continue
        # exact match or subdomain match
        if netloc == bad or netloc.endswith("." + bad) or bad in netloc:
            return True
    return False


def _normalize_result_url(url: object) -> str | None:
    """
    Normalize common broken URL encodings coming from web search results.

    Fixes:
    - whitespace/newlines around URLs
    - accidental double-percent "%%" in percent-encoded paths
    - double-encoding like "%25E6%25BC..." -> "%E6%BC..."

    Returns a cleaned URL string, or None if the URL looks malformed/unsafe.
    """
    if url is None:
        return None
    u = str(url).strip()
    if not u:
        return None
    u = re.sub(r"\s+", "", u)
    # Fix obvious double-percent encoding artifacts.
    if "%%" in u:
        u = u.replace("%%", "%")

    # Iteratively unquote only when it looks like percent-escaped percent ("%25xx") to avoid
    # over-decoding legitimate query params.
    for _ in range(2):
        if "%25" not in u.lower():
            break
        try:
            u = unquote(u)
        except Exception:
            break

    # Basic sanity: must have scheme+netloc.
    try:
        sp = urlsplit(u)
    except Exception:
        return None
    if sp.scheme not in {"http", "https"} or not sp.netloc:
        return None

    # If URL still contains invalid percent-encoding (e.g., "%ZZ"), drop it.
    try:
        for m in re.finditer(r"%(..)", u):
            hx = m.group(1)
            int(hx, 16)
    except Exception:
        return None

    # Special-case: ReadTheDocs (and similar) paths are typically UTF-8 percent-encoded.
    # If it looks like percent-encoded path but does not decode as UTF-8, treat as malformed.
    try:
        netloc = (sp.netloc or "").lower()
        if netloc.endswith("readthedocs.io") and "%" in (sp.path or ""):
            from urllib.parse import unquote_to_bytes

            unquote_to_bytes(sp.path).decode("utf-8")
    except Exception:
        return None
    return u


def _content_blacklist_terms() -> list[str]:
    """Return a list of blacklisted content terms (lowercased)."""
    defaults = [
        # NSFW / porn
        "porn",
        "成人视频",
        "成人影片",
        "色情网",
        "黄网",
        "成人视频下载",
        "无码视频",
        "无码",
        "有码",
        "国产自拍",
        "裸体",
        "裸照",
        "色情",
        "情色",
        "偷拍",
        "不雅",
        "不雅视频",
        "成人视频",
        "约炮",
        "偷情",
        # gossip/clickbait
        "吃瓜",
        "八卦",
    ]
    extra = os.getenv("RESEARCH_CONTENT_BLACKLIST", "").strip()
    if not extra:
        return defaults
    items = [x.strip().lower() for x in extra.split(",") if x.strip()]
    return sorted(set(defaults + items))


def _is_blacklisted_result(result: dict) -> bool:
    if not isinstance(result, dict):
        return False
    url = result.get("url")
    # Normalize URL early so blacklist/relevance checks see the fixed form.
    fixed = _normalize_result_url(url)
    if fixed:
        result["url"] = fixed
        url = fixed
    if _is_blacklisted_url(url):
        return True
    hay_parts: list[str] = []
    for k in ("title", "content", "snippet", "summary"):
        v = result.get(k)
        if v:
            hay_parts.append(str(v))
    hay = " ".join(hay_parts).lower()
    if not hay:
        return False
    for term in _content_blacklist_terms():
        if term and term in hay:
            return True
    # crude heuristic for obvious spammy "clickbait" pages
    if re.search(r"(最新热点|八卦趣事|不雅视频|成人视频|吃瓜网)", hay):
        return True
    return False


def _coerce_query_text(query: object) -> str:
    """
    Defensive conversion for tool inputs.
    Some tool runtimes may pass a list/other JSON-y types even if the schema says `str`.
    """
    if query is None:
        return ""
    if isinstance(query, str):
        return query
    if isinstance(query, list):
        parts = [str(x) for x in query if x is not None]
        return " ".join(parts)
    if isinstance(query, dict):
        # Common shapes: {"query": "..."} or {"text": "..."}
        for k in ("query", "text", "q"):
            v = query.get(k)
            if isinstance(v, str) and v.strip():
                return v
        return " ".join([str(v) for v in query.values() if v is not None])
    return str(query)


def _looks_blockchain_query(query: object) -> bool:
    q = _coerce_query_text(query).lower()
    if not q:
        return False
    markers = (
        "blockchain",
        "区块链",
        "公链",
        "web3",
        "trilemma",
        "不可能三角",
        "去中心化",
        "可扩展",
        "扩展性",
        "扩容",
        "安全性",
        "scalability",
        "decentralization",
        "security",
        "consensus",
        "共识",
        "finality",
        "确认",
        "pow",
        "pos",
        "dpos",
        "pbft",
        "bitcoin",
        "ethereum",
        "hyperledger",
        "fabric",
        "validator",
        "出块",
        "确认延迟",
    )
    return any(m in q for m in markers)


def _looks_trilemma_query(query: object) -> bool:
    q = _coerce_query_text(query).lower()
    if not q:
        return False
    # Explicit mention
    if "trilemma" in q or "不可能三角" in q:
        return True
    # Or mentions at least two of three dimensions
    dims = 0
    if any(x in q for x in ("去中心化", "decentralization")):
        dims += 1
    if any(x in q for x in ("安全", "安全性", "security")):
        dims += 1
    if any(x in q for x in ("可扩展", "扩展性", "扩容", "scalability")):
        dims += 1
    return dims >= 2


def _is_offtopic_pow_result(result: dict) -> bool:
    """Filter POW (prisoner of war) pages when user actually means PoW (Proof of Work)."""
    if not isinstance(result, dict):
        return False
    parts: list[str] = []
    for k in ("title", "content", "snippet", "summary", "url"):
        v = result.get(k)
        if v:
            parts.append(str(v))
    text = " ".join(parts).lower()
    if not text:
        return False
    # Strong prisoner-of-war markers.
    markers = (
        "prisoner of war",
        "pow/mia",
        "pow mia",
        "mia",
        "national park service",
        "service members",
        "pentagon",
        "defense secretary",
    )
    if any(m in text for m in markers):
        return True
    # If it matches certain known gov domains for POW history, treat as off-topic.
    try:
        netloc = urlsplit(str(result.get("url") or "")).netloc.lower()
    except Exception:
        netloc = ""
    if netloc.startswith("www."):
        netloc = netloc[4:]
    if netloc in {"nps.gov", "war.gov"}:
        return True
    return False


def _is_blockchain_relevant_result(result: dict, query: object) -> bool:
    """Topical filter to keep results within blockchain/distributed-consensus scope.

    This is intentionally strict for blockchain queries to avoid pulling in high-authority but
    irrelevant PDFs (e.g., course/exam syllabi) that happen to match generic terms or domains.
    """
    if not isinstance(result, dict):
        return False
    if not _looks_blockchain_query(query):
        return True

    def _collapse_cjk_spaces(text: str) -> str:
        # Collapse artificial spaces inserted between CJK characters (e.g., "共 识 机 制").
        s = str(text or "")
        for _ in range(8):
            ns = re.sub(r"([\u4e00-\u9fff])\s+([\u4e00-\u9fff])", r"\1\2", s)
            if ns == s:
                break
            s = ns
        return s

    def _norm(text: str) -> str:
        s = _collapse_cjk_spaces(text)
        s = re.sub(r"\s+", " ", s).strip().lower()
        return s

    parts: list[str] = []
    for k in ("title", "content", "snippet", "summary", "url"):
        v = result.get(k)
        if v:
            parts.append(str(v))
    text = _norm(" ".join(parts))
    if not text:
        return False

    def _matches_hard_negative(text_lc: str) -> bool:
        cn_terms = (
            "考试大纲",
            "教学大纲",
            "课程大纲",
            "课程安排",
            "课程表",
            "教务",
            "招生",
            "培养方案",
            "学分",
            "题库",
            "试题",
            "考试",
            # POW (prisoner of war) ambiguity
            "pow/mia",
            "pow mia",
            "prisoner of war",
            "national park service",
        )
        if any(t in text_lc for t in cn_terms):
            return True
        # Use word boundaries for English keywords to avoid false matches (e.g., "example").
        en_patterns = (
            r"\bsyllabus\b",
            r"\bcurriculum\b",
            r"\bcourse\s+outline\b",
            r"\bexam\b",
            r"\bmidterm\b",
            r"\bfinal\s+exam\b",
        )
        return any(re.search(p, text_lc) for p in en_patterns)

    if _matches_hard_negative(text):
        return False

    # Strong relevance allowlist:
    # - Primary: explicit blockchain mentions or major ecosystems.
    # - Secondary+context: consensus terms must co-occur with blockchain-ish context words.
    primary_kw = (
        "区块链",
        "blockchain",
        "比特币",
        "bitcoin",
        "以太坊",
        "ethereum",
        "cryptocurrency",
        "加密货币",
        "web3",
        "defi",
        "智能合约",
        "smart contract",
        "eip-",
        "eip ",
        "bip-",
        "bip ",
        "hyperledger",
        "fabric",
        "beacon chain",
        "solana",
        "cardano",
        "polkadot",
        "avalanche",
        "cosmos",
        "tendermint",
        "cosmwasm",
    )
    secondary_kw = (
        "共识",
        "consensus",
        "最终性",
        "finality",
        "工作量证明",
        "权益证明",
        "委托权益证明",
        "拜占庭",
        "byzantine",
        "proof of work",
        "proof-of-work",
        "proof of stake",
        "proof-of-stake",
        "delegated proof of stake",
        "validator",
        "验证者",
        "出块",
        "block time",
        "slot",
        "epoch",
        "重组",
        "reorg",
        "fork choice",
        "gas",
    )
    context_kw = (
        "区块",
        "block",
        "交易",
        "transaction",
        "链",
        "chain",
        "账本",
        "ledger",
        "节点",
        "node",
        "p2p",
        "mempool",
    )

    relevant = False
    if any(k in text for k in primary_kw):
        relevant = True
    else:
        secondary_token_patterns = (
            r"(?<![a-z0-9])pow(?![a-z0-9])",
            r"(?<![a-z0-9])pos(?![a-z0-9])",
            r"(?<![a-z0-9])dpos(?![a-z0-9])",
            r"(?<![a-z0-9])pbft(?![a-z0-9])",
            r"(?<![a-z0-9])bft(?![a-z0-9])",
        )
        secondary_hit = any(k in text for k in secondary_kw) or any(
            re.search(p, text) for p in secondary_token_patterns
        )
        if secondary_hit and any(k in text for k in context_kw):
            relevant = True
    if not relevant:
        return False

    # For "trilemma"-style questions, further require that the page actually discusses
    # at least one of the three dimensions, to avoid generic/irrelevant PDFs being pulled in.
    if _looks_trilemma_query(query):
        tri_kw = (
            "trilemma",
            "不可能三角",
            "decentralization",
            "去中心化",
            "security",
            "安全",
            "安全性",
            "scalability",
            "可扩展",
            "扩展性",
            "扩容",
            "throughput",
            "tps",
            "finality",
            "确认",
            "latency",
            "延迟",
        )
        if not any(k in text for k in tri_kw):
            return False
    return True


def _load_root_env() -> None:
    """Load `<repo>/.env` once so TAVILY_* settings are available via os.getenv."""
    global _root_env_loaded
    if _root_env_loaded:
        return
    _root_env_loaded = True
    if load_dotenv is None:
        return

    here = Path(__file__).resolve()
    for parent in (here.parent, *here.parents):
        candidate = parent / ".env"
        if candidate.is_file():
            load_dotenv(dotenv_path=candidate, override=False)
            return


def _get_tavily_client(api_key: str, api_url: str | None) -> Any | None:
    """Return a cached Tavily client when the `tavily` package is available."""
    global _tavily_client, _tavily_client_key, _tavily_client_url
    if TavilyClient is None:
        return None
    if (
        _tavily_client is None
        or _tavily_client_key != api_key
        or _tavily_client_url != api_url
    ):
        try:
            _tavily_client = TavilyClient(api_key=api_key, api_url=api_url)
        except TypeError:
            try:
                _tavily_client = TavilyClient(api_key=api_key, base_url=api_url)
            except TypeError:
                _tavily_client = TavilyClient(api_key=api_key)
        _tavily_client_key = api_key
        _tavily_client_url = api_url
    return _tavily_client


def _source_tier(url: str | None, title: str | None = None) -> int:
    """Lower is better: paper/spec > report/whitepaper > blog/forum."""
    u = (url or "").lower()
    t = (title or "").lower()
    try:
        domain = urlsplit(u).netloc.lower()
    except Exception:
        domain = u.split("/")[2] if u.startswith(("http://", "https://")) and "/" in u else u
    if domain.startswith("www."):
        domain = domain[4:]

    # Official/spec-oriented blockchain sources (treat as top-tier even if path includes "/blog/").
    official_domains = (
        "ethereum.org",
        "ethereum.foundation",
        "ethereumfoundation.org",
        "eips.ethereum.org",
        "bitcoin.org",
        "developer.bitcoin.org",
    )
    if any(domain == d or domain.endswith("." + d) for d in official_domains):
        return 1

    # Content farms / consumer portals that frequently surface irrelevant or low-quality summaries.
    low_quality_domains = (
        "yxlady.com",
        "ebiotrade.com",
        "podtail.com",
    )
    if any(domain == d or domain.endswith("." + d) for d in low_quality_domains):
        return 3

    if domain.endswith("gate.com") and any(p in u for p in ("/learn", "/zh/learn", "glossary")):
        return 3

    blog_forum_domains = (
        "binance.com",
        "cloud.tencent.com",
        "csdn.net",
        "cnblogs.com",
        "dev.to",
        "icourse.club",
        "juejin.cn",
        "medium.com",
        "osl.com",
        "substack.com",
        "scribd.com",
        "reddit.com",
        "stackoverflow.com",
        "stackexchange.com",
        "quora.com",
        "zhihu.com",
        "segmentfault.com",
        "blogspot.com",
        "wordpress.com",
    )
    if any(d in domain for d in blog_forum_domains) or "forum" in domain:
        return 3
    if any(k in u for k in ("/forum", "/thread", "/posts", "/post/")):
        return 3
    if any(k in u for k in ("/square/", "/developer/article/")):
        return 3
    if any(k in t for k in ("blog", "论坛", "帖子", "社区")):
        return 3

    if u.endswith(".pdf") and any(
        k in t
        for k in (
            "paper",
            "proceedings",
            "conference",
            "journal",
            "arxiv",
            "technical specification",
            "specification",
            "standard",
            "rfc",
            "whitepaper",
            "white paper",
        )
    ):
        return 1

    paper_spec_domains = (
        "arxiv.org",
        "eprint.iacr.org",
        "dl.acm.org",
        "acm.org",
        "ieee.org",
        "springer.com",
        "nature.com",
        "science.org",
        "usenix.org",
        "openreview.net",
        "ssrn.com",
        "doi.org",
        "ietf.org",
        "rfc-editor.org",
        "w3.org",
        "nist.gov",
        "github.com",
        ".edu",
        ".gov",
    )
    paper_spec_markers = (
        "arxiv",
        "doi",
        "rfc",
        "spec",
        "specification",
        "standard",
        "docs.",
        "/docs/",
        "documentation",
        "developer.",
        "eip-",
        "bip-",
        "eips.ethereum.org",
        "bitcoin/bips",
        "/eips/",
        "/bips/",
        "/spec",
        "/standards",
    )
    if any(d in domain for d in paper_spec_domains) or any(m in u for m in paper_spec_markers):
        if any(k in t for k in ("blog", "论坛", "帖子")):
            return 3
        return 1

    report_markers = ("whitepaper", "white paper", "report", "研究报告", "白皮书")
    if any(m in u for m in report_markers) or any(m in t for m in report_markers):
        return 2

    # Default unknown: treat as mid-tier rather than pushing to blog.
    return 2


def source_tier(url: str | None, title: str | None = None) -> int:
    """Public wrapper for URL source tiering."""
    return _source_tier(url, title)


def _rerank_results(results: list[dict]) -> list[dict]:
    indexed: list[tuple[int, int, dict]] = []
    for idx, r in enumerate(results):
        if not isinstance(r, dict):
            continue
        # Normalize URL before all downstream filters; drop malformed URLs.
        fixed = _normalize_result_url(r.get("url"))
        if fixed:
            r["url"] = fixed
        else:
            # If the result has no usable URL, it is not suitable as verifiable evidence.
            r["url"] = None
        if _is_blacklisted_result(r):
            continue
        tier = _source_tier(r.get("url"), r.get("title"))
        indexed.append((tier, idx, r))
    indexed.sort(key=lambda x: (x[0], x[1]))
    return [r for _, __, r in indexed]


def _internet_search(
    query: str,
    max_results: int = 5,
    topic: Literal["general", "news", "finance"] = "general",
    include_raw_content: bool = False,
) -> dict:
    """Run an internet search via Tavily (preferred) or LangChain fallback."""
    _load_root_env()
    api_key = os.getenv("TAVILY_API_KEY", "").strip()
    if not api_key:
        return {"error": "搜索失败: 未配置环境变量 TAVILY_API_KEY"}
    api_url = os.getenv("TAVILY_API_URL", "").strip() or None

    client = _get_tavily_client(api_key, api_url)
    if client is not None:
        try:
            result = client.search(
                query,
                max_results=max_results,
                include_raw_content=include_raw_content,
                topic=topic,
            )
            if isinstance(result, dict) and isinstance(result.get("results"), list):
                raw_results = [r for r in result["results"] if isinstance(r, dict)]
                # Drop obvious POW(prisoner-of-war) pages when query is about PoW(blockchain).
                raw_results = [r for r in raw_results if not _is_offtopic_pow_result(r)]
                # Keep results within blockchain/distributed-consensus scope.
                raw_results = [r for r in raw_results if _is_blockchain_relevant_result(r, query)]
                result["results"] = _rerank_results(raw_results)
            return result
        except TypeError:
            # Back-compat for older client signatures.
            try:
                result = client.search(query, max_results=max_results)
                if isinstance(result, dict) and isinstance(result.get("results"), list):
                    raw_results = [r for r in result["results"] if isinstance(r, dict)]
                    raw_results = [r for r in raw_results if not _is_offtopic_pow_result(r)]
                    raw_results = [r for r in raw_results if _is_blockchain_relevant_result(r, query)]
                    result["results"] = _rerank_results(raw_results)
                return result
            except Exception as e:
                return {"error": f"搜索失败: {str(e)}"}
        except Exception as e:
            return {"error": f"搜索失败: {str(e)}"}

    if TavilySearch is None:
        return {"error": "搜索失败: 未安装 tavily 或 langchain_tavily 依赖"}

    # Fallback: use LangChain Tavily integration if available.
    try:
        try:
            search = TavilySearch(
                max_results=max_results,
                tavily_api_key=api_key,
                tavily_api_url=api_url,
                include_raw_content=include_raw_content,
                topic=topic,
            )
        except TypeError:
            try:
                search = TavilySearch(
                    max_results=max_results, tavily_api_key=api_key, api_url=api_url
                )
            except TypeError:
                search = TavilySearch(max_results=max_results, tavily_api_key=api_key)

        results = search.invoke({"query": query})
        if isinstance(results, dict):
            if isinstance(results.get("results"), list):
                results["results"] = _rerank_results(
                    [
                        r
                        for r in results["results"]
                        if isinstance(r, dict)
                        and not _is_offtopic_pow_result(r)
                        and _is_blockchain_relevant_result(r, query)
                    ]
                )
            return results
        if isinstance(results, list):
            filtered = [
                r
                for r in results
                if isinstance(r, dict)
                and not _is_offtopic_pow_result(r)
                and _is_blockchain_relevant_result(r, query)
            ]
            return {"results": _rerank_results(filtered)}
        return {"results": []}
    except Exception as e:
        return {"error": f"搜索失败: {str(e)}"}


@tool("ask_user_questions", parse_docstring=True)
def ask_user_questions(questions: Iterable[str]) -> List[str]:
    """Ask the user a list of clarification questions and return their answers.

    Use this tool during Problem Definition when clarification is required and the
    user must respond (e.g., Yes/No or multiple-choice). The model should only call
    this tool if it has already decided that clarification is necessary.

    Args:
        questions: A list of question strings to ask the user in order.

    Returns:
        A list of user answers in the same order as the questions.
    """
    answers: List[str] = []
    for question in questions:
        answers.append(input(f"{question}\n").strip())
    return answers


@tool("internet_search", parse_docstring=True)
def internet_search(
    query: str,
    max_results: int = 5,
    topic: Literal["general", "news", "finance"] = "general",
    include_raw_content: bool = False,
) -> dict:
    """运行网络搜索。

    这是一个用于网络搜索的工具函数，优先使用 Tavily 官方客户端（如可用），
    否则回退到 LangChain 的 Tavily 集成。

    Args:
        query: 搜索查询字符串，例如 "LangGraph tutorial"
        max_results: 最大返回结果数量，默认为 5
        topic: 搜索主题类型，可选 "general"、"news" 或 "finance"
        include_raw_content: 是否包含原始内容，默认为 False

    Returns:
        搜索结果字典，包含标题、URL、摘要等信息（失败时包含 error 字段）
    """
    return _internet_search(
        query=query,
        max_results=max_results,
        topic=topic,
        include_raw_content=include_raw_content,
    )
