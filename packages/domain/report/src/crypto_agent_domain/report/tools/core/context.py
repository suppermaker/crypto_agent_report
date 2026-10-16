from __future__ import annotations

from typing import Any

from pydantic import BaseModel, ConfigDict, Field, model_validator


class FileDescriptor(BaseModel):
    """上游消息中声明的附件引用。"""

    model_config = ConfigDict(extra="allow")

    id: str | None = None
    filename: str | None = None
    type: str | None = None

    @model_validator(mode="after")
    def validate_identity(self) -> "FileDescriptor":
        if not self.id and not self.filename:
            raise ValueError("file descriptor must provide at least one of `id` or `filename`.")
        return self


class ResolvedFileContent(BaseModel):
    """已解析的附件元数据或正文内容。"""

    model_config = ConfigDict(extra="allow")

    id: str | None = None
    filename: str | None = None
    content: str | None = None
    mime_type: str | None = None
    uri: str | None = None


class ToolExecutionContext(BaseModel):
    """传递给所有 report 工具的统一执行上下文。"""

    model_config = ConfigDict(arbitrary_types_allowed=True, extra="allow")

    tenant_id: str | None = None
    thread_id: str | None = None
    report_id: str | None = None
    version_id: str | None = None
    user_id: str | None = None
    allowed_roots: list[str] = Field(default_factory=list)
    message_content: Any = None
    file_list: list[FileDescriptor] = Field(default_factory=list)
    file_content: list[ResolvedFileContent] = Field(default_factory=list)
    state: dict[str, Any] = Field(default_factory=dict)
    configurable: dict[str, Any] = Field(default_factory=dict)
    context_snapshot: dict[str, Any] = Field(default_factory=dict)
    session_store: Any = None
    runtime: Any = None
    metadata: dict[str, Any] = Field(default_factory=dict)
    tool_timeout_seconds: float | None = Field(default=None, gt=0)
    max_tool_calls: int | None = Field(default=None, ge=1)
    idempotency_key: str | None = None

    @classmethod
    def from_mapping(cls, value: dict[str, Any] | "ToolExecutionContext" | None) -> "ToolExecutionContext":
        """把旧 dict 上下文收口成统一对象，便于迁移期兼容现有调用点。"""
        if isinstance(value, ToolExecutionContext):
            return value
        if not value:
            return cls()
        payload = dict(value)
        if "allowed_roots" not in payload and "allowed_paths" in payload:
            payload["allowed_roots"] = payload["allowed_paths"]
        return cls(**payload)

    def as_legacy_dict(self) -> dict[str, Any]:
        """生成旧工具函数可读取的 dict 视图，避免迁移期重复维护两套上下文。"""
        payload = self.model_dump(mode="python")
        if self.session_store is not None:
            payload["session_store"] = self.session_store
        if self.runtime is not None:
            payload["runtime"] = self.runtime
        return payload
