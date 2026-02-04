from __future__ import annotations

from langchain_core.messages import HumanMessage

from ...core.models import default_model
from ...core.prompts import REQUIREMENTS_PARSE_PROMPT
from ...core.states import ReportState
from ...utils.structured_output import invoke_structured

from pydantic import BaseModel, Field


class _RequirementsParsed(BaseModel):
    title: str = ""
    audience: str = ""
    language: str = ""
    detail_level: str | None = None
    citation_style: str | None = None
    constraints: list[str] = Field(default_factory=list)


def _extract_user_input_from_messages(state: ReportState) -> str:
    """Extract the last HumanMessage content from state.messages."""
    for msg in reversed(state.messages):
        if isinstance(msg, HumanMessage):
            return str(msg.content or "")
    return ""


def parse_requirements_from_user_input(state: ReportState) -> ReportState:
    """Best-effort: parse natural-language user input into Requirements fields.

    Priority:
    1. Last HumanMessage from state.messages
    2. state.requirements.user_input (fallback)
    3. state.requirements.title (final fallback)
    """
    text = (
        _extract_user_input_from_messages(state)
        or state.requirements.user_input
        or state.requirements.title
        or ""
    ).strip()
    if not text:
        return state

    parsed = invoke_structured(
        default_model,
        schema=_RequirementsParsed,
        prompt=REQUIREMENTS_PARSE_PROMPT + "\n\n" + text,
    )

    title = str(parsed.title or "").strip()
    audience = str(parsed.audience or "").strip()
    language = str(parsed.language or "").strip().lower()
    if language and not (language.startswith("zh") or language.startswith("en")):
        language = ""

    detail_level = str(parsed.detail_level or "").strip().lower()
    if detail_level not in ("brief", "normal", "detailed", "exhaustive"):
        detail_level = ""

    if title:
        state.requirements.title = title
    if audience:
        state.requirements.audience = audience
    if language:
        state.requirements.language = language
    if detail_level:
        state.requirements.detail_level = detail_level

    # citation_style is kept only as a config hint; docx rendering uses pandoc CSL.
    citation_style = str(parsed.citation_style or "").strip().lower()
    if citation_style in ("ieee", "gbt7714", "apa"):
        state.config["citation_style"] = citation_style

    constraints = parsed.constraints
    if isinstance(constraints, list):
        for c in constraints:
            s = str(c or "").strip()
            if s:
                state.requirements.constraints.append(s)

    state.requirements.user_input = text
    return state
