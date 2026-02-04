from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List, Sequence

from ...core.models import default_model
from ...core.prompts import (
    FACT_REVIEW_PROMPT,
)
from ...core.states import SourceItem
from pydantic import BaseModel, Field

from ...utils.structured_output import invoke_structured


class _IssuesEnvelope(BaseModel):
    issues: List[Dict[str, Any]] = Field(default_factory=list)


@dataclass(frozen=True)
class ReviewResult:
    issues: List[Dict[str, Any]]
    suggested_patch: str = ""


def run_source_alignment_check(
    section_markdown: str,
    *,
    sources: Sequence[SourceItem],
    max_queries: int = 5,
) -> ReviewResult:
    """检查章节事实描述与引用来源是否忠实一致，防止幻觉式引用或随意拼接文献。"""
    payload = {
        "max_queries": max_queries,
        "section": str(section_markdown or ""),
        "sources": [s.model_dump() for s in sources],
    }
    # source_alignment_prompt 明确标注当前用途
    source_alignment_prompt = FACT_REVIEW_PROMPT + "\n\n" + str(payload)
    out = invoke_structured(
        default_model,
        schema=_IssuesEnvelope,
        prompt=source_alignment_prompt,
    )
    return ReviewResult(issues=list(out.issues or []))
