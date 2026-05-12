from __future__ import annotations

from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class StructuredPromptSpec(BaseModel):
    """单个结构化抽取 prompt 的稳定契约。"""

    model_config = ConfigDict(extra="ignore")

    path: str = Field(..., min_length=1)
    prompt: str = Field(..., min_length=1)


class StructuredInfoIssue(BaseModel):
    """记录一次模型输出无法进入结构化结果的原因。"""

    model_config = ConfigDict(extra="ignore")

    stage: str
    prompt_path: str
    chunk_index: int | None = None
    message: str
    raw_preview: str = ""


class StructuredInfoExtractInput(BaseModel):
    """结构化信息抽取工具输入。"""

    model_config = ConfigDict(extra="ignore")

    text_chunks: list[str] = Field(default_factory=list)
    prompts: list[StructuredPromptSpec] = Field(default_factory=list)
    conflict_resolution: bool = True
    max_prompts_per_call: int = Field(default=1, ge=1)


class StructuredInfoExtractOutput(BaseModel):
    """结构化信息抽取工具输出。"""

    model_config = ConfigDict(extra="ignore")

    chunk_results: list[dict[str, Any]] = Field(default_factory=list)
    merged_info: dict[str, Any] = Field(default_factory=dict)
    issues: list[StructuredInfoIssue] = Field(default_factory=list)
