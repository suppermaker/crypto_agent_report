from __future__ import annotations

import re
from typing import List, Optional, Tuple

from .markdown_patterns import FENCE_OPEN_RE


def _split_fenced_blocks(md: str) -> List[Tuple[bool, str, Optional[str]]]:
    """Split markdown into (is_fenced, text, info_lang).

    - `is_fenced=True` means the returned `text` is the inside content (without fences).
    - `info_lang` is the fence info string lowercased (if any).

    This is intentionally simple and only supports standard fenced code blocks.
    """

    lines = (md or "").splitlines()
    out: List[Tuple[bool, str, Optional[str]]] = []

    i = 0
    while i < len(lines):
        m = FENCE_OPEN_RE.match(lines[i])
        if not m:
            # normal text until next fence
            j = i
            while j < len(lines) and not FENCE_OPEN_RE.match(lines[j]):
                j += 1
            out.append((False, "\n".join(lines[i:j]), None))
            i = j
            continue

        fence = m.group(1)
        lang = (m.group(2) or "").strip().lower() or None
        i += 1

        buf: List[str] = []
        while i < len(lines):
            if re.match(rf"^\s*{re.escape(fence)}\s*$", lines[i]):
                i += 1
                break
            buf.append(lines[i])
            i += 1

        out.append((True, "\n".join(buf), lang))

    return out


_SECTION_MARKER_RE = re.compile(r"<!--\s*section_id\s*:\s*[^>]+?-->")


def unwrap_markdown_fenced_blocks(md: str) -> str:
    """Unwrap fenced blocks whose info string is `markdown`/`md` and look like report sections."""

    parts = _split_fenced_blocks(md)
    out: List[str] = []

    for is_fenced, text, lang in parts:
        if not is_fenced:
            out.append(text)
            continue

        if lang not in {"markdown", "md"}:
            # keep fenced block as-is
            fence_lang = f"{lang}" if lang else ""
            out.append(f"```{fence_lang}\n{text}\n```")
            continue

        inner = text
        # Heuristic: only unwrap if it is clearly a section wrapper.
        if _SECTION_MARKER_RE.search(inner) or inner.lstrip().startswith("#"):
            out.append(inner)
        else:
            out.append(f"```{lang}\n{inner}\n```")

    return "\n".join(out).strip() + "\n"


# Support both `\( ... \)` and `\\( ... \\\)` forms seen in some LLM outputs.
_INLINE_MATH_RE = re.compile(r"(?:\\\\)?\\\(([^\n]*?)(?:\\\\)?\\\)")
_DISPLAY_MATH_RE = re.compile(r"(?:\\\\)?\\\[(.*?)(?:\\\\)?\\\]", re.DOTALL)


# Pandoc's tex_math_dollars requires inline math `$...$` to have no whitespace
# immediately after the opening `$` or immediately before the closing `$`.
# LLM outputs often produce `$ k = 3 $`, which pandoc will not parse as math.
#
# We keep this heuristic conservative: only normalize if the inside looks like TeX/math
# (letters, backslash commands, or common operators). This avoids turning currency like
# `$ 100 $` into math.
_DOLLAR_INLINE_MATH_RE = re.compile(r"(?<!\\)\$(?!\$)\s*([^\n\$]+?)\s*\$(?!\$)")
_DOLLAR_INLINE_MATH_LIKELY_RE = re.compile(r"[A-Za-z\\^_{}=<>+\-*/]")


def _convert_math_delims_in_plain_text(text: str) -> str:
    text = _DISPLAY_MATH_RE.sub(lambda m: f"$$\n{m.group(1).strip()}\n$$", text)
    text = _INLINE_MATH_RE.sub(lambda m: f"${m.group(1).strip()}$", text)

    def _normalize_dollar_inline(m: re.Match[str]) -> str:
        inner = m.group(1).strip()
        if not _DOLLAR_INLINE_MATH_LIKELY_RE.search(inner):
            return m.group(0)
        return f"${inner}$"

    text = _DOLLAR_INLINE_MATH_RE.sub(_normalize_dollar_inline, text)
    return text


def convert_math_delims(md: str) -> str:
    """Convert \\(..\\)/\\[..\\] (and doubled-backslash variants) outside code fences."""

    parts = _split_fenced_blocks(md)
    out: List[str] = []
    for is_fenced, text, lang in parts:
        if is_fenced:
            fence_lang = f"{lang}" if lang else ""
            out.append(f"```{fence_lang}\n{text}\n```")
        else:
            out.append(_convert_math_delims_in_plain_text(text))
    return "\n".join(out).strip() + "\n"


def normalize_markdown_for_pandoc(md: str) -> str:
    """Best-effort normalization for Pandoc consumption.

    - Unwrap accidental ```markdown fences around real markdown.
    - Convert math delimiters to $ / $$.
    - Normalize inline $...$ by stripping inner whitespace.
    """

    md2 = unwrap_markdown_fenced_blocks(md)
    md3 = convert_math_delims(md2)
    # Normalize crossrefs (e.g., table captions) before table block parsing.
    md4 = normalize_quarto_crossrefs(md3)
    md5 = normalize_figures_for_pandoc(md4)
    md6 = normalize_tables_for_pandoc(md5)
    md7 = normalize_table_number_references(md6)
    md8 = normalize_figure_number_references(md7)
    md9 = normalize_equation_number_references(md8)
    md10 = normalize_section_crossrefs(md9)
    md11 = normalize_pandoc_citation_literals(md10)
    return md11.strip() + "\n"


_EQ_LABEL_LINE_RE = re.compile(r"^\s*\{\s*#(eq-[A-Za-z0-9][A-Za-z0-9_-]*)\s*\}\s*$")
_EQ_LABEL_LINE_WITH_WORD_RE = re.compile(
    r"^\s*(?:公式|方程|Equation|Eq\.?|equation|eq\.?)\s*\{\s*#(?P<id>eq-[A-Za-z0-9][A-Za-z0-9_-]*)\s*\}\s*$",
    re.IGNORECASE,
)
_FIG_LABEL_LINE_WITH_WORD_RE = re.compile(
    r"^\s*(?:图|Figure|Fig\.?|figure|fig\.?)\s*\{\s*#(?P<id>fig-[A-Za-z0-9][A-Za-z0-9_-]*)\s*(?P<attrs>[^}]*)\}\s*$",
    re.IGNORECASE,
)
_TBL_LABEL_LINE_WITH_WORD_RE = re.compile(
    r"^\s*(?:表格|表|Table|table)\s*\{\s*#(?P<id>tbl-[A-Za-z0-9][A-Za-z0-9_-]*)\s*(?P<attrs>[^}]*)\}\s*$",
    re.IGNORECASE,
)

