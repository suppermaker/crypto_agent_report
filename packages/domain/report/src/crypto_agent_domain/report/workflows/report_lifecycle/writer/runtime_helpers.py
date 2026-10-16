from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

from crypto_agent_domain.report.capabilities.dependency_context_tool import (
    build_execution_batches as _build_execution_batches,
    format_dependency_context as _format_dependency_context,
)
from crypto_agent_domain.report.capabilities.image_session_read_tool import build_pictures_context_from_session
from crypto_agent_domain.report.capabilities.writer_artifact_store_tool import (
    init_writer_artifact,
    load_writer_artifact,
    save_writer_artifact,
)
from crypto_agent_domain.report.domain.report_manifest import WRITER_DEFAULT_MAX_CONCURRENCY
from crypto_agent_domain.report.tools.sessions import ToolSessionStore, build_report_image_session_store, scoped_image_session_key



def generate_unique_data_path(thread_id: str, force_clear: bool = False, *, tenant_id: str, user_id: str) -> str:
    return init_writer_artifact(thread_id, force_clear=force_clear, tenant_id=tenant_id, user_id=user_id)


def load_generated_data(path: str) -> dict[str, Any]:
    return load_writer_artifact(path)


def save_generated_data(path: str, payload: dict[str, Any]) -> None:
    save_writer_artifact(path, payload)


def get_writer_max_concurrency() -> int:
    raw_value = os.getenv("REPORT_WRITER_MAX_CONCURRENCY", str(WRITER_DEFAULT_MAX_CONCURRENCY))
    try:
        value = int(raw_value)
    except (TypeError, ValueError) as exc:
        raise ValueError("REPORT_WRITER_MAX_CONCURRENCY must be an integer.") from exc
    if value < 1:
        raise ValueError("REPORT_WRITER_MAX_CONCURRENCY must be greater than or equal to 1.")
    return value


def build_execution_batches(plan: list[dict[str, Any]]) -> list[list[str]]:
    return _build_execution_batches(plan, {})


def format_dependency_context(
    generated_data: dict[str, Any],
    dependency_ids: list[str],
    cache: dict[tuple[str, ...], str] | None = None,
) -> str:
    cache_key = tuple(dependency_ids)
    if cache is not None and cache_key in cache:
        return cache[cache_key]
    context_text = _format_dependency_context(generated_data, dependency_ids)
    if cache is not None:
        cache[cache_key] = context_text
    return context_text


def parse_llm_json(content: str) -> dict[str, Any]:
    content = content.strip()
    import re

    match = re.search(r"```json\s*(.*?)\s*```", content, re.DOTALL)
    if match:
        content = match.group(1)
    start = content.find("{")
    end = content.rfind("}")
    if start != -1 and end != -1:
        content = content[start : end + 1]
    try:
        parsed = json.loads(content)
    except Exception:
        return {}
    return parsed if isinstance(parsed, dict) else {}


def build_pictures_context(
    thread_id: str,
    picture_vars: list[str],
    session_store: ToolSessionStore | None = None,
    *,
    tenant_id: str | None = None,
    user_id: str | None = None,
) -> str:
    if not picture_vars:
        return ""
    active_store = session_store or build_report_image_session_store()
    session_data: dict[str, Any] = {}
    if not tenant_id or not user_id:
        raise ValueError("trusted tenant_id and user_id are required for picture context")
    path = active_store.path_for(scoped_image_session_key(tenant_id, user_id, thread_id))
    if Path(path).exists():
        loaded = json.loads(Path(path).read_text(encoding="utf-8"))
        if not isinstance(loaded, dict):
            raise ValueError(f"image session must contain an object: {path}")
        session_data = loaded
    context_text, _ = build_pictures_context_from_session(session_data, picture_vars)
    return context_text
