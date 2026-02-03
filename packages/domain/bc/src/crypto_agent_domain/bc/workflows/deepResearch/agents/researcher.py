import re
import json
import sys
import contextlib
import time
from difflib import SequenceMatcher
from typing import List, Dict, Optional, Any
from urllib.parse import urlsplit, urlunsplit

from langchain_core.messages import HumanMessage


from dotenv import load_dotenv
load_dotenv(override=True)


# Use the shared Qwen client from infra to avoid requiring langchain_litellm at runtime.
from crypto_agent_infra.llm.completion.qwen import qwen3_max

client = qwen3_max

# prompts and tools
from ..prompts import PROBLEM_DEFINITION_PROMPT, HYPOTHESIS_PROMPT, EXPLORATION_PROMPT
from ..tools import ask_user_questions, internet_search, source_tier
from ..memory import HypothesisRecord, EvidenceRecord

# whether to stream evidence output to stdout
STREAM_EVIDENCE_OUTPUT = False


@contextlib.contextmanager
def llm_concurrency_limit():
    """Best-effort concurrency gate (no-op by default)."""
    yield


def _stream_print(text: str = "", end: str = "\n") -> None:
    try:
        sys.stdout.write(f"{text}{end}")
        sys.stdout.flush()
    except Exception:
        pass

def _build_safe_prompt(prompt: str) -> str:
    return (
        "请以中立、客观、学术化的方式完成任务，避免涉及敏感或高风险表述。"
        "仅基于公开、非敏感的信息做总结与假设，不涉及个人或组织的指控性内容。\n\n"
        + prompt
    )

from ..state import ResearchState


def _safe_chat(
    prompt: str,
    chat_client: Any | None = None,
    stream_output: bool = True,
) -> str:
    """Use non-streaming completions to produce a single user-friendly text output.

    Streaming is intentionally disabled to avoid raw JSON fragments appearing in stdout.
    """
    active_client = chat_client or client

    def _is_transient_network_error(exc: Exception) -> bool:
        name = exc.__class__.__name__
        msg = str(exc).lower()
        if name in {"APIConnectionError", "RemoteProtocolError", "ReadError", "ConnectError"}:
            return True
        if "incomplete chunked read" in msg:
            return True
        if "peer closed connection" in msg:
            return True
        if "connection reset" in msg:
            return True
        return False

    def _non_streaming_client():
        try:
            if hasattr(active_client, "bind"):
                return active_client.bind(streaming=False)
        except Exception:
            pass
        return active_client

    def _request(text: str) -> str:
        with llm_concurrency_limit():
            msg = HumanMessage(content=text)
            if stream_output:
                chunks: List[str] = []
                for chunk in active_client._stream([msg]):
                    try:
                        part = getattr(chunk.message, "content", "")
                    except Exception:
                        part = ""
                    if part:
                        sys.stdout.write(part)
                        sys.stdout.flush()
                        chunks.append(part)
                sys.stdout.write("\n")
                sys.stdout.flush()
                return "".join(chunks)
            resp = _non_streaming_client().invoke([msg])
            return getattr(resp, "content", str(resp))

    safe_prompt_used = False
    for attempt in range(3):
        try:
            return _request(prompt)
        except Exception as exc:
            message = str(exc)
            if "1301" in message and not safe_prompt_used:
                prompt = _build_safe_prompt(prompt)
                safe_prompt_used = True
                continue
            if _is_transient_network_error(exc) and attempt < 2:
                stream_output = False
                time.sleep(0.4 * (2**attempt))
                continue
            raise


def _parse_hypotheses(text: str) -> List[str]:
    lines = []
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        line = re.sub(r"^[-\d\.\)\s]+", "", line)
        lines.append(line)
    return lines


def _normalize_for_dedupe(text: str) -> str:
    s = (text or "").lower().strip()
    s = re.sub(r"\s+", " ", s)
    s = re.sub(r"[，。！？、:：;；（）()“”\"'`]", "", s)
    return s


def _is_near_duplicate(text: str, existing_texts: List[str], threshold: float = 0.88) -> bool:
    a = _normalize_for_dedupe(text)
    if not a:
        return True
    for ex in existing_texts:
        b = _normalize_for_dedupe(ex)
        if not b:
            continue
        if a == b:
            return True
        if SequenceMatcher(None, a, b).ratio() >= threshold:
            return True
    return False


def _normalize_url_for_match(url: str) -> str:
    """Normalize URL for allowlist matching (drop fragment, strip trailing slash)."""
    try:
        u = url.strip()
        parts = urlsplit(u)
        parts = parts._replace(fragment="")
        normalized = urlunsplit(parts).rstrip("/")
        return normalized
    except Exception:
        return (url or "").strip().rstrip("/")


