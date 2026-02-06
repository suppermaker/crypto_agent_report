from __future__ import annotations

import re
from typing import Any, Dict, Iterable, List, Optional, Set, Tuple

from .markdown_patterns import FENCE_OPEN_RE


_CITATION_BLOCK_RE = re.compile(r"\[@[^\]]+\]")
_CITE_TOKEN_RE = re.compile(r"^\s*(-?@)([A-Za-z0-9_:\-]+)(.*)$")
_QUARTO_XREF_KEY_RE = re.compile(r"^(?:tbl|fig|eq|sec)-[A-Za-z0-9][A-Za-z0-9_-]*$")


def _map_citekey(key: str, *, known_ids: Set[str]) -> Tuple[str, bool]:
    """Return (mapped_key, is_known_after_mapping)."""

    k = str(key or "").strip()
    if not k:
        return k, False
    if k in known_ids:
        return k, True

    return k, False


def normalize_citations(
    md: str,
    *,
    known_source_ids: Iterable[str],
    issues_log: Optional[List[Dict[str, Any]]] = None,
) -> str:
    """Normalize Pandoc citations to match known source ids.

    Drops unknown citekeys to avoid `?` showing up in rendered output.
    """

    text = str(md or "")
    known_ids: Set[str] = {str(x) for x in (known_source_ids or []) if str(x)}
    if not known_ids:
        return text

    # Avoid rewriting citations inside fenced code blocks.
    lines = text.splitlines()
    out_lines: List[str] = []
    in_fence: str | None = None

    unknown_seen: Set[str] = set()

    def _log_unknown(key: str) -> None:
        if issues_log is None:
            return
        k = str(key or "").strip()
        if not k or k in unknown_seen:
            return
        unknown_seen.add(k)
        issues_log.append({"type": "citation_unknown", "citekey": k})

    def _rewrite_block(m: re.Match[str]) -> str:
        block = m.group(0)
        inner = block[1:-1]  # strip [ ]

        # Pandoc citations typically use `;` to separate cite tokens, but LLM output
        # often (incorrectly) uses commas to separate tokens, e.g.
        #   [@src_x, @tbl-y]
        # This is problematic because `, @tbl-y` becomes a suffix on @src_x and
        # survives normalization, producing self-referential table captions.
        #
        # Only rewrite commas that are followed by a new cite token; keep commas
        # used for locators/suffixes like `[@src_x, p. 3]`.
        inner = re.sub(r",\s*(?=-?@)", "; ", inner)

        # Most outputs use `;` to separate citations.
        parts = [p.strip() for p in inner.split(";")]
        out_parts: List[str] = []

        for p in parts:
            if not p:
                continue
            m2 = _CITE_TOKEN_RE.match(p)
            if not m2:
                # Not a cite token; keep as-is.
                out_parts.append(p)
                continue

            at, key, rest = m2.group(1), m2.group(2), m2.group(3)

            # Quarto crossref tokens (e.g. @tbl-..., @fig-...) are not bibliographic
            # citations and must never be kept inside citation blocks.
            if _QUARTO_XREF_KEY_RE.match(key or ""):
                _log_unknown(key)
                continue

            mapped, ok = _map_citekey(key, known_ids=known_ids)
            if not ok:
                _log_unknown(key)
                continue
            out_parts.append(f"{at}{mapped}{rest}")

        if not out_parts:
            # Drop empty citation block entirely.
            return ""

        return "[" + "; ".join(out_parts) + "]"

    for ln in lines:
        if in_fence is None:
            m = FENCE_OPEN_RE.match(ln)
            if m:
                in_fence = m.group(1)
                out_lines.append(ln)
                continue
            out_lines.append(_CITATION_BLOCK_RE.sub(_rewrite_block, ln))
            continue

        out_lines.append(ln)
        # Close fence
        if re.match(rf"^\s*{re.escape(in_fence)}\s*$", ln):
            in_fence = None

    return "\n".join(out_lines)
