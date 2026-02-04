from __future__ import annotations

from typing import Sequence

from ...core.states import SourceItem


def build_sources_context(
    sources: Sequence[SourceItem],
    allowed_source_ids: Sequence[str],
    *,
    max_sources: int,
    max_content_chars: int,
    prefer_raw_content: bool,
) -> str:
    """Build a compact, LLM-friendly evidence context."""

    allowed = [str(x) for x in allowed_source_ids if str(x)]
    if not allowed:
        return "(no allowed sources)"

    by_id = {s.source_id: s for s in sources}
    picked: list[SourceItem] = [by_id[sid] for sid in allowed if sid in by_id]

    if max_sources > 0:
        picked = picked[:max_sources]

    blocks: list[str] = []
    for s in picked:
        if prefer_raw_content and (s.raw_content or "").strip():
            content = (s.raw_content or "").strip()
        else:
            content = (s.snippet or "").strip()

        if max_content_chars > 0 and len(content) > max_content_chars:
            content = content[:max_content_chars].rstrip() + "..."

        score = float(getattr(s, "score", 0.0))
        blocks.append(
            "\n".join(
                [
                    f"Source ID: {s.source_id}",
                    f"Title: {s.title}",
                    f"URL: {s.url}",
                    f"Score: {score:.3f}",
                    f"Content: {content}",
                ]
            )
        )

    if not blocks:
        return "(allowed sources not found in state.sources)"

    return "\n\n---\n\n".join(blocks)
