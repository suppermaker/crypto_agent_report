from __future__ import annotations

import hashlib
import json
from typing import Any
from uuid import uuid4


def compute_content_hash(value: bytes | str | dict[str, Any] | list[Any]) -> str:
    if isinstance(value, bytes):
        payload = value
    elif isinstance(value, str):
        payload = value.encode("utf-8")
    else:
        payload = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def generate_report_id(prefix: str = "report") -> str:
    return f"{prefix}_{uuid4().hex}"


def generate_operation_id(prefix: str = "op") -> str:
    return f"{prefix}_{uuid4().hex}"


def generate_version_id(report_id: str, sequence_number: int, content_hash: str) -> str:
    if sequence_number < 0:
        raise ValueError("sequence_number cannot be negative.")
    if not content_hash or len(content_hash) < 12:
        raise ValueError("content_hash must be a sha256-like value.")
    return f"{report_id}_v{sequence_number:08d}_{content_hash[:12]}"