# Some model outputs misuse Quarto label syntax `{#tbl-...}` / `{#fig-...}` / `{#eq-...}`
# as inline references inside prose (e.g. `表{#tbl-x}...`). Quarto expects inline
# references to be `@tbl-x` / `@fig-x` / `@eq-x`.
_INLINE_XREF_MISUSE_RE = re.compile(
    r"""(?P<prefix>(?:
        表格|表|图表|图|公式|方程|式|
        \b(?:table|figure|fig\.?|equation|eq\.?)\b
    ))\s*
    (?P<open>[\(（\[【]\s*)?
    \{\s*\#(?P<id>(?:tbl|fig|eq)-[A-Za-z0-9][A-Za-z0-9_-]*)\s*\}
    (?P<close>[\)）\]】])?""",
    re.IGNORECASE | re.VERBOSE,
)
_INLINE_XREF_MISUSE_RE_2 = re.compile(
    r"""(?P<prefix>(?:
        表格|表|图表|图|公式|方程|式|
        \b(?:table|figure|fig\.?|equation|eq\.?)\b
    ))\s*
    (?P<open>[\(（\[【]\s*)?
    \{\s*\#(?P<id>(?:tbl|fig|eq)-[A-Za-z0-9][A-Za-z0-9_-]*)\s*\}\s*
    (?P<close>[\)）\]】])?""",
    re.IGNORECASE | re.VERBOSE,
)
_PAREN_ONLY_XREF_MISUSE_RE = re.compile(
    r"""(?P<open>[\(（\[【])\s*
    \{\s*\#(?P<id>(?:tbl|fig|eq)-[A-Za-z0-9][A-Za-z0-9_-]*)\s*\}\s*
    (?P<close>[\)）\]】])""",
    re.VERBOSE,
)
_XREF_ID_RE = r"(?:tbl|fig|eq|sec)-[A-Za-z0-9][A-Za-z0-9_-]*"
_XREF_SPACE_AFTER_RE = re.compile(rf"(@{_XREF_ID_RE})(?=[\u4e00-\u9fff])")
_XREF_PREFIX_BEFORE_TOKEN_RE = re.compile(
    rf"(?<![A-Za-z0-9_])(?:"
    rf"表格|表|图表|图|公式|方程|式|"
    rf"table|figure|fig\.?|equation|eq\.?"
    rf")\s*[:：]?\s*(?=@{_XREF_ID_RE})",
    re.IGNORECASE,
)
_TBL_CAPTION_PREFIX_RE = re.compile(
    r"^\s*(?P<prefix>表|table)\s*(?P<num>\d+)?\s*[:：]\s*(?P<cap>.+?)\s*\{\s*#(?P<id>tbl-[A-Za-z0-9][A-Za-z0-9_-]*)\s*\}\s*(?P<tail>\[.*?\])?\s*$",
    re.IGNORECASE,
)
_TBL_CAPTION_COLON_RE = re.compile(
    r"^\s*:\s*(?P<cap>.+?)\s*\{\s*#(?P<id>tbl-[A-Za-z0-9][A-Za-z0-9_-]*)\s*\}\s*(?P<tail>\[.*?\])?\s*$"
)


def _normalize_table_caption_line(line: str) -> Optional[str]:
    """Normalize common table caption lines to Quarto's `: ... {#tbl-id}` form.

    Also strips manual numbering like `表3:` / `Table 3:`; Quarto handles numbering.
    """

    s = str(line or "").rstrip()
    if not s.strip():
        return None

    m_colon = _TBL_CAPTION_COLON_RE.match(s)
    if m_colon:
        cap = (m_colon.group("cap") or "").strip()
        tbl_id = (m_colon.group("id") or "").strip()
        tail = (m_colon.group("tail") or "").strip()
        tail_part = f" {tail}" if tail else ""
        return f": {cap} {{#{tbl_id}}}{tail_part}"

    m_pref = _TBL_CAPTION_PREFIX_RE.match(s)
    if m_pref:
        cap = (m_pref.group("cap") or "").strip()
        tbl_id = (m_pref.group("id") or "").strip()
        tail = (m_pref.group("tail") or "").strip()
        tail_part = f" {tail}" if tail else ""
        return f": {cap} {{#{tbl_id}}}{tail_part}"

    return None


_TBL_LABEL_ONLY_RE = re.compile(
    r"^\s*\{\s*#(?P<id>tbl-[A-Za-z0-9][A-Za-z0-9_-]*)\s*(?P<attrs>[^}]*)\}\s*$"
)
_TBL_CAPTION_ID_RE = re.compile(r"\{\s*#(?P<id>tbl-[A-Za-z0-9][A-Za-z0-9_-]*)\s*\}")
_TBL_STRONG_CAPTION_WITH_ATTR_RE = re.compile(
    r"^\s*\*\*(?P<inner>.+?)\*\*\s*(?P<attr>\{\s*#tbl-[A-Za-z0-9][A-Za-z0-9_-]*\s*\}(?:\s*\[[^\]]+\])?)\s*$"
)


def _normalize_table_caption_line_loose(line: str) -> Optional[str]:
    """Normalize common caption lines (including bold wrappers) into `: ... {#tbl-id}`."""

    direct = _normalize_table_caption_line(line)
    if direct is not None:
        return direct

    s = str(line or "").rstrip()
    m = _TBL_STRONG_CAPTION_WITH_ATTR_RE.match(s)
    if m:
        inner = (m.group("inner") or "").strip()
        attr = (m.group("attr") or "").strip()
        merged = f"{inner}{attr}"
        merged_norm = _normalize_table_caption_line(merged)
        if merged_norm is not None:
            return merged_norm
        m_id = _TBL_CAPTION_ID_RE.search(attr)
        if m_id and inner:
            return f": {inner} {{#{m_id.group('id')}}}"

    return None


