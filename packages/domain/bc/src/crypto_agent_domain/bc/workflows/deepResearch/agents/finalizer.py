"""
deep_research/agents/finalizer.py

Finalizer Agent (Stateful)
--------------------------
职责：
- 在研究完成后基于完整状态快照进行综合与收口
- 不生成新假设、不补充新证据、不使用外部工具
- 输出“研究结论对象”而非用户答案
"""

from __future__ import annotations

import json
import re
import sys
import time
from typing import TYPE_CHECKING, Any, Dict, List, Optional

from ..prompts import SYNTHESIS_PROMPT
from ..evidence_compact import compact_evidence_map_for_snapshot
from ..state import ResearchState
from ..tools import source_tier
from ..live_output import emit_text
from crypto_agent_infra.llm.completion.qwen import qwen3_max
from crypto_agent_domain.bc.workflows.deepResearch.llm_utils import safe_chat_text

from dotenv import load_dotenv

load_dotenv(override=True)

if TYPE_CHECKING:
	from ..memory import CritiqueRecord, EvidenceRecord, HypothesisRecord, VerificationRecord
else:
	HypothesisRecord = Dict[str, Any]  # type: ignore[assignment]
	EvidenceRecord = Dict[str, Any]  # type: ignore[assignment]
	CritiqueRecord = Dict[str, Any]  # type: ignore[assignment]
	VerificationRecord = Dict[str, Any]  # type: ignore[assignment]




client = qwen3_max


def _build_safe_prompt(prompt: str) -> str:
	return (
		"请以中立、客观、学术化的方式完成任务，避免涉及敏感或高风险表述。"
		"仅基于公开、非敏感的信息进行总结，不涉及个人或组织的指控性内容。\n\n"
		+ prompt
	)


def _safe_chat(prompt: str, stream_output: bool = True) -> str:
	return safe_chat_text(
		client=client,
		prompt=prompt,
		stream_to_frontend=stream_output,
		stream_to_stdout=False,
		build_safe_prompt=_build_safe_prompt,
		max_retries=3,
	)


def _clean_text(value: Optional[str]) -> Optional[str]:
	if value is None:
		return None
	cleaned = re.sub(r"\s+", " ", str(value)).strip()
	return cleaned or None


def _truncate_text(value: Optional[str], max_chars: int) -> Optional[str]:
	s = _clean_text(value)
	if not s:
		return None
	if len(s) <= max_chars:
		return s
	return s[: max_chars - 3].rstrip() + "..."


def _trim_critiques_map(
	critiques_map: Dict[str, List[CritiqueRecord]],
	*,
	max_items_per_hypothesis: int = 2,
	max_content_chars: int = 180,
) -> Dict[str, List[CritiqueRecord]]:
	"""
	Reduce synthesis input size without changing the snapshot schema:
	- keep only a small number of critiques per hypothesis
	- hard-truncate critique text (critiques are often long)
	"""
	trimmed: Dict[str, List[CritiqueRecord]] = {}
	for hid, items in critiques_map.items():
		out: List[CritiqueRecord] = []
		for c in (items or [])[:max_items_per_hypothesis]:
			out.append(
				{
					"content": _truncate_text(c.get("content"), max_content_chars) or "",
					"attack_type": c.get("attack_type"),
				}
			)
		if out:
			trimmed[hid] = out
	return trimmed


def _group_verifications(verifications: List[VerificationRecord]) -> Dict[str, List[VerificationRecord]]:
	grouped: Dict[str, List[VerificationRecord]] = {}
	for record in verifications:
		hid = record.get("hypothesis_id")
		if not hid:
			continue
		grouped.setdefault(hid, []).append(record)
	return grouped


def _group_critiques(critiques: List[CritiqueRecord]) -> Dict[str, List[CritiqueRecord]]:
	grouped: Dict[str, List[CritiqueRecord]] = {}
	for record in critiques:
		hid = record.get("hypothesis_id")
		if not hid:
			continue
		grouped.setdefault(hid, []).append(record)
	return grouped


def _normalize_hypotheses(hypotheses: List[HypothesisRecord]) -> List[dict]:
	normalized: List[dict] = []
	for h in hypotheses:
		normalized.append(
			{
				"id": h.get("id"),
				"content": _clean_text(h.get("content")) or "",
				"status": h.get("status"),
			}
		)
	return normalized


def _normalize_evidence(evidence_map: Dict[str, List[EvidenceRecord]]) -> Dict[str, List[dict]]:
	normalized: Dict[str, List[dict]] = {}
	for hid, items in evidence_map.items():
		normalized[hid] = []
		for ev in items:
			normalized[hid].append(
				{
					"content": _clean_text(ev.get("content")) or "",
					"source": _clean_text(ev.get("source")),
					"url": _clean_text(ev.get("url")),
					"year": ev.get("year"),
					"kind": ev.get("kind"),
				}
			)
	return normalized


def _normalize_critiques(critiques_map: Dict[str, List[CritiqueRecord]]) -> Dict[str, List[dict]]:
	normalized: Dict[str, List[dict]] = {}
	for hid, items in critiques_map.items():
		normalized[hid] = []
		for c in items:
			normalized[hid].append(
				{
					"content": _clean_text(c.get("content")) or "",
					"attack_type": c.get("attack_type"),
				}
			)
	return normalized