def _extract_arxiv_id(url: str) -> Optional[str]:
    try:
        u = _normalize_url_for_match(url)
        parts = urlsplit(u)
        if "arxiv.org" not in (parts.netloc or "").lower():
            return None
        m = re.search(r"/(?:abs|pdf)/([0-9]{4}\\.[0-9]{4,5})(?:v\\d+)?", parts.path)
        if not m:
            return None
        return m.group(1)
    except Exception:
        return None


def _extract_doi(url: str) -> Optional[str]:
    try:
        u = _normalize_url_for_match(url)
        parts = urlsplit(u)
        netloc = (parts.netloc or "").lower()
        if "doi.org" in netloc:
            doi = parts.path.lstrip("/")
            return doi.lower() or None
        # Many publishers embed DOI in path/query (best-effort).
        m = re.search(r"10\\.\\d{4,9}/[-._;()/:A-Z0-9]+", u, re.I)
        if m:
            return m.group(0).lower()
        return None
    except Exception:
        return None


def _url_allowlist_keys(url: str) -> set[str]:
    """Generate canonical keys for allowlist matching.

    Strategy: keep strict coupling to retrieved sources, but allow common URL variants:
    - drop fragments
    - drop query params (tracking, redirects)
    - arXiv abs/pdf equivalence via arXiv id
    - DOI equivalence via DOI token
    """
    keys: set[str] = set()
    u = _normalize_url_for_match(url)
    if not u:
        return keys
    keys.add(u)
    try:
        parts = urlsplit(u)
        # drop query
        keys.add(urlunsplit(parts._replace(query="")))
        # host/path only
        host = (parts.netloc or "").lower()
        if host.startswith("www."):
            host = host[4:]
        keys.add(f"{host}{parts.path}".rstrip("/"))
    except Exception:
        pass
    arxiv_id = _extract_arxiv_id(u)
    if arxiv_id:
        keys.add(f"arxiv:{arxiv_id}")
    doi = _extract_doi(u)
    if doi:
        keys.add(f"doi:{doi}")
    return keys


def _is_url_allowed(candidate_url: str, allowed_keys: set[str]) -> bool:
    """Relaxed allowlist check based on canonical key intersection."""
    if not allowed_keys:
        return True
    cand_keys = _url_allowlist_keys(candidate_url)
    return bool(cand_keys & allowed_keys)


def _parse_evidence_json(text: str) -> List[dict]:
    """
    Try to parse strict JSON first. If that fails, map textual numbered/bullet evidence
    into structured dicts with keys: content, source, url, year, kind.
    """
    # try JSON first
    try:
        cleaned = text.strip()
        cleaned = re.sub(r"```\w*\n", "", cleaned)
        cleaned = re.sub(r"```", "", cleaned)
        cleaned = cleaned.strip()
        # 优先尝试提取顶层 JSON 数组
        arr_match = None
        if cleaned.startswith("["):
            arr_match = re.search(r"\[[\s\S]*\]", cleaned)
        else:
            arr_match = re.search(r"\[[\s\S]*\]", cleaned)
        if arr_match:
            arr_text = arr_match.group(0)
            data = json.loads(arr_text)
            if isinstance(data, list):
                return data

        # 再尝试提取顶层 JSON 对象并读取其中的 evidence 字段
        obj_match = None
        if cleaned.startswith("{"):
            obj_match = re.search(r"\{[\s\S]*\}", cleaned)
        else:
            obj_match = re.search(r"\{[\s\S]*\}", cleaned)
        if obj_match:
            obj_text = obj_match.group(0)
            data = json.loads(obj_text)
            evidence = data.get("evidence", [])
            if isinstance(evidence, list):
                return evidence
    except Exception:
        pass

    # fallback: parse plain text lists into evidence items
    items: List[dict] = []
    try:
        lines = [ln.rstrip() for ln in text.splitlines()]
        buf: List[str] = []
        blocks: List[str] = []
        for line in lines:
            # detect numbered or bullet starts
            if re.match(r"^\s*[-\*\u2022]\s+", line) or re.match(r"^\s*\d+\s*[\.\)\uFF0E]\s*", line):
                if buf:
                    blocks.append("\n".join(buf).strip())
                    buf = []
                # remove leading marker
                line2 = re.sub(r"^\s*[-\*\u2022]\s+", "", line)
                line2 = re.sub(r"^\s*\d+\s*[\.\)\uFF0E]\s*", "", line2)
                buf.append(line2)
            else:
                if line.strip() == "" and buf:
                    blocks.append("\n".join(buf).strip())
                    buf = []
                else:
                    buf.append(line)
        if buf:
            blocks.append("\n".join(buf).strip())

        url_re = re.compile(r"https?://\S+")
        year_re = re.compile(r"\b(19|20)\d{2}\b")

        for blk in blocks:
            content = blk
            source = None
            url = None
            year = None
            kind = None

            # attempt to extract URL
            m = url_re.search(blk)
            if m:
                url = m.group(0)

            # attempt to extract year
            my = year_re.search(blk)
            if my:
                try:
                    year = int(my.group(0))
                except Exception:
                    year = None

            # extract source if line contains '来源' or 'Source:'
            msrc = re.search(r"来源[:：]\s*([^\n]+)", blk)
            if not msrc:
                msrc = re.search(r"Source[:：]\s*([^\n]+)", blk)
            if msrc:
                source = msrc.group(1).strip()

            # guess kind from keywords
            klower = blk.lower()
            if "paper" in klower or "论文" in blk:
                kind = "paper"
            elif "report" in klower or "报告" in blk:
                kind = "report"
            elif "case" in klower or "案例" in blk:
                kind = "case"
            elif "benchmark" in klower or "基准" in blk:
                kind = "benchmark"
            else:
                kind = "other"

            # remove explicit meta lines from content
            content = re.sub(r"来源[:：][^\n]+", "", content)
            content = re.sub(r"Source[:：][^\n]+", "", content)
            content = re.sub(r"https?://\S+", "", content)
            content = re.sub(r"\b(19|20)\d{2}\b", "", content)
            content = re.sub(r"\s+", " ", content).strip()

            if content:
                items.append({
                    "content": content,
                    "source": source,
                    "url": url,
                    "year": year,
                    "kind": kind,
                })
    except Exception:
        return []

    return items