_FIG_LABEL_ONLY_RE = re.compile(
    r"^\s*\{\s*#(?P<id>fig-[A-Za-z0-9][A-Za-z0-9_-]*)\s*(?P<attrs>[^}]*)\}\s*$"
)
_FIG_ATTR_RE = re.compile(
    r"\{\s*#(?P<id>fig-[A-Za-z0-9][A-Za-z0-9_-]*)\s*(?P<attrs>[^}]*)\}"
)
_FIG_CAPTION_HINT_RE = re.compile(r"^\s*\*{0,2}\s*(?:图|figure|fig\.?)", re.IGNORECASE)
_FIG_CAPTION_PREFIX_STRIP_RE = re.compile(
    r"^\s*(?:图|figure|fig\.?)\s*(?:\d+)?\s*[:：]\s*",
    re.IGNORECASE,
)
_IMAGE_LINE_RE = re.compile(
    r"^(?P<indent>\s*)!\[(?P<alt>[^\]]*)\]\((?P<target>[^)]*)\)\s*(?P<attr>\{[^}]*\})?\s*$"
)


def _normalize_figure_caption_line(line: str) -> Optional[tuple[str, str, str]]:
    """Parse a figure caption-like line that carries a `{#fig-...}` attribute.

    Returns `(caption, fig_id, extra_attrs)` if the line looks like a caption.
    """

    s = (line or "").strip()
    if not s:
        return None
    if not _FIG_CAPTION_HINT_RE.match(s):
        return None

    m = _FIG_ATTR_RE.search(s)
    if not m:
        return None

    fig_id = (m.group("id") or "").strip()
    extra_attrs = (m.group("attrs") or "").strip()

    # Remove the `{#fig-... ...}` chunk, then strip wrappers like `**...**`.
    s2 = (s[: m.start()] + s[m.end() :]).strip()
    if s2.startswith("**") and s2.endswith("**") and len(s2) > 4:
        s2 = s2[2:-2].strip()

    # Strip manual numbering like `图1:` / `Figure 1:`; Quarto handles numbering.
    s2 = _FIG_CAPTION_PREFIX_STRIP_RE.sub("", s2).strip()
    if not s2:
        return None
    return (s2, fig_id, extra_attrs)


def _merge_attr_list(*, existing: str | None, fig_id: str, extra_attrs: str) -> str:
    def _strip_ids(inner: str) -> str:
        out = re.sub(r"#[A-Za-z0-9][A-Za-z0-9_-]*", "", inner or "")
        out = re.sub(r"\s+", " ", out).strip()
        return out

    inner = ""
    if existing:
        inner = existing.strip()
        if inner.startswith("{") and inner.endswith("}"):
            inner = inner[1:-1].strip()
        inner = _strip_ids(inner)

    extra = _strip_ids(extra_attrs or "")

    parts = [f"#{fig_id}"]
    if inner:
        parts.append(inner)
    if extra and extra not in inner:
        parts.append(extra)
    return "{" + " ".join([p for p in parts if p]).strip() + "}"


def _rewrite_image_line(
    *,
    image_line: str,
    caption: str | None,
    fig_id: str,
    extra_attrs: str,
) -> str:
    m = _IMAGE_LINE_RE.match(image_line or "")
    if not m:
        return image_line

    indent = m.group("indent") or ""
    alt = m.group("alt") or ""
    target = m.group("target") or ""
    existing_attr = m.group("attr")

    new_alt = alt
    if caption is not None and str(caption).strip():
        new_alt = str(caption).strip()
    if not new_alt.strip():
        base = fig_id
        if base.startswith("fig-"):
            base = base[len("fig-") :]
        base = base.replace("_", " ").replace("-", " ").strip()
        new_alt = base[:1].upper() + base[1:] if base else "Figure"

    merged_attr = _merge_attr_list(
        existing=existing_attr, fig_id=fig_id, extra_attrs=extra_attrs
    )
    return f"{indent}![{new_alt}]({target}){merged_attr}"


def normalize_figures_for_pandoc(md: str) -> str:
    """Normalize common figure label/caption mistakes outside code fences.

    Fixes:
    - Caption line (e.g. `图1: ... {#fig-x}`) separated from the image -> merge into
      `![caption](...){#fig-x ...}`.
    - Standalone `{#fig-x}` label line -> attach to nearest adjacent image.
    """

    parts = _split_fenced_blocks(md)
    out_parts: List[str] = []

    for is_fenced, text, lang in parts:
        if is_fenced:
            fence_lang = f"{lang}" if lang else ""
            out_parts.append(f"```{fence_lang}\n{text}\n```")
            continue

        lines = (text or "").splitlines()
        out_lines: List[str] = []
        i = 0

        def _find_prev_nonblank_idx() -> Optional[int]:
            for idx in range(len(out_lines) - 1, -1, -1):
                if out_lines[idx].strip():
                    return idx
            return None

        def _next_nonblank_idx(start: int) -> Optional[int]:
            j = start
            while j < len(lines) and not (lines[j] or "").strip():
                j += 1
            return j if j < len(lines) else None

        while i < len(lines):
            line = lines[i]

            # Case 1: caption line before an image.
            cap = _normalize_figure_caption_line(line)
            if cap is not None:
                nxt = _next_nonblank_idx(i + 1)
                if nxt is not None and _IMAGE_LINE_RE.match(lines[nxt] or ""):
                    caption, fig_id, extra_attrs = cap
                    out_lines.append(
                        _rewrite_image_line(
                            image_line=lines[nxt],
                            caption=caption,
                            fig_id=fig_id,
                            extra_attrs=extra_attrs,
                        )
                    )
                    i = nxt + 1
                    continue
                # Orphan caption-like line: strip the raw label so it won't leak into docx.
                caption, fig_id, _extra_attrs = cap
                out_lines.append(f"<!-- orphan_fig_caption: {fig_id} -->")
                out_lines.append(caption)
                i += 1
                continue

            # Case 2: image line, possibly followed by caption/label.
            if _IMAGE_LINE_RE.match(line or ""):
                nxt = _next_nonblank_idx(i + 1)
                if nxt is not None:
                    cap2 = _normalize_figure_caption_line(lines[nxt])
                    if cap2 is not None:
                        caption, fig_id, extra_attrs = cap2
                        out_lines.append(
                            _rewrite_image_line(
                                image_line=line,
                                caption=caption,
                                fig_id=fig_id,
                                extra_attrs=extra_attrs,
                            )
                        )
                        i = nxt + 1
                        continue

                    m_lbl = _FIG_LABEL_ONLY_RE.match(lines[nxt] or "")
                    if m_lbl:
                        fig_id = m_lbl.group("id")
                        extra_attrs = (m_lbl.group("attrs") or "").strip()
                        out_lines.append(
                            _rewrite_image_line(
                                image_line=line,
                                caption=None,
                                fig_id=fig_id,
                                extra_attrs=extra_attrs,
                            )
                        )
                        i = nxt + 1
                        continue

                m_img = _IMAGE_LINE_RE.match(line or "")
                if m_img:
                    alt = m_img.group("alt") or ""
                    attr = m_img.group("attr") or ""
                    if not alt.strip():
                        m_id = _FIG_ATTR_RE.search(attr)
                        if m_id:
                            out_lines.append(
                                _rewrite_image_line(
                                    image_line=line,
                                    caption=None,
                                    fig_id=m_id.group("id"),
                                    extra_attrs=(m_id.group("attrs") or "").strip(),
                                )
                            )
                            i += 1
                            continue
                out_lines.append(line)
                i += 1
                continue

            # Case 3: standalone fig label line after an image (possibly separated by blanks).
            m_lbl2 = _FIG_LABEL_ONLY_RE.match(line or "")
            if m_lbl2:
                fig_id = m_lbl2.group("id")
                extra_attrs = (m_lbl2.group("attrs") or "").strip()
                prev_idx = _find_prev_nonblank_idx()
                if prev_idx is not None and _IMAGE_LINE_RE.match(
                    out_lines[prev_idx] or ""
                ):
                    out_lines[prev_idx] = _rewrite_image_line(
                        image_line=out_lines[prev_idx],
                        caption=None,
                        fig_id=fig_id,
                        extra_attrs=extra_attrs,
                    )
                    i += 1
                    continue

                # If we can't attach safely, keep it but hide from docx output.
                out_lines.append(f"<!-- orphan_fig_label: {fig_id} -->")
                i += 1
                continue

            out_lines.append(line)
            i += 1

        out_parts.append("\n".join(out_lines).rstrip())

    return "\n".join(out_parts).strip() + "\n"


