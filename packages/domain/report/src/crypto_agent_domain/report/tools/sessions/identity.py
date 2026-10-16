from __future__ import annotations

import hashlib
import json


_PLACEHOLDERS = {"default_user", "default_thread", "default_tenant"}


def physical_session_key(scope: str, tenant_id: str, user_id: str, thread_id: str) -> str:
    """Derive an opaque key from a complete trusted execution identity."""
    normalized_scope = str(scope or "").strip()
    values = [str(tenant_id or "").strip(), str(user_id or "").strip(), str(thread_id or "").strip()]
    if not normalized_scope or any(not value for value in values):
        raise ValueError("scope, tenant_id, user_id and thread_id are required for physical session identity")
    if any(value in _PLACEHOLDERS for value in values):
        raise ValueError("placeholder identity is not allowed for physical sessions")
    if any(any(ord(char) < 32 for char in value) for value in [normalized_scope, *values]):
        raise ValueError("control characters are not allowed in physical session identity")
    raw = json.dumps(
        ["physical-session-v1", normalized_scope, *values],
        ensure_ascii=False,
        separators=(",", ":"),
    )
    return f"{normalized_scope}--{hashlib.sha256(raw.encode('utf-8')).hexdigest()}"
