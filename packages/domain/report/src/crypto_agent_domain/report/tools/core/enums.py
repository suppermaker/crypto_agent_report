from __future__ import annotations

from enum import StrEnum


class ToolExposure(StrEnum):
    LLM_PUBLIC = "LLM_PUBLIC"
    INTERNAL_ONLY = "INTERNAL_ONLY"