def _normalize_verifications(verifications_map: Dict[str, List[VerificationRecord]]) -> Dict[str, List[dict]]:
	normalized: Dict[str, List[dict]] = {}
	for hid, items in verifications_map.items():
		normalized[hid] = []
		for v in items:
			normalized[hid].append(
				{
					"verdict": v.get("verdict"),
					# Drop verbose reasons to keep synthesis payload small.
					"reasons": [],
				}
			)
	return normalized


def _build_snapshot(state: ResearchState) -> dict:
	critiques_map = _trim_critiques_map(_group_critiques(state.critiques), max_items_per_hypothesis=2, max_content_chars=180)
	return {
		"task": state.task,
		"hypotheses": _normalize_hypotheses(state.hypotheses),
		# Keep the synthesis payload compact; do not mutate the full state.evidence.
		"evidence": compact_evidence_map_for_snapshot(state.evidence, max_items_per_hypothesis=2, max_content_chars=180),
		"critiques": _normalize_critiques(critiques_map),
		"verifications": _normalize_verifications(_group_verifications(state.verifications)),
		"hypothesis_status": state.hypothesis_status,
		"verification_verdict": state.verification_verdict,
		"open_questions": state.open_questions,
		"is_converged": state.is_converged,
		# Notes are internal workflow artifacts and can be large; omit them from synthesis input.
		"notes": [],
	}


def _parse_conclusion_json(text: str) -> Optional[dict]:
	try:
		cleaned = text.strip()
		cleaned = re.sub(r"```\w*\n", "", cleaned)
		cleaned = re.sub(r"```", "", cleaned)
		cleaned = cleaned.strip()
		if not cleaned.startswith("{"):
			match = re.search(r"\{[\s\S]*\}", cleaned)
			if match:
				cleaned = match.group(0)
		data = json.loads(cleaned)
		if isinstance(data, dict):
			return data
	except Exception:
		return None
	return None


