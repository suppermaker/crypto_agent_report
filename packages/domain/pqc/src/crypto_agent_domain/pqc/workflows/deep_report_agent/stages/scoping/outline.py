from __future__ import annotations

from typing import List

from ...core.states import OutlineNode


def render_outline_markdown(tree: List[OutlineNode]) -> str:
    lines: List[str] = []

    def walk(node: OutlineNode, indent: int) -> None:
        prefix = "  " * indent + "- "
        meta = []
        dl = str(getattr(node, "detail_level", "") or "").strip()
        if dl:
            meta.append(f"detail={dl}")
        if node.summary:
            meta.append(node.summary)
        suffix = f" ({'; '.join(meta)})" if meta else ""
        lines.append(f"{prefix}{node.section_id} {node.title}{suffix}")
        for ch in node.children:
            walk(ch, indent + 1)

    for n in tree:
        walk(n, 0)

    return "\n".join(lines) + "\n"