_CH_RE = re.compile(r"[\u4e00-\u9fff]")


def _derive_caption_from_intro_line(line: str) -> Optional[str]:
    """Derive a short table caption from a lead-in line like '...如下表所示：'."""

    s = (line or "").strip()
    if not s:
        return None

    # Only use strong signals to avoid rewriting arbitrary paragraphs.
    has_table_hint = ("表" in s) or ("table" in s.lower())
    ends_like_intro = s.endswith(
        ("：", ":", "如下表所示。", "如下表所示.", "如下表所示")
    )
    if not (has_table_hint and ends_like_intro):
        return None

    # Strip trailing citations and colon-like punctuation.
    s = re.sub(r"\s*\[[^\]]*?@[^\]]*?\]\s*$", "", s).strip()
    s = s.rstrip("：:").strip()

    # Remove common lead-in phrases.
    zh_phrases = [
        "如下表所示",
        "如下表",
        "下表所示",
        "见下表",
        "参见下表",
        "如下表给出",
        "如下表列出",
    ]
    for p in zh_phrases:
        s = s.replace(p, "")

    en_phrases = [
        "as shown in the table below",
        "shown in the table below",
        "in the table below",
        "in the following table",
        "shown below",
    ]
    s_lc = s.lower()
    for p in en_phrases:
        if p in s_lc:
            # Best-effort removal while preserving original casing around it.
            s = re.sub(re.escape(p), "", s, flags=re.IGNORECASE)
            s_lc = s.lower()

    s = s.strip(" ，,。.;；")
    if len(s) < 2:
        return None
    return s


