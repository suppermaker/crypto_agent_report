from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field


class ImageSessionReadInput(BaseModel):
    """writer 图片 session 读取工具输入。"""

    model_config = ConfigDict(extra="ignore")

    thread_id: str = Field(..., min_length=1)
    picture_vars: list[str] = Field(default_factory=list)


class ImageSessionReadOutput(BaseModel):
    """writer 图片 session 读取工具输出。"""

    model_config = ConfigDict(extra="ignore")

    context_text: str = ""
    matched_vars: list[str] = Field(default_factory=list)
