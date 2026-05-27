from __future__ import annotations

import re
import unicodedata
from urllib.parse import quote

from .constants import PLACEHOLDER_IDS
from .errors import LifecycleError
from .types import ErrorCode

_ID_PATTERN = re.compile(r"[A-Za-z0-9_-]")


def _validate_real_id(value: str | None, *, field_name: str, error_code: ErrorCode) -> str:
    normalized = unicodedata.normalize("NFKC", str(value or "")).strip()
    if not normalized:
        raise LifecycleError(error_code, f"{field_name} is required.")
    if _contains_control_character(normalized):
        raise LifecycleError(error_code, f"{field_name} cannot contain control characters.")
    if normalized.lower() in PLACEHOLDER_IDS:
        raise LifecycleError(error_code, f"{field_name} cannot be a placeholder.")
    if not _ID_PATTERN.search(normalized):
        raise LifecycleError(error_code, f"{field_name} must contain an alphanumeric, underscore, or hyphen.")
    return normalized


def validate_thread_id(thread_id: str | None) -> str:
    return _validate_real_id(thread_id, field_name="thread_id", error_code=ErrorCode.INVALID_THREAD)


def validate_user_id(user_id: str | None) -> str:
    normalized = unicodedata.normalize("NFKC", str(user_id or "")).strip()
    if not normalized:
        raise LifecycleError(ErrorCode.UNAUTHENTICATED, "user_id is required.")
    return _validate_real_id(normalized, field_name="user_id", error_code=ErrorCode.PERMISSION_DENIED)


def escape_key_component(value: str) -> str:
    normalized = unicodedata.normalize("NFKC", str(value or "")).strip()
    if not normalized:
        raise ValueError("key component cannot be empty.")
    if _contains_control_character(normalized):
        raise ValueError("key component cannot contain control characters.")
    escaped = quote(normalized, safe="")
    if normalized.startswith(".") or not escaped or "/" in escaped or "\\" in escaped or escaped in {".", ".."}:
        raise ValueError("key component cannot produce a path segment.")
    return escaped


def _contains_control_character(value: str) -> bool:
    return any(unicodedata.category(char).startswith("C") for char in value)