def _sanitize_snippet(text: str, max_len: int = 120) -> str:
    """Remove markdown markers and common metadata labels, collapse whitespace, and trim."""
    if not text:
        return ""
    s = text
    # remove markdown bold/italic/underline markers
    s = re.sub(r"\*\*(.*?)\*\*", r"\1", s)
    s = re.sub(r"\*(.*?)\*", r"\1", s)
    s = re.sub(r"__(.*?)__", r"\1", s)
    s = re.sub(r"_(.*?)_", r"\1", s)
    # remove common metadata labels like '来源：', '研究对象：', '指标：' etc.
    s = re.sub(r"(?:\*{0,2})\s*(?:来源|Source|研究对象|指标/维度|指标|维度|年份|类型)\s*(?:\*{0,2})\s*[:：]\s*", "", s, flags=re.I)
    # remove any remaining markdown link formatting [text](url) -> text
    s = re.sub(r"\[([^\]]+)\]\([^\)]+\)", r"\1", s)
    # remove inline URLs
    s = re.sub(r"https?://\S+", "", s)
    # collapse whitespace
    s = re.sub(r"\s+", " ", s).strip()
    if len(s) > max_len:
        return s[: max_len - 3].rstrip() + "..."
    return s


def _clean_text(value: Optional[str]) -> Optional[str]:
    if value is None:
        return None
    cleaned = re.sub(r"\s+", " ", str(value)).strip()
    return cleaned or None


_EVIDENCE_DROP_LINE_RE = re.compile(
    r"(?i)(?:"
    r"powered\s+by|all\s+rights\s+reserved|copyright|©|"
    r"免责声明|隐私|关于我们|联系我们|加入我们|广告|赞助|"
    r"icp\s*备|备案|"
    r"登录|注册|"
    r"上一篇|下一篇|相关阅读|相关文章|标签|目录|参考文献"
    r")"
)


def _truncate_evidence_excerpt(text: str, max_chars: int) -> str:
    if len(text) <= max_chars:
        return text
    candidates = []
    for ch in ("。", "！", "？", "；", ".", "!", "?", ";"):
        idx = text.rfind(ch, 0, max_chars)
        if idx != -1:
            candidates.append(idx + 1)
    # Prefer cutting at a sentence boundary if it doesn't chop off too early.
    cut = max(candidates) if candidates else -1
    if cut >= int(max_chars * 0.65):
        return text[:cut].rstrip()
    return text[: max_chars - 1].rstrip() + "…"


def _clean_evidence_excerpt(value: Optional[str], *, max_chars: int = 420) -> Optional[str]:
    """
    Evidence excerpts often contain whole paragraphs, boilerplate footers, and blog theme banners.
    Keep only a short, readable excerpt to reduce noise and output bloat.
    """
    if value is None:
        return None
    s = str(value).replace("\u00a0", " ").strip()
    if not s:
        return None

    # Drop simple HTML tags if present (best-effort).
    s = re.sub(r"<[^>]+>", " ", s)

    # Filter boilerplate-ish lines, then collapse.
    kept: List[str] = []
    for line in s.splitlines():
        line = line.strip()
        if not line:
            continue
        if re.match(r"^[-=_]{3,}$", line):
            continue
        if re.match(r"^#{1,6}\s*(?:总结|目录|参考|相关阅读|相关文章|版权|免责声明|关于|联系)\b", line):
            continue
        if _EVIDENCE_DROP_LINE_RE.search(line):
            continue
        kept.append(line)
    if kept:
        s = " ".join(kept)

    # Remove some common inline boilerplate tails.
    s = re.sub(r"(?i)\bpowered\s+by\b.*$", "", s).strip()
    s = re.sub(r"(?i)\bcopyright\b.*$", "", s).strip()
    s = re.sub(r"©\s*\d{4}[\s\-–—]*\d{0,4}.*$", "", s).strip()

    # Normalize whitespace and repeated punctuation.
    s = re.sub(r"\s+", " ", s).strip()
    s = re.sub(r"([。！？；.!?;])\\1{2,}", r"\1\1", s)
    if not s:
        return None
    if len(s) > max_chars:
        s = _truncate_evidence_excerpt(s, max_chars=max_chars)
    return s or None


