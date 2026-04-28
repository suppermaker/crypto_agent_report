from __future__ import annotations

from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class ScoreSummaryInput(BaseModel):
    """writer 纯计算章节工具输入。"""

    model_config = ConfigDict(extra="ignore")

    chapter_id: str = Field(..., min_length=1)
    all_data: dict[str, Any] = Field(default_factory=dict)
    state_info: dict[str, Any] = Field(default_factory=dict)


class ScoreSummaryOutput(BaseModel):
    """writer 纯计算章节工具输出。"""

    model_config = ConfigDict(extra="ignore")

    chapter_id: str
    payload: dict[str, Any] = Field(default_factory=dict)
