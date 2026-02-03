from __future__ import annotations

import re
from typing import List

from ..core.states import OutlineNode


_SECTION_ID_RE = re.compile(r"^<!--\s*section_id\s*:\s*([^>]+?)\s*-->\s*$")
_HEADING_RE = re.compile(r"^(#{1,6})\s+(.+?)\s*$")
_HEADING_ATTR_TRAIL_RE = re.compile(r"\s*\{\s*#([^\s}]+)\s*\}\s*$")


def section_id_from_markdown(text: str) -> str:
    for ln in (text or "").splitlines():
        m = _SECTION_ID_RE.match(ln.strip())
        if m:
            return m.group(1).strip()
        if ln.strip():
            break
    return ""


def extract_body_from_wrapped_section(text: str) -> str:
    """Extract the body markdown from a wrapped section.

    Wrapped format:
    - optional leading HTML comment `<!-- section_id: ... -->`
    - a markdown heading line
    - blank line
    - body
    """

    lines = (text or "").splitlines()
    i = 0

    # optional section_id comment
    if i < len(lines) and _SECTION_ID_RE.match(lines[i].strip()):
        i += 1

    # optional heading line
    if i < len(lines) and lines[i].lstrip().startswith("#"):
        i += 1

    # optional single blank line
    if i < len(lines) and not lines[i].strip():
        i += 1

    return "\n".join(lines[i:]).strip() + "\n"


def flatten_outline_ids(tree: List[OutlineNode]) -> List[str]:
    out: List[str] = []

    def walk(nodes: List[OutlineNode]) -> None:
        for n in nodes:
            out.append(n.section_id)
            if n.children:
                walk(list(n.children))

    walk(list(tree or []))
    return out


def flatten_outline(tree: List[OutlineNode]) -> List[OutlineNode]:
    """Flatten outline tree into a list of nodes (depth-first order)."""
    out: List[OutlineNode] = []

    def walk(n: OutlineNode) -> None:
        out.append(n)
        for ch in n.children:
            walk(ch)

    for n in tree or []:
        walk(n)
    return out


def find_node_by_id(tree: List[OutlineNode], section_id: str) -> OutlineNode | None:
    """Find a node in the outline tree by its section_id (BFS)."""
    queue = list(tree or [])
    while queue:
        node = queue.pop(0)
        if node.section_id == section_id:
            return node
        queue.extend(list(node.children or []))
    return None


def markdown_heading(level: int, title: str) -> str:
    lvl = max(1, min(6, int(level or 1)))
    return f"{'#' * lvl} {str(title or '').strip()}".rstrip()


def _quarto_section_anchor_id(section_id: str) -> str:
    sid = str(section_id or "").strip()
    if not sid:
        return ""
    # Convert `4.2` -> `sec-4-2`, keep ASCII.
    cleaned = []
    for ch in sid:
        if ch.isalnum():
            cleaned.append(ch)
        else:
            cleaned.append("-")
    anchor = "sec-" + "".join(cleaned)
    anchor = re.sub(r"-+", "-", anchor).strip("-")
    return anchor


def markdown_heading_with_id(level: int, title: str, *, anchor_id: str) -> str:
    base = markdown_heading(level, title)
    aid = str(anchor_id or "").strip()
    if not aid:
        return base
    # Remove a trailing `{#...}` if present, then apply our canonical id.
    base2 = _HEADING_ATTR_TRAIL_RE.sub("", base).rstrip()
    return f"{base2} {{#{aid}}}".rstrip()


def heading_level_for_outline(*, outline_level: int, report_title: str) -> int:
    """Convert outline level to markdown heading level.

    Best practice for pandoc/docx: if the report has a top-level `# Title`, then
    sections should start at `##`.
    """

    base = 1 if str(report_title or "").strip() else 0
    try:
        lvl = int(outline_level or 1)
    except Exception:
        lvl = 1
    return max(1, min(6, lvl + base))


def wrap_section_markdown(
    *, section_id: str, heading: str, level: int, body: str
) -> str:
    body = (body or "").strip()
    anchor_id = _quarto_section_anchor_id(section_id)
    parts = [
        f"<!-- section_id: {section_id} -->",
        markdown_heading_with_id(level, heading, anchor_id=anchor_id),
        "",
        body,
        "",
    ]
    return "\n".join(parts).strip() + "\n"


def ensure_wrapped_section_heading(
    *, section_markdown: str, heading: str, level: int
) -> str:
    """Ensure a wrapped section has the expected heading line.

    - Keeps the section_id marker as the first line.
    - Rewrites (or inserts) the heading line to the given `heading` and `level`.
    """

    text = str(section_markdown or "").strip() + "\n"
    lines = text.splitlines()
    if not lines:
        return wrap_section_markdown(
            section_id="", heading=heading, level=level, body=""
        )

    out: List[str] = []
    i = 0

    # Keep marker if present.
    section_id = ""
    if i < len(lines) and _SECTION_ID_RE.match(lines[i].strip()):
        marker = lines[i].strip()
        out.append(marker)
        m = _SECTION_ID_RE.match(marker)
        if m:
            section_id = m.group(1).strip()
        i += 1

    anchor_id = _quarto_section_anchor_id(section_id)

    # Skip blank lines after marker.
    while i < len(lines) and not lines[i].strip():
        i += 1

    # If next non-empty is a heading, replace it; otherwise insert a heading.
    if i < len(lines) and _HEADING_RE.match(lines[i].strip()):
        out.append(markdown_heading_with_id(level, heading, anchor_id=anchor_id))
        i += 1
    else:
        out.append(markdown_heading_with_id(level, heading, anchor_id=anchor_id))

    # Ensure one blank line after heading.
    out.append("")

    # Skip any blank lines that were between heading and body.
    while i < len(lines) and not lines[i].strip():
        i += 1

    out.extend(lines[i:])
    return "\n".join(out).strip() + "\n"


def join_report_markdown(*, title: str, sections: List[str]) -> str:
    parts: List[str] = []
    t = str(title or "").strip()
    if t:
        parts.extend([f"# {t}", ""])
    for s in sections:
        s2 = (s or "").strip()
        if s2:
            parts.append(s2)
    return "\n\n".join(parts).strip() + "\n"
