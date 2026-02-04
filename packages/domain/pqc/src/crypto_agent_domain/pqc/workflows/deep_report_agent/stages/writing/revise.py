from __future__ import annotations

from typing import Any, Dict, List, Sequence

from ...core.config import DEFAULT_CONFIG
from ...core.models import default_model
from ...core.prompts import SECTION_REVISE_TEXT_PROMPT
from ...core.states import SourceItem
from ..research.source_context import build_sources_context
from ...utils.markdown_sections import (
    ensure_wrapped_section_heading,
    extract_body_from_wrapped_section,
    wrap_section_markdown,
)
from ...utils.markdown_normalize import normalize_markdown_for_pandoc


def revise_section(
    *,
    section_id: str,
    section_heading: str,
    outline_level: int,
    heading_level: int,
    section_markdown: str,
    issues: List[Dict[str, Any]],
    detail_level: str = "normal",
    allowed_source_ids: Sequence[str] = (),
    sources: Sequence[SourceItem] = (),
    language: str = "zh",
    cfg_overrides: Dict[str, Any] | None = None,
    draft_text: str = "",
    assets_prompt: str = "",
) -> str:
    cfg = {**DEFAULT_CONFIG.__dict__, **(cfg_overrides or {})}

    # Backward compatible: allow passing assets_prompt as empty.
    _assets_prompt = str(assets_prompt or "").strip()

    # Allow callers to pass assets via cfg_overrides (best-effort) without changing signature again.
    if not _assets_prompt and bool(cfg.get("inject_assets_in_writing", True)):
        try:
            # If a caller provided a pre-formatted string in config, respect it.
            _assets_prompt = str(cfg.get("assets_prompt_override", "") or "").strip()
        except Exception:
            _assets_prompt = ""

    sources_context = build_sources_context(
        list(sources),
        list(allowed_source_ids),
        max_sources=int(cfg.get("max_sources_in_prompt", 12)),
        max_content_chars=int(cfg.get("max_source_content_chars", 2000)),
        prefer_raw_content=bool(cfg.get("prefer_raw_content", True)),
    )

    payload = {
        "draft": draft_text,
        "issues": issues,
        "detail_level": detail_level,
        "allowed_source_ids": list(allowed_source_ids),
        "sources": sources_context,
        "existing_assets": _assets_prompt,
        "section": {
            "section_id": section_id,
            "heading": section_heading,
            "level": int(outline_level or 1),
            "markdown": section_markdown,
        },
    }

    msg = default_model.invoke(
        SECTION_REVISE_TEXT_PROMPT + "\n\n" + f"Language: {language}\n\n" + str(payload)
    )
    revised_body_raw = str(getattr(msg, "content", msg) or "").strip()
    revised_body = normalize_markdown_for_pandoc(revised_body_raw).strip()

    # Safety net: LLM may violate prompt and output heading lines; strip them to avoid
    # duplicate headers after wrap_section_markdown.
    revised_body = extract_body_from_wrapped_section(revised_body).strip()

    wrapped = wrap_section_markdown(
        section_id=section_id,
        heading=section_heading,
        level=int(heading_level or 1),
        body=revised_body,
    )

    # Some models accidentally change heading level/title; re-enforce wrapper heading.
    return ensure_wrapped_section_heading(
        section_markdown=wrapped,
        heading=section_heading,
        level=int(heading_level or 1),
    )