def render_final_assessment(state: ResearchState) -> str:
    """
    将 finalizer 的 JSON 结论对象转换为面向用户的自然语言摘要。
    仅做表达性整理，不引入新信息。
    """
    if not state.final_assessment:
        return "研究结论尚未生成。"
    try:
        data = json.loads(state.final_assessment)
        if not isinstance(data, dict):
            return "研究结论格式无效。"
    except Exception:
        return "研究结论格式无效。"

    def _as_lines(value: Optional[object]) -> List[str]:
        if value is None:
            return []
        # Normalize into a flat list of single-line strings, collapsing internal whitespace.
        out: List[str] = []

        def _push(text: object) -> None:
            s = str(text) if text is not None else ""
            if not s:
                return
            parts = s.splitlines() if "\n" in s else [s]
            for p in parts:
                p = re.sub(r"\s+", " ", str(p)).strip()
                if p:
                    out.append(p)

        if isinstance(value, list):
            for v in value:
                _push(v)
            return out

        _push(value)
        return out

    def _pick_support_links(max_items: int = 10) -> List[dict]:
        items: List[dict] = []
        try:
            for hid, evs in (state.evidence or {}).items():
                for ev in evs or []:
                    url = ev.get("url")
                    if not url:
                        continue
                    url = str(url).strip()
                    if not url:
                        continue
                    tier = ev.get("source_tier")
                    if not isinstance(tier, int):
                        tier = source_tier(url, None)
                    kind = ev.get("kind") or "other"
                    year = ev.get("year")
                    score = ev.get("score")
                    src = ev.get("source")
                    src = str(src).strip() if src else None
                    items.append(
                        {
                            "hid": hid,
                            "url": url,
                            "source": src,
                            "kind": kind,
                            "year": year,
                            "tier": tier,
                            "score": score if isinstance(score, int) else 0,
                            "content": ev.get("content"),
                        }
                    )
        except Exception:
            return []

        kind_rank = {"spec": 0, "paper": 1, "benchmark": 2, "report": 3, "case": 4, "other": 5}

        def _key(x: dict) -> tuple:
            yr = x.get("year")
            yr_n = int(yr) if isinstance(yr, int) else 0
            return (
                int(x.get("tier", 3)),
                kind_rank.get(str(x.get("kind", "other")), 9),
                -int(x.get("score", 0)),
                -yr_n,
            )

        sorted_items = sorted(items, key=_key)
        seen: set[str] = set()

        out: List[dict] = []
        for x in sorted_items:
            u = x.get("url")
            if not u or u in seen:
                continue
            seen.add(u)
            if int(x.get("tier", 3)) >= 3:
                continue
            out.append(x)
            if len(out) >= max_items:
                break

        if not out:
            seen = set()
            for x in sorted_items:
                u = x.get("url")
                if not u or u in seen:
                    continue
                seen.add(u)
                out.append(x)
                if len(out) >= max_items:
                    break
        return out

    def _fix_inline_urls(text: str) -> str:
        """Fix common URL rendering issues (e.g., trailing full-width parentheses)."""
        if not text:
            return text

        def _repl(m: re.Match) -> str:
            tok = m.group(0)
            # Split trailing punctuation that frequently breaks hyperlink detection.
            suffix_chars = ")]】}》）。，,;；"
            core = tok
            suffix = ""
            while core and core[-1] in suffix_chars:
                suffix = core[-1] + suffix
                core = core[:-1]
            if not core:
                return tok
            return core + (f" {suffix}" if suffix else "")

        return re.sub(r"https?://\S+", _repl, text)

    def _collapse_cjk_spaced_text(text: str) -> str:
        """Collapse artificial spaces inserted between CJK characters (e.g., '共 识 机 制')."""
        s = str(text or "")
        # Apply a few passes because the pattern is overlapping.
        for _ in range(8):
            ns = re.sub(r"([\u4e00-\u9fff])\s+([\u4e00-\u9fff])", r"\1\2", s)
            if ns == s:
                break
            s = ns
        return s

    # NOTE: do not rely on \b word boundaries because CJK characters are treated as \w in Python,
    # so tokens like "H1声称" or "verifier为" would not match. Use conservative negative
    # look-behind for ASCII word chars instead.
    _HYPOTHESIS_ID_RE = re.compile(r"(?<![A-Za-z0-9_])H\s*\d+", re.I)
    _EVIDENCE_ID_RE = re.compile(r"(?<![A-Za-z0-9_])E\s*\d+", re.I)
    _PROCESS_WORD_RE = re.compile(r"(verifier|adversary|critiques)", re.I)
    _VERDICT_WORD_RE = re.compile(r"(?<![A-Za-z])(?:pass|fail|uncertain)(?![A-Za-z])", re.I)

    def _sanitize_user_text(text: str, *, drop_assumption_words: bool = False) -> str:
        """
        Remove internal workflow artifacts from user-visible text.
        - strips hypothesis ids like H3 / [H3]
        - strips evidence ids like E7 / E2/E3
        - strips process jargon: verifier/adversary/critiques
        """
        raw = str(text or "")
        indent = ""
        try:
            m_indent = re.match(r"^[ \t]{1,8}", raw)
            if m_indent:
                indent = m_indent.group(0)
        except Exception:
            indent = ""

        s = raw
        s = re.sub(r"\s+", " ", s).strip()
        s = _collapse_cjk_spaced_text(_fix_inline_urls(s))

        # Remove [H3] and H3
        s = re.sub(r"\[\s*H\d+\s*\]", "", s, flags=re.I)
        s = _HYPOTHESIS_ID_RE.sub("", s)

        # Remove E7 / E2/E3 etc.
        s = re.sub(r"\bE\d+(?:\s*/\s*E\d+)+\b", "", s, flags=re.I)
        s = _EVIDENCE_ID_RE.sub("", s)

        s = _PROCESS_WORD_RE.sub("", s)
        s = _VERDICT_WORD_RE.sub("", s)

        if drop_assumption_words:
            # Drop workflow-specific "假设…" phrasing to avoid leaking hypothesis framing.
            s = re.sub(r"(?:该)?假设\s*[:：]?\s*", "", s)
            # Also drop remaining "假设" mentions (e.g., "假设提出/假设声称").
            s = s.replace("假设", "")
            # Remove common verdict/judgement phrasing from internal workflow.
            s = re.sub(r"(?:自动)?(?:裁定|判定)\s*(?:为|成)?\s*[:：]?\s*", "", s)
            s = re.sub(r"证据质量总分\s*\d+\s*>=\s*\d+", "", s)

        # Cleanup leftover punctuation/spacing after removals.
        s = re.sub(r"\s{2,}", " ", s).strip()
        # Fix common leftover fragments after removing "裁定为/判定为" etc.
        s = re.sub(r"[，,]\s*为\s*(?=[(（])", " ", s).strip()

        s = re.sub(r"^[;；，,、:：]+", "", s).strip()
        s = re.sub(r"[;；，,、:：]+$", "", s).strip()
        if indent and s:
            return indent + s
        return s

    def _extract_problem_definition_block(text: str, heading: str) -> List[str]:
        """
        Extract a block from problem_definition by heading, preserving the original formatting.
        Example headings: "研究范围", "评价维度", "成功标准".
        """
        if not text:
            return []
        # Find start heading line.
        m = re.search(rf"^\s*【{re.escape(heading)}】\s*$", text, re.M)
        if not m:
            return []
        rest = text[m.end() :]
        # Find next section heading.
        n = re.search(r"^\s*【[^】]+】\s*$", rest, re.M)
        block = text[m.start() : (m.end() + (n.start() if n else len(rest)))]
        lines = block.splitlines()
        # Trim trailing empty lines.
        while lines and not lines[-1].strip():
            lines.pop()
        return lines

    def _render_research_scope_from_problem_definition() -> List[str]:
        pd = getattr(state, "problem_definition", None)
        if not (getattr(state, "problem_definition_frozen", False) and isinstance(pd, str) and pd.strip()):
            return []

        def _clean_invisible(s: str) -> str:
            # Remove common invisible chars that may survive .strip() and create "empty lines".
            return (
                s.replace("\ufeff", "")
                .replace("\u200b", "")
                .replace("\u200c", "")
                .replace("\u200d", "")
                .replace("\u200e", "")  # LRM
                .replace("\u200f", "")  # RLM
                .replace("\u202a", "")  # LRE
                .replace("\u202b", "")  # RLE
                .replace("\u202c", "")  # PDF
                .replace("\u202d", "")  # LRO
                .replace("\u202e", "")  # RLO
                .replace("\u2060", "")  # WORD JOINER
                .replace("\u2066", "")  # LRI
                .replace("\u2067", "")  # RLI
                .replace("\u2068", "")  # FSI
                .replace("\u2069", "")  # PDI
                .replace("\u00ad", "")  # soft hyphen
                .replace("\xa0", " ")  # NBSP
                .replace("\u3000", " ")  # ideographic space
            )

        def _is_blankish(s: str) -> bool:
            return not _clean_invisible(str(s)).strip()

        def _normalize_line(s: str) -> str:
            # Normalize whitespace and remove invisible characters for robust comparisons.
            return re.sub(r"\s+", " ", _clean_invisible(str(s))).strip()

        def _trim_blank_after_heading(lines: List[str]) -> List[str]:
            if not lines:
                return []
            out_lines = list(lines)
            # If block starts with a heading like 【研究范围】, remove blank lines immediately after it.
            if out_lines and str(out_lines[0]).strip().startswith("【") and str(out_lines[0]).strip().endswith("】"):
                i = 1
                while i < len(out_lines) and _is_blankish(out_lines[i]):
                    i += 1
                out_lines = [out_lines[0]] + out_lines[i:]
            return out_lines

        def _merge_split_colons(lines: List[str]) -> List[str]:
            """Fix patterns like '纳入\\n：' or '去中心化\\n：活跃...' split across lines."""
            out_lines: List[str] = []
            for line in lines:
                s = _normalize_line(line)
                if _is_blankish(s):
                    # For compact formatting, drop empty lines inside scope blocks.
                    continue

                # Backward-compat: map legacy heading "假设" -> "适用边界" (same formatting).
                m_legacy = re.match(r"^(\*{0,2}\s*)假设(\s*\*{0,2})\s*$", s)
                if m_legacy:
                    s = f"{m_legacy.group(1)}适用边界{m_legacy.group(2)}".strip()

                # User-facing format: remove standalone colon-only lines entirely (some models
                # output "纳入\\n：" or even include invisible bidi marks around punctuation).
                compact = s.replace(" ", "")
                if compact and all(ch in {":", "："} for ch in compact):
                    continue

                # If a line starts with a colon + text (e.g., "：活跃验证者..."), merge it back
                # to the previous line to avoid awkward line breaks.
                if s and s[0] in {":", "："} and len(s) > 1:
                    rest = s.lstrip(":：").strip()
                    if not rest:
                        continue
                    if out_lines:
                        prev = out_lines[-1].strip()
                        # For scope headings, keep them clean: heading then next line is content.
                        if prev in {"纳入", "排除", "适用边界"}:
                            out_lines.append(rest)
                        else:
                            out_lines[-1] = prev.rstrip(":：") + "：" + rest
                    else:
                        out_lines.append(rest)
                    continue

                # Also normalize headings like "纳入：" -> "纳入" (same for 排除/适用边界),
                # to avoid awkward punctuation and keep the scope block compact.
                m = re.match(r"^(\*{0,2}\s*(?:纳入|排除|适用边界)\s*\*{0,2})\s*[:：]\s*$", s)
                if m:
                    s = m.group(1).strip()
                out_lines.append(s)
            return out_lines

        out: List[str] = []
        for heading in ("研究范围", "评价维度", "成功标准"):
            block_lines = _extract_problem_definition_block(pd, heading)
            block_lines = _trim_blank_after_heading(block_lines)
            block_lines = _merge_split_colons(block_lines)
            if block_lines:
                if out:
                    out.append("")
                out.extend(block_lines)
        return out

    def _is_big_heading(line: str) -> bool:
        s = str(line).strip()
        if not s:
            return False
        if s.startswith("【") and s.endswith("】"):
            return True
        if s in {
            "局限与不确定性：",
            "综述（证据驱动）：",
            "结论（可验证）：",
            "对比表（基于本轮证据口径）：",
            "相对支持：",
        }:
            return True
        if s.startswith("冲突/一致性："):
            return True
        return False

    def _compact_sections(lines: List[str]) -> List[str]:
        """Make output compact: keep a single blank line between big sections, but no blank line right after headings."""

        def _clean_invisible(s: str) -> str:
            return (
                s.replace("\ufeff", "")
                .replace("\u200b", "")
                .replace("\u200c", "")
                .replace("\u200d", "")
                .replace("\u200e", "")
                .replace("\u200f", "")
                .replace("\u202a", "")
                .replace("\u202b", "")
                .replace("\u202c", "")
                .replace("\u202d", "")
                .replace("\u202e", "")
                .replace("\u2060", "")
                .replace("\u2066", "")
                .replace("\u2067", "")
                .replace("\u2068", "")
                .replace("\u2069", "")
                .replace("\u00ad", "")
                .replace("\xa0", " ")
                .replace("\u3000", " ")
            )

        def _is_blankish(s: str) -> bool:
            return not _clean_invisible(str(s)).strip()

        # Strip leading/trailing blanks first.
        start = 0
        while start < len(lines) and _is_blankish(lines[start]):
            start += 1
        end = len(lines)
        while end > start and _is_blankish(lines[end - 1]):
            end -= 1
        lines = lines[start:end]

        out: List[str] = []
        blank_pending = False
        prev_was_heading = False
        for raw in lines:
            s = _clean_invisible(str(raw))
            if _is_blankish(s):
                # drop blanks right after headings, otherwise collapse multiple blanks to one
                if prev_was_heading:
                    continue
                blank_pending = True
                continue
            if blank_pending:
                out.append("")
                blank_pending = False
            out.append(s)
            prev_was_heading = _is_big_heading(s)
        return out

    sections: List[str] = []

    task = str(data.get("task", "") or state.task).strip()
    sections.append("======== 研究结论 ========")
    sections.append(f"研究问题：{task or '（未提供研究问题）'}")
    sections.append("")

    def _collect_allowed_evidence_urls() -> set[str]:
        """只允许输出来自 evidence 的 URL，避免模型编造链接。"""
        urls_all: set[str] = set()
        urls_ok: set[str] = set()
        reach_cache = getattr(state, "url_reach_cache", {}) or {}
        for _, evs in (state.evidence or {}).items():
            for ev in evs or []:
                u = str(ev.get("url") or "").strip()
                if not u:
                    continue
                urls_all.add(u)
                if ev.get("url_reachable") is True:
                    urls_ok.add(u)
                    continue
                cache = reach_cache.get(u, {}) if isinstance(reach_cache, dict) else {}
                if isinstance(cache, dict) and cache.get("reachable") is True:
                    urls_ok.add(u)
        return urls_ok or urls_all

    allowed_urls = _collect_allowed_evidence_urls()

    def _filter_text_urls_to_allowed(text: str) -> str:
        if not text or "http" not in text:
            return text

        def _normalize_urlish(u: str) -> str:
            u = str(u or "").strip()
            u = u.rstrip(").,;:，。；：】》）")
            u = u.lstrip("（(")
            return u

        def _repl(m: re.Match) -> str:
            raw = m.group(0)
            u = _normalize_urlish(raw)
            return raw if u in allowed_urls else ""

        out = re.sub(r"https?://\\S+", _repl, text)
        out = re.sub(r"[（(]\\s*[)）]", "", out)
        out = re.sub(r"\\s{2,}", " ", out).strip()
        return out

    def _normalize_problem_definition_lines(lines: List[str]) -> List[str]:
        """把问题定义阶段的 markdown 风格输出，转成更接近用户期望的“分节 + 段落”格式。"""
        if not lines:
            return []
        out: List[str] = []
        subsection_heads = {
            "纳入",
            "排除",
            "适用边界",
            "指标定义",
            "数据源",
            "采样窗口",
            "统计口径",
            "可比性控制",
        }
        for raw in lines:
            s = str(raw or "")
            if not s.strip():
                continue
            s = s.strip()
            s = s.replace("**", "")
            s = re.sub(r"^\\s*[-•]\\s+", "", s)
            s = re.sub(r"^\\s*\\d+[\\.|）\\)]\\s+", "", s)
            s = s.strip()

            # 标题行单独成段
            if s.startswith("【") and s.endswith("】"):
                if out and out[-1] != "":
                    out.append("")
                out.append(s)
                out.append("")
                continue

            s2 = s.rstrip(":：").strip()
            if s2 in subsection_heads:
                s = s2

            # 用户期望的最终报告格式：正文统一缩进
            out.append(f"    {s}")
        # 去掉尾部空行
        while out and out[-1] == "":
            out.pop()
        return out

    # ============ 问题定义（研究范围/评价维度/成功标准） ============
    scope_blocks = _render_research_scope_from_problem_definition()
    if scope_blocks:
        sections.extend(_normalize_problem_definition_lines(scope_blocks))
        sections.append("")
    else:
        boundaries = _as_lines(data.get("boundaries"))
        if boundaries:
            sections.append("【研究范围】")
            sections.append("")
            sections.append("适用边界")
            sections.append("")
            for b in boundaries[:5]:
                sections.append(str(b))
            sections.append("")

    # ============ 局限与不确定性 ============
    weaknesses = _as_lines(data.get("weaknesses"))
    gaps = _as_lines(data.get("gaps"))
    uncertainties = _as_lines(data.get("uncertainties"))
    combined = [x for x in (weaknesses + gaps + uncertainties) if x]
    if combined:
        sections.append("局限与不确定性：")
        sections.append("")
        for item in combined[:3]:
            cleaned = _sanitize_user_text(str(item), drop_assumption_words=True)
            cleaned = _filter_text_urls_to_allowed(cleaned)
            if cleaned:
                sections.append(f"    {cleaned}")
                sections.append("")
        while sections and sections[-1] == "":
            sections.pop()
        sections.append("")

    # ============ 结论（可验证） ============
    sections.append("结论（可验证）：")
    sections.append("")
    sections.append("总体结论（在本轮证据口径下）：")
    sections.append("")
    final_answer = _sanitize_user_text(str(data.get("final_answer") or "").strip(), drop_assumption_words=True)
    final_answer = _filter_text_urls_to_allowed(final_answer)
    sections.append(final_answer or "（未生成总体结论）")
    sections.append("")

    sections.append("关键结论（分点，可验证）：")
    sections.append("")
    conclusion_points = _as_lines(data.get("final_conclusion")) or _as_lines(data.get("strengths"))
    for p in conclusion_points[:12]:
        cleaned = _sanitize_user_text(str(p), drop_assumption_words=True)
        cleaned = _filter_text_urls_to_allowed(cleaned)
        if cleaned:
            sections.append(f"    {cleaned}")
            sections.append("")
    while sections and sections[-1] == "":
        sections.pop()
    sections.append("")

    # ============ 关键证据（节选） ============
    support_links = _pick_support_links(max_items=10)
    if support_links:
        sections.append("关键证据（节选，可验证）")
        sections.append("")
        for x in support_links[:2]:
            snippet = str(x.get("content") or "").strip()
            snippet = re.sub(r"\\s+", " ", snippet).strip()
            snippet = _collapse_cjk_spaced_text(snippet)
            if len(snippet) > 260:
                snippet = snippet[:257].rstrip() + "..."
            url = str(x.get("url") or "").strip()
            if not url:
                continue
            sections.append(f"摘录：{snippet or '(无摘录)'}")
            sections.append("链接：")
            sections.append(url)
            sections.append("")
        while sections and sections[-1] == "":
            sections.pop()
        sections.append("")

    # ============ 综述（证据驱动） ============
    narrative = data.get("narrative")
    narrative_paras: List[str] = []
    if isinstance(narrative, list):
        for p in narrative:
            s = re.sub(r"\\s+", " ", str(p or "")).strip()
            if s:
                narrative_paras.append(_fix_inline_urls(_collapse_cjk_spaced_text(s)))
    elif isinstance(narrative, str) and narrative.strip():
        s = re.sub(r"\\s+", " ", narrative.strip()).strip()
        if s:
            narrative_paras.append(_fix_inline_urls(_collapse_cjk_spaced_text(s)))

    def _fallback_narrative_from_state(max_paras: int = 8) -> List[str]:
        links = _pick_support_links(max_items=12)
        urls = [str(x.get("url") or "").strip() for x in links if str(x.get("url") or "").strip()]
        if not urls:
            return []

        def _u(i: int) -> str:
            try:
                return urls[i % len(urls)]
            except Exception:
                return urls[0]

        return [
            "本综述基于本轮 Exploration 收集到的公开证据链接进行归纳，并强调相关指标需明确口径；若证据未给出数值，将明确标注为定性结论（" + _u(0) + "）。",
        ]

    if not narrative_paras:
        narrative_paras = _fallback_narrative_from_state()

    cleaned_paras: List[str] = []
    for p in narrative_paras[:10]:
        cp = _sanitize_user_text(p, drop_assumption_words=True)
        cp = _filter_text_urls_to_allowed(cp)
        if cp:
            cleaned_paras.append(cp)
    narrative_paras = cleaned_paras

    if narrative_paras:
        sections.append("综述（证据驱动）：")
        sections.append("")
        for p in narrative_paras[:10]:
            sections.append(p)
            sections.append("")
        while sections and sections[-1] == "":
            sections.pop()

    # ============ 相对支持（参考链接 + 证据摘录） ============
    support_links = _pick_support_links(max_items=10)
    sections.append("")
    sections.append("相对支持：")
    sections.append("")
    if support_links:
        sections.append("可验证参考链接（优先论文/规范/基准）：")
        sections.append("")
        for x in support_links:
            meta: List[str] = []
            if x.get("source"):
                meta.append(f"来源：{x.get('source')}")
            if x.get("year"):
                meta.append(f"年份：{x.get('year')}")
            if x.get("kind"):
                meta.append(f"类型：{x.get('kind')}")
            if x.get("tier") is not None:
                meta.append(f"质量等级：{x.get('tier')}")
            meta_text = " | ".join(meta) if meta else "无元信息"
            url = str(x.get("url") or "").strip()
            if not url:
                continue
            sections.append(f"{meta_text} | 链接：")
            sections.append(url)
            sections.append("")
        while sections and sections[-1] == "":
            sections.pop()
        sections.append("")

        sections.append("Exploration 证据摘录（节选，可验证）：")
        sections.append("")
        for x in support_links[: min(8, len(support_links))]:
            snippet = str(x.get("content") or "").strip()
            snippet = re.sub(r"\\s+", " ", snippet).strip()
            snippet = _collapse_cjk_spaced_text(snippet)
            if len(snippet) > 260:
                snippet = snippet[:257].rstrip() + "..."
            url = str(x.get("url") or "").strip()
            if not url:
                continue
            sections.append(f"摘录：{snippet or '(无摘录)'}")
            sections.append("链接：")
            sections.append(url)
            sections.append("")
        while sections and sections[-1] == "":
            sections.pop()
    else:
        sections.append("可验证参考链接（优先论文/规范/基准）：（本轮未收集到可验证链接）")

    # ============ 冲突/一致性（可选，保持单行） ============
    conflicts = _as_lines(data.get("conflicts"))
    if conflicts:
        cleaned: List[str] = []
        for c in conflicts:
            s = _sanitize_user_text(str(c), drop_assumption_words=True)
            s = _filter_text_urls_to_allowed(s)
            if s:
                cleaned.append(s)
        cleaned = [c for c in cleaned if c]
        if cleaned:
            sections.append("")
            sections.append("冲突/一致性：" + "；".join(cleaned))

    def _is_urlish_line(line: str) -> bool:
        s = str(line).strip()
        if not s:
            return False
        if s.startswith("http://") or s.startswith("https://"):
            return True
        if "链接：" in s:
            return True
        return False

    def _is_structural_bullet(line: str) -> bool:
        # 新格式中不再依赖旧的“结构化 bullet 前缀白名单”
        return False

    # Final safety net: remove any remaining internal process artifacts even if synthesis leaks them.
    cleaned_sections: List[str] = []
    for raw in sections:
        s = str(raw)
        if _is_big_heading(s) or _is_urlish_line(s):
            cleaned_sections.append(s)
            continue
        if _is_structural_bullet(s):
            cleaned_sections.append(s)
            continue

        # Preserve indentation / bullet prefix while sanitizing the content part.
        m = re.match(r"^(\s*[-•]\s+)(.*)$", s)
        if m:
            prefix, body = m.group(1), m.group(2)
            body_clean = _sanitize_user_text(body, drop_assumption_words=True)
            cleaned_sections.append(prefix + body_clean if body_clean else prefix.rstrip())
            continue

        # Plain text line.
        line_clean = _sanitize_user_text(s, drop_assumption_words=True)
        cleaned_sections.append(line_clean)

    # Drop any lines that became truly empty after sanitization (but keep intentional blank lines).
    final_lines: List[str] = []
    for line in cleaned_sections:
        if line == "":
            final_lines.append(line)
            continue
        s = str(line).strip()
        # Drop orphan punctuation lines commonly produced by models.
        if s in {"（", "）", "(", ")", "））", "( )"}:
            continue
        if not s:
            continue
        final_lines.append(line)

    return "\n".join(final_lines) if final_lines else "研究结论内容为空。"


