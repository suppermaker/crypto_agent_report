from __future__ import annotations

from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class CoreInfoChapterMapInput(BaseModel):
    """字段到第二章章节映射工具输入。"""

    model_config = ConfigDict(extra="ignore")

    merged_info: dict[str, Any] = Field(default_factory=dict)


class CoreInfoChapterMapOutput(BaseModel):
    """字段到第二章章节映射工具输出。"""

    model_config = ConfigDict(extra="ignore")

    chapter_patch: dict[str, dict[str, Any]] = Field(default_factory=dict)
