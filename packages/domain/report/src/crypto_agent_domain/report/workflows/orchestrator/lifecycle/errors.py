from __future__ import annotations

import re
from hashlib import sha256
from collections.abc import Mapping
from typing import Any

from .types import ErrorCode

ERROR_DETAIL_ALLOWED_KEYS = frozenset(
    {
        "tool_name",
        "provider",
        "provider_error_code",
        "http_status",
        "operation_id",
        "resource_ref",
        "attempt",
        "section_id",
        "evidence_id",
        "report_id",
        "version_id",
        "gate",
        "error_class",
    }
)

_SENSITIVE_KEY_PATTERN = re.compile(r"(api[_-]?key|token|secret|password|authorization|traceback|stack|content|text)", re.I)
_SENSITIVE_VALUE_PATTERN = re.compile(r"(sk-[A-Za-z0-9]|bearer\s+|token=|api[_-]?key=|-----BEGIN|Traceback\s+\()", re.I)


class LifecycleError(RuntimeError):
    def __init__(
        self,
        error_code: ErrorCode,
        message: str,
        *,
        error_details: Mapping[str, Any] | None = None,
    ) -> None:
        super().__init__(message)
        self.error_code = error_code
        self.error_details = sanitize_error_details(error_details or {})


def sanitize_error_details(raw: Mapping[str, Any]) -> dict[str, str | int | float | bool | None]:
    output: dict[str, str | int | float | bool | None] = {}
    for key, value in raw.items():
        if key not in ERROR_DETAIL_ALLOWED_KEYS:
            raise ValueError(f"error detail key is not allowed: {key}")
        if _SENSITIVE_KEY_PATTERN.search(key):
            raise ValueError(f"error detail key is sensitive: {key}")
        if not isinstance(value, str | int | float | bool | None):
            raise ValueError(f"error detail value must be scalar: {key}")
        if isinstance(value, str) and _SENSITIVE_VALUE_PATTERN.search(value):
            raise ValueError(f"error detail value contains sensitive content: {key}")
        if key == "resource_ref" and isinstance(value, str):
            output[key] = _safe_resource_ref(value)
            continue
        output[key] = value
    return output


def _safe_resource_ref(value: str) -> str:
    if "/" not in value and "\\" not in value and len(value) <= 64:
        return value
    return f"resource_ref:{sha256(value.encode('utf-8')).hexdigest()[:16]}"