def normalize_quarto_crossrefs(md: str) -> str:
    """Normalize common Quarto crossref mistakes outside code fences.

    Fixes:
    - Equation labels that appear on their own line after a display math block.
      Quarto expects the label to be on the same line as the closing `$$`.
    - Table captions written as `表: ... {#tbl-x}` -> `: ... {#tbl-x}`.
     - Inline xref misuses like `表{#tbl-x}` / `图{#fig-x}` / `公式{#eq-x}` -> `@tbl-x` / `@fig-x` / `@eq-x`.
    """

    parts = _split_fenced_blocks(md)
    out_parts: List[str] = []

    for is_fenced, text, lang in parts:
        if is_fenced:
            fence_lang = f"{lang}" if lang else ""
            out_parts.append(f"```{fence_lang}\n{text}\n```")
            continue

        lines = (text or "").splitlines()
        out_lines: List[str] = []
        in_display_math = False
        pending_eq_label: str = ""

        def _find_prev_nonblank_idx() -> Optional[int]:
            for idx in range(len(out_lines) - 1, -1, -1):
                if out_lines[idx].strip():
                    return idx
            return None

        def _rewrite_inline_xrefs(line: str) -> str:
            # Skip Quarto captions like `: ... {#tbl-x}`.
            if str(line or "").lstrip().startswith(":"):
                return line

            def _looks_like_link_or_image_attr(text: str, start_idx: int) -> bool:
                # Avoid touching `{#fig-x}` used as an attribute after links/images.
                j = start_idx - 1
                while j >= 0 and text[j].isspace():
                    j -= 1
                return j >= 0 and text[j] in (")", "]")

            def _sub_one(text: str, pattern: re.Pattern[str]) -> str:
                def _repl(m: re.Match[str]) -> str:
                    if _looks_like_link_or_image_attr(text, m.start()):
                        return m.group(0)
                    xref_id = (m.group("id") or "").strip()
                    # Keep a space if the original match had trailing whitespace.
                    suffix = " " if m.group(0).endswith(" ") else ""
                    return f"@{xref_id}{suffix}"

                return pattern.sub(_repl, text)

            out = str(line or "")
            out = _sub_one(out, _INLINE_XREF_MISUSE_RE)
            out = _sub_one(out, _INLINE_XREF_MISUSE_RE_2)
            out = _sub_one(out, _PAREN_ONLY_XREF_MISUSE_RE)
            # If a word like `表` / `Table` is placed before a correct xref token
            # (`@tbl-x` / `@fig-x` / `@eq-x`), strip the word and keep the token only.
            out = _XREF_PREFIX_BEFORE_TOKEN_RE.sub("", out)
            # If the xref got glued to the next word (common in Chinese), add a space.
            out = _XREF_SPACE_AFTER_RE.sub(r"\1 ", out)
            return out

        _EQ_LABEL_INLINE_RE = re.compile(
            r"\{\s*#(?P<id>eq-[A-Za-z0-9][A-Za-z0-9_-]*)\s*(?P<attrs>[^}]*)\}"
        )

        def _extract_eq_label(text: str) -> tuple[str, str]:
            """Extract (cleaned_text, label) where label is like `{#eq-... ...}`."""

            s = str(text or "")
            m = _EQ_LABEL_INLINE_RE.search(s)
            if not m:
                return s, ""
            label = m.group(0).strip()
            cleaned = (s[: m.start()] + s[m.end() :]).rstrip()
            # Preserve leading indentation inside math blocks.
            prefix_spaces = re.match(r"^\s*", s).group(0) if s else ""
            cleaned = prefix_spaces + cleaned.lstrip()
            return cleaned, label

        def _split_delim_tail(line: str) -> tuple[str, str]:
            """Split a `$$...` delimiter line into (delim, tail_after_delim)."""

            s = str(line or "")
            i = s.find("$$")
            if i < 0:
                return s, ""
            return s[: i + 2], s[i + 2 :]

        def _render_close_line(base: str, label: str) -> str:
            base2 = str(base or "").rstrip()
            lbl = str(label or "").strip()
            if not lbl:
                return base2
            if lbl in base2:
                return base2
            return f"{base2} {lbl}".rstrip()

        def _handle_display_math_delim_line(line: str, *, opening: bool) -> List[str]:
            """Normalize delimiter lines like `$$` / `$$ {#eq-x}` / `$$text...`."""

            nonlocal pending_eq_label
            indent = re.match(r"^\s*", str(line or "")).group(0)
            delim, tail = _split_delim_tail(line)
            tail_s = str(tail or "")
            tail_l = tail_s.lstrip()
            out: List[str] = []

            if opening:
                # If a label is mistakenly attached to the opening delimiter, move it
                # to the closing delimiter (Quarto expects it there).
                if tail_l.startswith("{"):
                    cleaned_tail, label = _extract_eq_label(tail_l)
                    if label and not pending_eq_label:
                        pending_eq_label = label
                    # Anything beyond the attribute becomes the first content line.
                    remainder = cleaned_tail.strip()
                    out.append(f"{indent}$$".rstrip())
                    if remainder:
                        out.append(f"{indent}{remainder}".rstrip())
                    return out

                # If content is glued to the opening delimiter (rare), split it.
                remainder = tail_s.strip()
                out.append(f"{indent}$$".rstrip())
                if remainder:
                    out.append(f"{indent}{remainder}".rstrip())
                return out

            # closing delimiter
            close_line = _render_close_line(f"{indent}$$", pending_eq_label)
            pending_eq_label = ""

            # If extra text is glued to the closing delimiter, split it onto the next line.
            remainder = ""
            if tail_l.startswith("{"):
                # Keep the first attribute block on the closing delimiter line.
                j = tail_l.find("}")
                if j >= 0:
                    attr = tail_l[: j + 1].strip()
                    close_line = _render_close_line(close_line, attr)
                    remainder = tail_l[j + 1 :].strip()
                else:
                    # Unbalanced; just keep it as-is on a separate line.
                    remainder = tail_l.strip()
            else:
                remainder = tail_s.strip()

            out.append(close_line.rstrip())
            if remainder:
                out.append(f"{indent}{remainder}".rstrip())
            return out

        for line in lines:
            s_strip = str(line or "").strip()

            # Normalize display-math blocks to ensure equation labels are attached
            # to the closing `$$` line and delimiter lines don't glue to prose.
            if in_display_math:
                if s_strip.startswith("$$"):
                    out_lines.extend(
                        _handle_display_math_delim_line(line, opening=False)
                    )
                    in_display_math = False
                    continue

                cleaned, label = _extract_eq_label(line)
                if label and not pending_eq_label:
                    pending_eq_label = label
                    line = cleaned
                out_lines.append(str(line or "").rstrip())
                continue

            if s_strip.startswith("$$"):
                # One-line display math: `$$ ... $$ ...`
                if str(line or "").count("$$") >= 2:
                    raw = str(line or "")
                    first = raw.find("$$")
                    second = raw.find("$$", first + 2)
                    if second > first:
                        before = raw[: first + 2]
                        math = raw[first + 2 : second]
                        after = raw[second + 2 :]

                        if _EQ_LABEL_INLINE_RE.search(after):
                            out_lines.append(raw.rstrip())
                            continue

                        math2, label = _extract_eq_label(math)
                        if label:
                            out_lines.append(
                                f"{before}{math2}$$ {label}{after}".rstrip()
                            )
                            continue

                    out_lines.append(raw.rstrip())
                    continue

                # Multi-line display math opener (possibly glued to content).
                out_lines.extend(_handle_display_math_delim_line(line, opening=True))
                in_display_math = True
                continue

            tbl_cap = _normalize_table_caption_line(line)
            if tbl_cap is not None:
                out_lines.append(tbl_cap)
                continue

            m_fig_word = _FIG_LABEL_LINE_WITH_WORD_RE.match(line or "")
            if m_fig_word:
                attrs = (m_fig_word.group("attrs") or "").strip()
                attrs_part = f" {attrs}" if attrs else ""
                line = f"{{#{m_fig_word.group('id')}{attrs_part}}}"

            m_tbl_word = _TBL_LABEL_LINE_WITH_WORD_RE.match(line or "")
            if m_tbl_word:
                attrs = (m_tbl_word.group("attrs") or "").strip()
                attrs_part = f" {attrs}" if attrs else ""
                line = f"{{#{m_tbl_word.group('id')}{attrs_part}}}"

            # Some outputs put an equation label on a standalone line but prepend a word
            # like `公式{#eq-x}`. Normalize it back to a pure label line so we can attach
            # it to the preceding `$$` closer.
            m_eq_word = _EQ_LABEL_LINE_WITH_WORD_RE.match(line)
            if m_eq_word:
                line = f"{{#{m_eq_word.group('id')}}}"

            m_eq = _EQ_LABEL_LINE_RE.match(line)
            if m_eq:
                eq_id = m_eq.group(1)
                prev_idx = _find_prev_nonblank_idx()
                if prev_idx is not None:
                    prev = out_lines[prev_idx].rstrip()
                    # Attach only to a display-math closer (most commonly a lone `$$`).
                    if prev == "$$" or prev.endswith("$$"):
                        if f"{{#{eq_id}}}" not in prev:
                            out_lines[prev_idx] = f"{prev} {{#{eq_id}}}"
                        continue

                # Fallback: prevent raw label leakage in docx.
                out_lines.append(f"<!-- orphan_eq_label: {eq_id} -->")
                continue

            out_lines.append(_rewrite_inline_xrefs(line))

        out_parts.append("\n".join(out_lines))

    return "\n".join(out_parts).strip() + "\n"


