from __future__ import annotations

from typing import Any, Dict, List, Optional, Sequence

from ...core.config import DEFAULT_CONFIG
from ...core.models import default_model
from ...core.prompts import SECTION_SUMMARY_PROMPT
from ...utils.markdown_sections import section_id_from_markdown


def summarize_section(
    section_markdown: str,
    *,
    language: str = "zh",
    cfg: Optional[Dict[str, Any]] = None,
) -> str:
    cfg = {**DEFAULT_CONFIG.__dict__, **(cfg or {})}
    max_chars = int(cfg.get("max_section_summary_input_chars", 6000))
    payload = str(section_markdown or "")[:max_chars]
    msg = default_model.invoke(
        SECTION_SUMMARY_PROMPT + "\n" + f"Language: {language}" + "\n\n" + payload
    )
    return str(getattr(msg, "content", msg) or "").strip()


def build_global_summary(
    *, report_title: str, section_markdown_list: Sequence[str]
) -> str:
    lines: List[str] = [f"Title: {str(report_title or '').strip()}"]
    for md in section_markdown_list:
        sid = section_id_from_markdown(md)
        if sid:
            lines.append(f"- {sid}")
    return "\n".join(lines)