def render_hypotheses_and_conclusions(
	state: ResearchState, max_evidence_items: int = 6, max_critiques: int = 5
) -> str:
	"""Render a deterministic, state-derived report (no new model calls)."""
	lines: List[str] = []
	lines.append("======== 初步结论与结论 ========")

	# quick lookup: latest verification per hypothesis
	verdict_by_hid: Dict[str, str] = {}
	for v in state.verifications or []:
		hid = v.get("hypothesis_id")
		verdict = v.get("verdict")
		if hid and verdict:
			verdict_by_hid[str(hid)] = str(verdict)

	def _fallback_verdict(hid: str) -> str:
		status = (state.hypothesis_status or {}).get(hid)
		if status == "verified":
			return "PASS"
		if status == "rejected":
			return "FAIL"
		return "UNCERTAIN"

	for h in state.hypotheses or []:
		hid = str(h.get("id", "")).strip()
		content = str(h.get("content", "")).strip()
		if not hid:
			continue
		verdict = verdict_by_hid.get(hid) or _fallback_verdict(hid)

		lines.append(f"- [{hid}] {content}")
		lines.append(f"  结论：{verdict}")

		evs = (state.evidence or {}).get(hid, []) or []
		show_evs = evs[: max(0, int(max_evidence_items))]
		lines.append(f"  证据（共{len(show_evs)}条）：")
		for idx, ev in enumerate(show_evs, start=1):
			ev_content = str(ev.get("content", "")).strip()
			lines.append(f"    {idx}. {ev_content}")
			meta: List[str] = []
			source = ev.get("source")
			url = ev.get("url")
			year = ev.get("year")
			kind = ev.get("kind")
			if source:
				meta.append(f"来源：{source}")
			if url:
				meta.append(f"链接：{url}")
			if year:
				meta.append(f"年份：{year}")
			if kind:
				meta.append(f"类型：{kind}")
			if meta:
				lines.append("       " + " | ".join(meta))

		crs = [c for c in (state.critiques or []) if c.get("hypothesis_id") == hid]
		show_crs = crs[: max(0, int(max_critiques))]
		lines.append(f"  反驳与风险点（共{len(show_crs)}条）：")
		for idx, c in enumerate(show_crs, start=1):
			attack_type = c.get("attack_type")
			c_text = str(c.get("content", "")).strip()
			if attack_type:
				lines.append(f"    {idx}. [{attack_type}] {c_text}")
			else:
				lines.append(f"    {idx}. {c_text}")

	return "\n".join(lines)