def _normalize_evidence_item(item: dict) -> dict:
    content = _clean_evidence_excerpt(item.get("content"), max_chars=420)
    content = _clean_text(content)  # collapse whitespace once more (defensive)
    source = _clean_text(item.get("source"))
    url = _clean_text(item.get("url"))
    year = item.get("year")
    kind = item.get("kind")
    normalized_kind = kind if isinstance(kind, str) else None
    if normalized_kind not in {"paper", "report", "case", "benchmark", "spec", "other"}:
        normalized_kind = "other"

    tier = source_tier(url, None) if url else 2
    # heuristic kind correction based on URL
    if url:
        u = url.lower()
        if any(x in u for x in ("arxiv.org", "eprint.iacr.org", "doi.org", "dl.acm.org", "ieee.org", "springer.com")):
            normalized_kind = "paper"
        if any(x in u for x in ("github.com", "developer.bitcoin.org", "ethereum.org/en/developers/docs", "rfc-editor.org", "ietf.org")):
            normalized_kind = "spec"
        if "whitepaper" in u or "white-paper" in u:
            normalized_kind = "report"
        if tier >= 3:
            normalized_kind = "other"

    # 简单质量评分：用于 verifier 的规则化判断
    # 规则（按经验设定，可调整）：
    #  - 有 URL: +2
    #  - 有明确 source: +1
    #  - 重要类型 (paper/report/spec/benchmark/case): +1
    #  - 年份较新 (>=2018): +1
    score = 0
    if url:
        score += 2
    if source:
        score += 1
    if normalized_kind in {"paper", "report", "spec", "benchmark", "case"}:
        score += 1
    try:
        if isinstance(year, int) and year >= 2018:
            score += 1
    except Exception:
        pass
    # incorporate source quality tier
    if tier <= 1:
        score += 1
    elif tier >= 3:
        score = min(score, 1)
    # cap score to a small integer
    if score < 0:
        score = 0
    if score > 5:
        score = 5
    # If the item has a verifiable URL from a decent source, ensure it contributes minimally
    # so verifier can avoid auto-FAIL on empty/zero-score runs.
    if url and tier <= 2 and score == 0:
        score = 1

    return {
        "content": content,
        "source": source if isinstance(source, str) else None,
        "url": url if isinstance(url, str) else None,
        "year": year if isinstance(year, int) else None,
        "kind": normalized_kind,
        "verified": None,
        "score": score,
        "source_tier": tier,
    }


def _extract_clarification_questions(text: str) -> List[str]:
    if "【Clarification Needed】" not in text:
        return []
    lines = []
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        if line.startswith("- "):
            lines.append(line[2:].strip())
    return lines


def _extract_tool_questions(text: str) -> List[str]:
    try:
        cleaned = text.strip()
        cleaned = re.sub(r"```\w*\n", "", cleaned)
        cleaned = re.sub(r"```", "", cleaned)
        cleaned = cleaned.strip()
        data = json.loads(cleaned)
        if isinstance(data, dict) and data.get("tool") == "ask_user_questions":
            questions = data.get("questions", [])
            if isinstance(questions, list):
                return [str(q).strip() for q in questions if str(q).strip()]
    except Exception:
        return []
    return []


def run_problem_definition(state: ResearchState) -> ResearchState:
    """
    Phase 0: Problem Definition

    行为：
    - 基于 state.task 生成 Research Context
    - 写入 state.problem_definition
    - 标记 state.problem_definition_frozen
    """
    context_lines: List[str] = ["研究问题：" + state.task]
    for _ in range(3):
        raw_text = _safe_chat(
            PROBLEM_DEFINITION_PROMPT + "\n\n" + "\n".join(context_lines),
            stream_output=True,
        )
        questions = _extract_tool_questions(raw_text) or _extract_clarification_questions(raw_text)
        if not questions:
            state.problem_definition = raw_text
            # Treat as frozen once we stop asking for clarifications.
            # Some models may omit the explicit marker, so also detect expected section headings.
            state.problem_definition_frozen = bool(
                "[Research Context Frozen]" in raw_text
                or "【Research Context Frozen】" in raw_text
                or "【研究范围】" in raw_text
                or "【评价维度】" in raw_text
                or "【成功标准】" in raw_text
            )
            state.notes.append("problem_definition_generated")
            return state

        raw_answers = ask_user_questions.invoke({"questions": list(questions)})
        answers = [f"- Q: {q}\n  A: {a}" for q, a in zip(questions, raw_answers)]
        context_lines.append("澄清信息：")
        context_lines.extend(answers)

    state.problem_definition = raw_text
    state.problem_definition_frozen = bool(
        "[Research Context Frozen]" in raw_text
        or "【Research Context Frozen】" in raw_text
        or "【研究范围】" in raw_text
        or "【评价维度】" in raw_text
        or "【成功标准】" in raw_text
    )
    state.notes.append("problem_definition_generated")
    # 流式输出友好摘要（如在终端运行时）
    try:
        _stream_print("\n[Problem Definition]")
        _stream_print(state.problem_definition or "(none)")
        _stream_print(f"frozen={bool(state.problem_definition_frozen)}")
    except Exception:
        pass
    return state