_PIPE_TABLE_SEP_CELL_RE = re.compile(r"^:?-{3,}:?$")
_PANDOC_CITE_TOKEN_RE = re.compile(r"@([A-Za-z_][A-Za-z0-9_:\-\.]*)")
_PANDOC_CITE_BRACKET_RE = re.compile(r"\s*\[[^\]]*?@[^\]]*?\]\s*")


def normalize_section_crossrefs(md: str) -> str:
    """Normalize common section crossref mistakes outside code fences.

    Best practice in Quarto is to label headings with `{#sec-...}` and refer to them
    using `@sec-...`. Some model outputs incorrectly emit citation-like fragments
    such as `[\\@4.2]` or `\\@3.3` (attempting to refer to sections by number).

    This function rewrites section-number refs like `@4.2` / `\@4.2` / `[\\@4.2]`
    into `@sec-4-2` so they become valid Quarto cross-references.
    """

    parts = _split_fenced_blocks(md)
    out: List[str] = []

    # Match section-number refs like 4.2 / 3.3.1 (must contain at least one dot).
    _SEC_NUM_RE = r"(?P<num>\d+(?:\.\d+)+)"
    bracket_re = re.compile(rf"\[\s*\\+@{_SEC_NUM_RE}\s*\]")
    bare_re = re.compile(rf"(?<![A-Za-z0-9_])\\*@{_SEC_NUM_RE}")

    def _to_sec(m: re.Match[str]) -> str:
        num = m.group("num")
        return "@sec-" + num.replace(".", "-")

    for is_fenced, text, lang in parts:
        if is_fenced:
            fence_lang = f"{lang}" if lang else ""
            out.append(f"```{fence_lang}\n{text}\n```")
            continue

        t = text or ""
        t = bracket_re.sub(_to_sec, t)
        t = bare_re.sub(_to_sec, t)
        out.append(t)

    return "\n".join(out).strip() + "\n"


def _is_pipe_table_separator(line: str) -> bool:
    s = (line or "").strip()
    if not s:
        return False
    if "|" not in s:
        return False
    inner = s.strip("|")
    cells = [c.strip() for c in inner.split("|")]
    if len(cells) < 2:
        return False
    return all(bool(_PIPE_TABLE_SEP_CELL_RE.match(c or "")) for c in cells)


def _extract_cite_groups(line: str) -> List[List[str]]:
    groups: List[List[str]] = []
    for m in re.finditer(r"\[[^\]]*?@[^\]]*?\]", line or ""):
        token_ids = []
        for m2 in _PANDOC_CITE_TOKEN_RE.finditer(m.group(0)):
            token_ids.append(m2.group(1))
        if token_ids:
            groups.append(token_ids)
    return groups


def _strip_citations_from_table_line(line: str) -> str:
    # Remove bracketed citations like ` [@src_x]` / ` [@a; @b]`.
    out = re.sub(r"\s*\[[^\]]*?@[^\]]*?\]", "", line or "")
    return out.rstrip()


