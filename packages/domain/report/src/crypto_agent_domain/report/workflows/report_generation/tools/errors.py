from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Mapping, Optional


@dataclass(eq=False)
class ToolError(Exception):
    """
    统一的 Tool 层异常类型，用于封装外部依赖/基础设施错误。

    设计要点：
    - code：机器可读错误码（用于监控与分流）
    - message：简短的人类可读描述
    - details：可选的扩展信息（如原始异常、请求参数等）
    """

    code: str
    message: str
    details: Optional[Mapping[str, Any]] = None

    def __str__(self) -> str:  # noqa: D401
        # 简洁字符串表示，方便日志检索
        base = f"[{self.code}] {self.message}"
        if self.details:
            return f"{base} | details={dict(self.details)}"
        return base


# 一些通用错误码常量（后续可以按需要扩展/细化）
EXTERNAL_TIMEOUT = "EXTERNAL_TIMEOUT"
EXTERNAL_BAD_RESPONSE = "EXTERNAL_BAD_RESPONSE"
EXTERNAL_UNAVAILABLE = "EXTERNAL_UNAVAILABLE"

NOT_FOUND = "NOT_FOUND"
VALIDATION_FAILED = "VALIDATION_FAILED"

RENDER_FAILED = "RENDER_FAILED"
UPLOAD_FAILED = "UPLOAD_FAILED"