def run_hypothesis(state: ResearchState) -> ResearchState:
    """
    Hypothesis 阶段（state-in / state-out）

    行为：
    - 基于 state.task 生成假设
    - 写入 state.hypotheses
    - 初始化 hypothesis_status
    """
    if not getattr(state, "problem_definition", None):
        state = run_problem_definition(state)

    hypothesis_task = state.task
    if getattr(state, "problem_definition_frozen", False):
        hypothesis_task = state.problem_definition or state.task


    is_revision = (
        getattr(state, "decision", None) == "CONTINUE"
        and getattr(state, "reflection_focus", None) == "HYPOTHESIS"
    )
    is_fail_regen = (
        is_revision
        and str(getattr(state, "verification_verdict", "")).upper() == "FAIL"
        and bool(getattr(state, "current_hypothesis_id", None))
    )
    extra = ""
    if is_revision:
        # Provide minimal context so the model revises/extends instead of duplicating.
        try:
            verdicts = {v.get("hypothesis_id"): v.get("verdict") for v in (state.verifications or [])}
        except Exception:
            verdicts = {}
        summary_lines: List[str] = []
        for h in state.hypotheses or []:
            hid = h.get("id")
            if not hid:
                continue
            st = (state.hypothesis_status or {}).get(hid)
            vd = verdicts.get(hid)
            summary_lines.append(
                f"- {hid}: status={st or 'unknown'} verdict={vd or 'unknown'} content={h.get('content','')}"
            )

        # Some workflows previously hard-coded PoW/PoS/DPoS/PBFT coverage for a specific task.
        # Make this conditional on the current task actually mentioning those mechanisms.
        task_text = (hypothesis_task or "").lower()
        needs_consensus_coverage = any(
            k in task_text
            for k in (
                "pow",
                "pos",
                "dpos",
                "pbft",
                "proof of work",
                "proof of stake",
                "delegated proof of stake",
                "区块链共识",
                "共识机制",
                "确认延迟",
            )
        )
        coverage_hint = (
            "尽量覆盖研究问题中提到的关键对象/机制，并明确核心指标的口径与对比条件。\n"
            if not needs_consensus_coverage
            else "尽量覆盖研究问题中提到的四类机制（PoW/PoS/DPoS/PBFT），且明确“确认”的语义（初次包含/最终性）。\n"
        )
        extra = (
            "\n\n【迭代要求】\n"
            "你正在进行假设迭代（reflection_focus=HYPOTHESIS）。\n"
            "请优先针对 FAIL/UNCERTAIN 的假设提出“修订版或替代版”假设，并避免与已存在假设重复。\n"
            + coverage_hint
            + f"反思原因：{getattr(state, 'reflection_reason', None) or ''}\n"
            + "现有假设摘要：\n"
            + "\n".join(summary_lines)
        )

    raw_text = _safe_chat(
        HYPOTHESIS_PROMPT
        + "\n\n研究问题："
        + hypothesis_task
        + (
            (
                "\n\n【强制要求（FAIL 迭代）】\n"
                "你必须只输出 1 条假设（编号 1. 开头）。\n"
                "该假设必须是对当前 FAIL 假设的“替代版/修订版”，并保持可证伪、可验证。\n"
                "要求：明确“确认延迟”的语义（初次包含/最终性），明确对比对象与条件范围，避免过强的普适断言。\n"
            )
            if is_fail_regen
            else ""
        )
        + extra,
        stream_output=False,
    )
    lines = _parse_hypotheses(raw_text)

    # Ensure structures exist
    existing: List[HypothesisRecord] = state.hypotheses or []
    state.hypotheses = existing
    state.hypothesis_status = getattr(state, "hypothesis_status", {}) or state.hypothesis_status

    def _clear_failed_hypothesis_artifacts(hypothesis_id: str) -> None:
        # Clear evidence and any cached expectations/gaps for this hypothesis.
        state.evidence[hypothesis_id] = []
        try:
            state.expected_evidence.pop(hypothesis_id, None)
        except Exception:
            pass
        try:
            state.evidence_gaps.pop(hypothesis_id, None)
        except Exception:
            pass
        # Clear critiques and verification records bound to this hypothesis.
        try:
            state.critiques = [
                c for c in (state.critiques or []) if c.get("hypothesis_id") != hypothesis_id
            ]
        except Exception:
            pass
        try:
            state.verifications = [
                v for v in (state.verifications or []) if v.get("hypothesis_id") != hypothesis_id
            ]
        except Exception:
            pass
        # Reset current verdict since the hypothesis content is being replaced.
        if getattr(state, "current_hypothesis_id", None) == hypothesis_id:
            state.verification_verdict = None

    # If the last verdict was FAIL, regenerate a replacement hypothesis in-place,
    # reusing the same hypothesis id and list slot.
    if is_fail_regen:
        hid = str(state.current_hypothesis_id)
        idx = None
        try:
            idx = next((i for i, h in enumerate(existing) if h.get("id") == hid), None)
        except Exception:
            idx = None

        # Pick the first parsed hypothesis line as the replacement (prompt enforces 1 item).
        replacement = ""
        for t in lines:
            if t and t.strip():
                replacement = t.strip()
                break

        if not replacement:
            # Last-resort fallback: minimally tighten the original hypothesis.
            try:
                old = next((h.get("content", "") for h in existing if h.get("id") == hid), "")
            except Exception:
                old = ""
            replacement = (old or "假设：在限定条件下，不同共识机制的交易确认延迟存在可测差异。").strip()

        if isinstance(idx, int):
            existing[idx]["content"] = replacement
            existing[idx]["status"] = "active"
            state.hypothesis_status[hid] = "proposed"
            state.evidence.setdefault(hid, [])
            _clear_failed_hypothesis_artifacts(hid)
            state.phase = "hypothesis"
            state.notes.append(f"hypothesis_replaced_in_place:{hid}")
            try:
                _stream_print("\n[Hypotheses]")
                _stream_print(f"[{hid}] {replacement}")
            except Exception:
                pass
            state.current_hypothesis_index = idx
            state.current_hypothesis_id = hid
            return state

    # determine max numeric id so new ids increment
    max_n = 0
    for h in existing:
        hid = h.get("id", "")
        m = re.search(r"(\d+)$", str(hid))
        if m:
            try:
                n = int(m.group(1))
                if n > max_n:
                    max_n = n
            except Exception:
                pass

    # Process parsed hypotheses: append new non-duplicate hypotheses
    existing_texts = [h.get("content", "") or "" for h in existing]
    added_ids: List[str] = []
    for text in lines:
        if not text or not text.strip():
            continue
        # near-duplicate, skip
        if _is_near_duplicate(text, existing_texts):
            continue

        # otherwise append as new hypothesis with incremented ID
        max_n += 1
        new_id = f"H{max_n}"
        new_rec: HypothesisRecord = {"id": new_id, "content": text, "status": "active"}
        state.hypotheses.append(new_rec)
        state.hypothesis_status[new_id] = "proposed"
        state.evidence.setdefault(new_id, [])
        existing_texts.append(text)
        added_ids.append(new_id)

    state.phase = "hypothesis"
    state.notes.append("generated_hypotheses")
    # 输出生成的假设摘要（保留已存在的 verified）
    try:
        _stream_print("\n[Hypotheses]")
        for h in state.hypotheses:
            _stream_print(f"[{h.get('id')}] {h.get('content')}")
    except Exception:
        pass

    # Prefer exploring newly added hypotheses after hypothesis-iteration
    if added_ids:
        try:
            first_new = added_ids[0]
            idx = next((i for i, h in enumerate(state.hypotheses) if h.get("id") == first_new), None)
            if isinstance(idx, int):
                state.current_hypothesis_index = idx
                state.current_hypothesis_id = first_new
        except Exception:
            pass
    return state