def normalize_tables_for_pandoc(md: str) -> str:
    """Normalize pipe tables for reliable Quarto/Pandoc docx output.

    Fixes:
    - Dedent pipe tables that accidentally end up inside list indentation.
    - Strip trailing whitespace (including hard line-break `  `) on table lines.
    - If a table repeats the same citation group in its rows, hoist citations to a
      single paragraph placed after the entire table.
    """

    parts = _split_fenced_blocks(md)
    out_parts: List[str] = []

    for is_fenced, text, lang in parts:
        if is_fenced:
            fence_lang = f"{lang}" if lang else ""
            out_parts.append(f"```{fence_lang}\n{text}\n```")
            continue

        lines = (text or "").splitlines()
        out_lines: List[str] = []
        i = 0

        def _find_prev_nonblank_idx() -> Optional[int]:
            for idx in range(len(out_lines) - 1, -1, -1):
                if out_lines[idx].strip():
                    return idx
            return None

        def _trim_trailing_blank_lines(max_blanks: int = 1) -> None:
            blanks = 0
            for idx in range(len(out_lines) - 1, -1, -1):
                if out_lines[idx].strip():
                    break
                blanks += 1
            while blanks > max_blanks and out_lines:
                if out_lines[-1].strip():
                    break
                out_lines.pop()
                blanks -= 1

        while i < len(lines):
            line = lines[i]
            nxt = lines[i + 1] if i + 1 < len(lines) else ""

            # Pandoc pipe tables may omit outer pipes, e.g. `a | b` + `---|---`.
            if ("|" in (line or "")) and _is_pipe_table_separator(nxt):
                # Capture a full pipe table block.
                j = i
                table_lines: List[str] = []
                while j < len(lines):
                    cur = lines[j]
                    if not cur.strip():
                        break
                    if "|" not in cur:
                        break
                    table_lines.append(cur.rstrip())
                    j += 1

                # Dedent the table (avoid tables nested in list indentation).
                indents = [
                    len(t) - len(t.lstrip(" ")) for t in table_lines if t.strip()
                ]
                min_indent = min(indents) if indents else 0
                table_lines = [t[min_indent:].rstrip() for t in table_lines]

                # Look behind for a caption line placed BEFORE the table.
                caption_before_norm: Optional[str] = None
                caption_before_idx: Optional[int] = None
                prev_idx = _find_prev_nonblank_idx()
                if prev_idx is not None:
                    cap_norm = _normalize_table_caption_line_loose(out_lines[prev_idx])
                    if cap_norm is not None:
                        caption_before_norm = cap_norm
                        caption_before_idx = prev_idx

                # Look ahead for a table caption line, allowing blank lines in-between.
                # Best practice: caption must immediately follow the table.
                k = j
                while k < len(lines) and not (lines[k] or "").strip():
                    k += 1
                caption_norm: Optional[str] = None
                caption_idx: Optional[int] = None
                if k < len(lines):
                    caption_norm = _normalize_table_caption_line_loose(lines[k])
                    if caption_norm is not None:
                        caption_idx = k

                # Some model outputs put the table label on its own line `{#tbl-x}`.
                label_only_id: Optional[str] = None
                label_idx: Optional[int] = None
                if caption_norm is None and k < len(lines):
                    m_lbl = _TBL_LABEL_ONLY_RE.match(lines[k] or "")
                    if m_lbl:
                        label_only_id = m_lbl.group("id")
                        label_idx = k

                # Prefer caption-after, else caption-before, else synthesize from label-only.
                if caption_norm is not None:
                    # Drop the misplaced caption-before to avoid duplicates.
                    if caption_before_idx is not None:
                        out_lines.pop(caption_before_idx)
                        _trim_trailing_blank_lines(max_blanks=1)
                elif caption_before_norm is not None:
                    caption_norm = caption_before_norm
                    if caption_before_idx is not None:
                        out_lines.pop(caption_before_idx)
                        _trim_trailing_blank_lines(max_blanks=1)
                elif label_only_id is not None:
                    prev_text = ""
                    prev_idx2 = _find_prev_nonblank_idx()
                    if prev_idx2 is not None:
                        prev_text = out_lines[prev_idx2]
                    derived = _derive_caption_from_intro_line(prev_text)
                    if derived is None:
                        derived = "表格" if _CH_RE.search(prev_text or "") else "Table"
                    label_only_attrs = (m_lbl.group("attrs") or "").strip()
                    attrs_part = f" {label_only_attrs}" if label_only_attrs else ""
                    caption_norm = f": {derived} {{#{label_only_id}{attrs_part}}}"
                    caption_idx = label_idx

                # Citation hoisting: only if every row uses the same cite group.
                cite_groups: List[List[str]] = []
                cite_ids_in_order: List[str] = []
                for tl in table_lines:
                    for g in _extract_cite_groups(tl):
                        cite_groups.append(g)
                        for cid in g:
                            if cid not in cite_ids_in_order:
                                cite_ids_in_order.append(cid)

                hoist_cites = False
                if cite_groups:
                    g0 = cite_groups[0]
                    if all(g == g0 for g in cite_groups[1:]):
                        hoist_cites = True

                if hoist_cites:
                    table_lines = [
                        _strip_citations_from_table_line(t) for t in table_lines
                    ]

                intro_line: Optional[str] = None
                if caption_norm is not None:
                    m_cap = _TBL_CAPTION_COLON_RE.match(caption_norm)
                    if m_cap:
                        cap_text = (m_cap.group("cap") or "").strip()
                        tbl_id = (m_cap.group("id") or "").strip()

                        prev_idx3 = _find_prev_nonblank_idx()
                        prev_line = (
                            out_lines[prev_idx3] if prev_idx3 is not None else ""
                        )
                        needs_intro = False
                        if prev_idx3 is None:
                            needs_intro = True
                        elif _SECTION_MARKER_RE.search(prev_line):
                            needs_intro = True
                        elif prev_line.lstrip().startswith("#"):
                            needs_intro = True

                        if needs_intro:
                            is_zh = bool(_CH_RE.search(prev_line or cap_text))
                            if is_zh:
                                intro_line = f"@{tbl_id} 总结了{cap_text}。"
                            else:
                                intro_line = f"@{tbl_id} summarizes {cap_text}."

                # Ensure a blank line before table for stable parsing.
                if out_lines:
                    _trim_trailing_blank_lines(max_blanks=1)
                    if out_lines and out_lines[-1].strip() and intro_line is not None:
                        out_lines.append("")

                if intro_line is not None:
                    if out_lines and out_lines[-1].strip():
                        out_lines.append("")
                    out_lines.append(intro_line)
                    out_lines.append("")
                elif out_lines and out_lines[-1].strip():
                    out_lines.append("")

                out_lines.extend(table_lines)

                if caption_norm is not None:
                    out_lines.append(caption_norm)

                if hoist_cites and cite_ids_in_order:
                    out_lines.append("")
                    cite_part = "; ".join(f"@{cid}" for cid in cite_ids_in_order)
                    out_lines.append(f"[{cite_part}]")

                # Ensure a blank line after table (and citations) for stable parsing.
                out_lines.append("")

                # Consume any blank lines between table and caption/label, and the caption/label itself.
                consume_idx = caption_idx
                if consume_idx is None and label_idx is not None:
                    consume_idx = label_idx
                next_i = (consume_idx + 1) if consume_idx is not None else j
                while next_i < len(lines) and not (lines[next_i] or "").strip():
                    next_i += 1
                i = next_i
                continue

            out_lines.append(line)
            i += 1

        out_parts.append("\n".join(out_lines).rstrip())

    return "\n".join(out_parts).strip() + "\n"


_TBL_CAPTION_LINE_RE = re.compile(
    r"^\s*:\s*.+?\{\s*#(?P<id>tbl-[A-Za-z0-9][A-Za-z0-9_-]*)\s*\}.*$"
)
_TBL_REF_ZH_RE = re.compile(r"(?<![A-Za-z0-9_])(?:表格|表)\s*(?P<num>\d+)(?![\d\.])")
_TBL_REF_EN_RE = re.compile(
    r"(?<![A-Za-z0-9_])(?:table|tab\.?)\s*(?P<num>\d+)(?![\d\.])",
    re.IGNORECASE,
)
_XREF_SPACE_BEFORE_RE = re.compile(rf"(?<=[\u4e00-\u9fffA-Za-z0-9])(@{_XREF_ID_RE})")


def normalize_table_number_references(md: str) -> str:
    """Rewrite `表1` / `Table 1`-style references into Quarto `@tbl-...` tokens.

    This relies on the order of table captions in the document: the first table
    caption corresponds to number 1, etc.
    """

    parts = _split_fenced_blocks(md)

    # Collect table ids in order, outside fenced blocks.
    table_ids: List[str] = []
    for is_fenced, text, _lang in parts:
        if is_fenced:
            continue
        for line in (text or "").splitlines():
            m = _TBL_CAPTION_LINE_RE.match(line)
            if m:
                table_ids.append(m.group("id"))

    if not table_ids:
        return (md or "").strip() + "\n"

    def _ref_to_token(num: int) -> Optional[str]:
        if 1 <= num <= len(table_ids):
            return f"@{table_ids[num - 1]}"
        return None

    out_parts: List[str] = []
    for is_fenced, text, lang in parts:
        if is_fenced:
            fence_lang = f"{lang}" if lang else ""
            out_parts.append(f"```{fence_lang}\n{text}\n```")
            continue

        t = text or ""

        def _sub_ref(m: re.Match[str]) -> str:
            try:
                num = int(m.group("num"))
            except Exception:
                return m.group(0)
            tok = _ref_to_token(num)
            return tok if tok is not None else m.group(0)

        t = _TBL_REF_ZH_RE.sub(_sub_ref, t)
        t = _TBL_REF_EN_RE.sub(_sub_ref, t)
        # Ensure spacing around xref tokens in CJK text.
        t = _XREF_SPACE_BEFORE_RE.sub(r" \1", t)
        t = _XREF_SPACE_AFTER_RE.sub(r"\1 ", t)
        out_parts.append(t)

    return "\n".join(out_parts).strip() + "\n"


