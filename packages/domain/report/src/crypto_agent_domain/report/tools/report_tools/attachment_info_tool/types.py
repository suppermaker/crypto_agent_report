from __future__ import annotations

from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class AttachmentInfoInput(BaseModel):
    """附件解析工具输入：当前消息列表与已有附件列表。"""

    model_config = ConfigDict(arbitrary_types_allowed=True, extra="ignore")

    messages: list[Any] = Field(default_factory=list)
    existing_files: list[dict[str, Any]] = Field(default_factory=list)


class AttachmentInfoOutput(BaseModel):
    """附件解析工具输出：全量附件列表、本轮新增附件和解析问题。"""

    model_config = ConfigDict(extra="ignore")

    file_list: list[dict[str, Any]] = Field(default_factory=list)
    current_files: list[dict[str, Any]] = Field(default_factory=list)
    parse_errors: list[str] = Field(default_factory=list)