def run_exploration(state: ResearchState) -> ResearchState:
    """
    Exploration 阶段（state-in / state-out）

    前置条件：
    - state.current_hypothesis 不为空

    行为：
    - 围绕当前 hypothesis 扩展证据
    - 追加写入 state.evidence[hypothesis_id]
    """

    if not state.current_hypothesis_id:
        raise RuntimeError("current_hypothesis_id 为空，无法进行探索")

    hid = state.current_hypothesis_id
    hypothesis_text = next(
        (h["content"] for h in state.hypotheses if h["id"] == hid), ""
    )
    if not hypothesis_text:
        raise RuntimeError("未找到当前 hypothesis 内容")

    state.phase = "exploration"
    state.hypothesis_status[hid] = "exploring"
    state.notes.append(f"exploration_started:{hid}")

    def _build_search_queries(max_queries: int = 2) -> List[str]:
        qs: List[str] = []
        task = (state.task or "").strip()
        if task:
            qs.append(task)
        ht = (hypothesis_text or "").strip()
        if ht and ht not in qs:
            qs.append(ht)

        # If we still have room, add a lightweight "official/spec/paper" hint to improve quality.
        if len(qs) < max_queries and task:
            qs.append(task + " 官方 文档 规范 论文")

        # Cap and de-duplicate while preserving order
        out: List[str] = []
        seen = set()
        for q in qs:
            qn = re.sub(r"\s+", " ", q).strip()
            if not qn or qn in seen:
                continue
            seen.add(qn)
            out.append(qn)
            if len(out) >= max_queries:
                break
        return out

    def _extract_results(payload: object) -> List[dict]:
        try:
            if isinstance(payload, dict):
                results = payload.get("results", [])
                if isinstance(results, list):
                    return [r for r in results if isinstance(r, dict)]
            if isinstance(payload, list):
                return [r for r in payload if isinstance(r, dict)]
        except Exception:
            return []
        return []

    # Run a small number of searches and merge results (dedup by URL).
    merged_results: List[dict] = []
    seen_urls: set[str] = set()
    for q in _build_search_queries(max_queries=2):
        payload = internet_search.invoke({"query": q, "max_results": 6})
        for r in _extract_results(payload):
            u = str(r.get("url") or "").strip()
            if not u or u in seen_urls:
                continue
            seen_urls.add(u)
            merged_results.append(r)

    # Re-rank merged results by source_tier (lower is better), preserve original order within a tier.
    merged_results.sort(key=lambda r: (source_tier(r.get("url"), r.get("title")),))
    search_results_list = merged_results[:8]

    tavily_results = search_results_list
    allowed_url_keys: set[str] = set()
    try:
        for r in tavily_results:
            if not isinstance(r, dict):
                continue
            u = r.get("url")
            if u:
                allowed_url_keys |= _url_allowlist_keys(str(u))
    except Exception:
        allowed_url_keys = set()

    exploration_prompt = EXPLORATION_PROMPT + "\n\n研究假设：" + hypothesis_text
    if tavily_results:
        exploration_prompt += (
            "\n\n可用线索（来自检索，仅供参考）：\n"
            + json.dumps(tavily_results, ensure_ascii=False)
        )
    # 使用非流式调用以避免在终端输出中出现证据的实时碎片
    raw_text = _safe_chat(exploration_prompt, chat_client=client, stream_output=False)

    evidence_items = _parse_evidence_json(raw_text)
    # 过滤：只接受带 url 的条目，或与 tavily_results 匹配的条目；否则丢弃
    filtered_items: List[dict] = []
    try:
        tavily_texts: List[str] = []
        if tavily_results and isinstance(tavily_results, list):
            for r in tavily_results:
                if not isinstance(r, dict):
                    continue
                # collect title/snippet/content for loose matching
                for k in ("title", "snippet", "content", "summary"):
                    v = r.get(k)
                    if v:
                        tavily_texts.append(str(v).lower())

        for ev in evidence_items:
            if not isinstance(ev, dict):
                continue
            url = ev.get("url")
            if url:
                # Only accept URLs that came from the retrieval stage (prevents fabricated links).
                if not _is_url_allowed(str(url), allowed_url_keys):
                    continue
                filtered_items.append(ev)
                continue

            # If the model didn't provide a URL, only keep it when we have retrieval hints
            # and the content loosely matches those hints.
            content = (ev.get("content") or "").strip().lower()
            if not content or not tavily_texts:
                continue
            for t in tavily_texts:
                if not t:
                    continue
                if t in content or content in t:
                    filtered_items.append(ev)
                    break
    except Exception:
        filtered_items = evidence_items
    # Ensure list exists and capture previous state for debugging
    state.evidence.setdefault(hid, [])
    prev_count = len(state.evidence.get(hid, []))
    normalized_added: List[dict] = []
    # 使用过滤后的条目进行归一化、质量筛选、去重并写入 state
    # 先构建已存在的键集合（优先使用 url，否则使用规范化后的内容片段）
    existing_keys = set()
    for ev in state.evidence.get(hid, []):
        if ev.get("url"):
            existing_keys.add(str(ev.get("url")))
        else:
            k = _sanitize_snippet(ev.get("content", "")).lower()
            if k:
                existing_keys.add(k)

    candidates: List[dict] = []
    for item in filtered_items:
        normalized = _normalize_evidence_item(item)
        content = normalized.get("content") or ""
        if not content and not normalized.get("url"):
            continue
        # Enforce allowlist again after normalization (defensive).
        if allowed_url_keys and normalized.get("url"):
            if not _is_url_allowed(str(normalized.get("url")), allowed_url_keys):
                continue
        candidates.append(normalized)

    quality_filtered = candidates
    if any((c.get("source_tier", 2) <= 2) for c in candidates):
        quality_filtered = [c for c in candidates if (c.get("source_tier", 2) <= 2)]
    else:
        # no high-quality sources found; keep a small number of low-quality sources at most
        quality_filtered = candidates[:3]

    for normalized in quality_filtered:
        content = normalized.get("content") or ""
        dedup_key = normalized.get("url") or _sanitize_snippet(content).lower()
        if not dedup_key:
            continue
        if dedup_key in existing_keys:
            continue
        state.evidence[hid].append(normalized)
        normalized_added.append(normalized)
        existing_keys.add(dedup_key)

    # Fallback: if the model produced no acceptable evidence items, keep a small set of
    # retrieval results as "verifiable references" (score=0 so verifier thresholds are not affected).
    if not normalized_added and tavily_results:
        try:
            fallback_added: List[dict] = []
            for r in tavily_results[:6]:
                if not isinstance(r, dict):
                    continue
                url = r.get("url")
                if not url:
                    continue
                # still require this URL to be within allowlist keys (defensive)
                if not _is_url_allowed(str(url), allowed_url_keys):
                    continue
                title = (r.get("title") or "").strip()
                snippet = (r.get("content") or r.get("snippet") or r.get("summary") or "").strip()
                content = "；".join([x for x in (title, snippet) if x]) or title or snippet
                content = _clean_evidence_excerpt(content, max_chars=420) or None
                if not content:
                    continue
                dedup_key = str(url).strip()
                if dedup_key in existing_keys:
                    continue
                tier = source_tier(str(url), title or None)
                kind = "other"
                u = str(url).lower()
                if any(x in u for x in ("arxiv.org", "doi.org", "dl.acm.org", "ieee.org", "springer.com", "usenix.org")):
                    kind = "paper"
                if any(x in u for x in ("github.com", "ethereum.org/en/developers/docs", "developer.bitcoin.org", "bitcoin.org/en/developer-guide")):
                    kind = "spec"
                score = 1 if tier <= 2 else 0
                item = {
                    "content": content,
                    "source": title or None,
                    "url": str(url),
                    "year": None,
                    "kind": kind,
                    "verified": None,
                    "score": score,
                    "source_tier": tier,
                }
                state.evidence[hid].append(item)
                fallback_added.append(item)
                existing_keys.add(dedup_key)
            if fallback_added:
                normalized_added.extend(fallback_added)
        except Exception:
            pass

    after_count = len(state.evidence.get(hid, []))

    state.notes.append(f"exploration_finished:{hid}")

    # 生成用户友好型摘要并在此处输出（非流式 JSON -> 用户友好文本）
    if normalized_added:
        try:
            added_count = len(normalized_added)
            total_count = after_count
            _stream_print(f"\n[Exploration] 假设 {hid} 的证据摘要：共 {total_count} 条（新增 {added_count} 条）")
            # 逐条列出新增的证据条目（内容 + 元信息），编号从原有数量后开始
            start_index = prev_count + 1
            for offset, ev in enumerate(normalized_added, start=0):
                idx = start_index + offset
                content = ev.get("content") or ""
                content_line = re.sub(r"\s+", " ", content).strip()
                if len(content_line) > 800:
                    content_line = content_line[:797].rstrip() + "..."
                _stream_print(f"  {idx}. 证据内容：{content_line}")
                meta_parts = []
                if ev.get("source"):
                    meta_parts.append(f"来源：{ev.get('source')}")
                if ev.get("year"):
                    meta_parts.append(f"年份：{ev.get('year')}")
                if ev.get("kind"):
                    meta_parts.append(f"类型：{ev.get('kind')}")
                if ev.get("url"):
                    meta_parts.append(f"链接：{ev.get('url')}")
                if meta_parts:
                    _stream_print(f"     " + "；".join(meta_parts))
                else:
                    _stream_print("     无来源信息")
            # 结束后空一行以增加可读性
            _stream_print("")
        except Exception:
            try:
                _stream_print("[Exploration] 证据摘要生成失败")
                _stream_print("")
            except Exception:
                pass
    # 可选：输出该假设新加入的证据摘要（默认关闭以避免流式噪声）
    parsed_count = len(evidence_items)
    candidate_count = len(filtered_items)
    quality_count = len(quality_filtered)
    added_count = len(normalized_added)

    if STREAM_EVIDENCE_OUTPUT:
        try:
            _stream_print(f"\n[Exploration] 新增证据（{hid}）：共{len(evidence_items)} 条（符合解析的条目数）")
            for idx, ev in enumerate(state.evidence.get(hid, []), start=1):
                src = ev.get("source") or "无"
                _stream_print(f"  {idx}. {ev.get('content','')} (source: {src})")
        except Exception:
            pass
    else:
        # 给出更明确的检索统计提示（便于调试与用户可见性）
        try:
            _stream_print(
                f"\n[Exploration] 假设 {hid}：检索统计 — 原始解析 {parsed_count} 条，候选 {candidate_count} 条，高质量保留 {quality_count} 条，本轮新增 {added_count} 条"
            )
        except Exception:
            pass
    return state
 