_FIG_REF_ZH_RE = re.compile(
    r"(?<![A-Za-z0-9_])图\s*(?:[\(（]\s*)?(?P<num>\d+)\s*(?:[\)）]\s*)?(?!(?:\d|\.\d))"
)
_FIG_REF_EN_RE = re.compile(
    r"(?<![A-Za-z0-9_])(?:figure|fig\.?)\s*(?:[\(（]\s*)?(?P<num>\d+)\s*(?:[\)）]\s*)?(?!(?:\d|\.\d))",
    re.IGNORECASE,
)


def normalize_figure_number_references(md: str) -> str:
    """Rewrite `图1` / `Figure 1`-style references into Quarto `@fig-...` tokens.

    This relies on the order of figure labels in the document (best-effort).
    """

    parts = _split_fenced_blocks(md)

    fig_ids: List[str] = []
    for is_fenced, text, _lang in parts:
        if is_fenced:
            continue
        for line in (text or "").splitlines():
            m_img = _IMAGE_LINE_RE.match(line or "")
            if not m_img:
                continue
            attr = m_img.group("attr") or ""
            m_id = _FIG_ATTR_RE.search(attr)
            if m_id:
                fid = m_id.group("id")
                if fid not in fig_ids:
                    fig_ids.append(fid)

    if not fig_ids:
        return (md or "").strip() + "\n"

    def _ref_to_token(num: int) -> Optional[str]:
        if 1 <= num <= len(fig_ids):
            return f"@{fig_ids[num - 1]}"
        return None

    out_parts: List[str] = []
    for is_fenced, text, lang in parts:
        if is_fenced:
            fence_lang = f"{lang}" if lang else ""
            out_parts.append(f"```{fence_lang}\n{text}\n```")
            continue

        t = text or ""

        def _sub_ref(m: re.Match[str]) -> str:
            try:
                num = int(m.group("num"))
            except Exception:
                return m.group(0)
            tok = _ref_to_token(num)
            return tok if tok is not None else m.group(0)

        t = _FIG_REF_ZH_RE.sub(_sub_ref, t)
        t = _FIG_REF_EN_RE.sub(_sub_ref, t)
        t = _XREF_SPACE_BEFORE_RE.sub(r" \1", t)
        t = _XREF_SPACE_AFTER_RE.sub(r"\1 ", t)
        out_parts.append(t)

    return "\n".join(out_parts).strip() + "\n"


_EQ_ATTR_RE = re.compile(
    r"\{\s*#(?P<id>eq-[A-Za-z0-9][A-Za-z0-9_-]*)\s*(?P<attrs>[^}]*)\}"
)
_EQ_REF_ZH_RE = re.compile(
    r"(?<![A-Za-z0-9_])(?:公式|方程|式)\s*(?:[\(（]\s*)?(?P<num>\d+)\s*(?:[\)）]\s*)?(?!(?:\d|\.\d))"
)
_EQ_REF_EN_RE = re.compile(
    r"(?<![A-Za-z0-9_])(?:equation|eq\.?)\s*(?:[\(（]\s*)?(?P<num>\d+)\s*(?:[\)）]\s*)?(?!(?:\d|\.\d))",
    re.IGNORECASE,
)


def normalize_equation_number_references(md: str) -> str:
    """Rewrite `式(1)` / `Eq. (1)`-style references into Quarto `@eq-...` tokens.

    This relies on the order of labeled display equations in the document (best-effort).
    """

    parts = _split_fenced_blocks(md)

    eq_ids: List[str] = []
    for is_fenced, text, _lang in parts:
        if is_fenced:
            continue
        for line in (text or "").splitlines():
            if "$$" not in (line or ""):
                continue
            m = _EQ_ATTR_RE.search(line)
            if m:
                eid = m.group("id")
                if eid not in eq_ids:
                    eq_ids.append(eid)

    if not eq_ids:
        return (md or "").strip() + "\n"

    def _ref_to_token(num: int) -> Optional[str]:
        if 1 <= num <= len(eq_ids):
            return f"@{eq_ids[num - 1]}"
        return None

    out_parts: List[str] = []
    for is_fenced, text, lang in parts:
        if is_fenced:
            fence_lang = f"{lang}" if lang else ""
            out_parts.append(f"```{fence_lang}\n{text}\n```")
            continue

        t = text or ""

        def _sub_ref(m: re.Match[str]) -> str:
            try:
                num = int(m.group("num"))
            except Exception:
                return m.group(0)
            tok = _ref_to_token(num)
            return tok if tok is not None else m.group(0)

        t = _EQ_REF_ZH_RE.sub(_sub_ref, t)
        t = _EQ_REF_EN_RE.sub(_sub_ref, t)
        t = _XREF_SPACE_BEFORE_RE.sub(r" \1", t)
        t = _XREF_SPACE_AFTER_RE.sub(r"\1 ", t)
        out_parts.append(t)

    return "\n".join(out_parts).strip() + "\n"


def normalize_pandoc_citation_literals(md: str) -> str:
    """Prevent Pandoc from treating some literals as citations.

    Pandoc interprets `@key` outside brackets as a citation, and it will also
    treat `@3` as citekey `3` (even though CSL ids rarely start with digits).
    In technical text it's common to write things like `(@3 GHz)` to mean
    "at 3 GHz"; escaping the `@` keeps it literal.
    """

    parts = _split_fenced_blocks(md)
    out: List[str] = []
    for is_fenced, text, lang in parts:
        if is_fenced:
            fence_lang = f"{lang}" if lang else ""
            out.append(f"```{fence_lang}\n{text}\n```")
            continue

        t = text or ""
        # Escape @<digit> so it isn't parsed as a citation.
        # Keep this idempotent: don't re-escape an already escaped `\@`.
        t = re.sub(r"(?<!\\)@(?=\d)", r"\\@", t)
        out.append(t)

    return "\n".join(out).strip() + "\n"