def run_finalizer(state: ResearchState) -> ResearchState:
	"""
	Finalizer 阶段（state-in / state-out）

	行为：
	- 读取完整研究状态快照
	- 生成研究结论对象（JSON）
	- 写入 state.final_assessment / state.confidence
	"""

	snapshot = _build_snapshot(state)

	def _fallback_conclusion_from_snapshot(snap: dict) -> dict:
		task = str(snap.get("task") or "").strip() or state.task

		boundaries: List[str] = []
		if getattr(state, "problem_definition_frozen", False):
			boundaries.append("研究边界以问题定义阶段冻结为准（problem_definition_frozen=true）")
		boundaries.append("结论仅基于本次 Exploration 收集到的公开链接与摘要，不引入新信息")
		boundaries = boundaries[:5]

		verdict_by_hid: Dict[str, str] = {}
		for v in state.verifications or []:
			hid = v.get("hypothesis_id")
			verdict = v.get("verdict")
			if hid and verdict:
				verdict_by_hid[str(hid)] = str(verdict)

		hypotheses_summary: List[dict] = []
		for h in state.hypotheses or []:
			hid = str(h.get("id") or "")
			content = str(h.get("content") or "").strip()
			verdict = verdict_by_hid.get(hid) or str((state.hypothesis_status or {}).get(hid) or "UNCERTAIN").upper()
			hypotheses_summary.append({"id": hid, "verdict": verdict, "content": content})

		ev_items: List[dict] = []
		for hid, evs in (state.evidence or {}).items():
			for ev in evs or []:
				url = str(ev.get("url") or "").strip()
				if not url:
					continue
				ev_items.append({"hid": hid, **ev})
		ev_items.sort(key=lambda x: (int(x.get("source_tier", 3) or 3), -int(x.get("score", 0) or 0)))

		strengths: List[str] = []
		for ev in ev_items[:12]:
			url = str(ev.get("url") or "").strip()
			content = str(ev.get("content") or "").strip()
			content = re.sub(r"\s+", " ", content).strip()
			if len(content) > 180:
				content = content[:177].rstrip() + "..."
			strengths.append(f"{content}（{url}）")
		if not strengths:
			strengths.append("本轮未收集到可验证链接，无法形成证据驱动结论")

		narrative: List[str] = []
		for ev in ev_items[:8]:
			url = str(ev.get("url") or "").strip()
			if not url:
				continue
			content = str(ev.get("content") or "").strip()
			content = re.sub(r"\s+", " ", content).strip()
			if len(content) > 260:
				content = content[:257].rstrip() + "..."
			narrative.append(f"{content}（{url}）")
		if not narrative:
			narrative.append("本轮未收集到足够可验证链接，无法生成证据驱动综述段落")

		return {
			"task": task,
			"boundaries": boundaries,
			"narrative": narrative,
			"hypotheses_summary": hypotheses_summary,
			"strengths": strengths,
			"weaknesses": ["证据多为综述性或受控环境材料，外推到主网可能存在偏差"],
			"conflicts": [],
			"gaps": ["缺少统一口径与可复现的跨系统对比数据"],
			"uncertainties": ["部分结论依赖于证据中的特定参数/配置，参数变化可能改变结论"],
			"confidence": "中",
		}

	def _select_synthesis_prompt(task_text: str) -> str:
		pd = str(getattr(state, "problem_definition", "") or "")
		blob = (task_text or "") + "\n" + pd
		blob_l = blob.lower()
		# The synthesis prompt is designed to be blockchain-generic.
		# Topic-specific rendering is handled in the final user-facing layer.
		return SYNTHESIS_PROMPT

	prompt = (
		_select_synthesis_prompt(str(snapshot.get("task") or state.task or "").strip())
		+ "\n\n请基于以下研究状态快照输出研究结论对象（JSON），仅输出 JSON："
		+ "\n字段建议："
		+ "task, hypotheses_summary, strengths, weaknesses, conflicts, gaps, uncertainties, boundaries, confidence, final_answer, final_conclusion, narrative, comparison_table。"
		+ "\n禁止新增假设或证据，禁止作出确定性断言。"
		+ "\n\n研究状态快照：\n"
		+ json.dumps(snapshot, ensure_ascii=False)
	)

	# Do NOT stream JSON to the frontend; parse it and render a deterministic report template.
	raw_output = _safe_chat(prompt, stream_output=False).strip()
	parsed = _parse_conclusion_json(raw_output)
	if parsed is None:
		parsed = _fallback_conclusion_from_snapshot(snapshot)

	state.final_assessment = json.dumps(parsed, ensure_ascii=False, indent=2)
	confidence = parsed.get("confidence")
	state.confidence = float(confidence) if isinstance(confidence, (int, float)) else None
	state.final_assessment_text = render_final_assessment(state)

	def _emit_report(text: str) -> None:
		# Emit as small chunks to achieve "true streaming" UX on the frontend.
		# (Line-by-line emission often arrives too fast and looks like a single batch.)
		normalized = (text or "").replace("\r\n", "\n").replace("\r", "\n")
		if normalized and not normalized.endswith("\n"):
			normalized += "\n"
		chunk_size = 64
		delay_s = 0.002
		for i in range(0, len(normalized), chunk_size):
			emit_text(normalized[i : i + chunk_size])
			if delay_s > 0:
				time.sleep(delay_s)

	try:
		_emit_report(state.final_assessment_text or "")
	except Exception:
		pass

	state.phase = "synthesis"
	state.is_converged = True
	state.notes.append("finalized_research")
	return state
