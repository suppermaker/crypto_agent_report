from __future__ import annotations

import json
import asyncio
import re
from typing import Any

from crypto_agent_domain.report.tools.sessions import ToolSessionStore
from crypto_agent_domain.report.domain.report_memory import (
    MemoryNamespace,
    ReportMemoryArtifactStore,
)

OFFLOAD_THRESHOLD_BYTES = 2048
MAX_SUMMARY_CHARS = 500


async def store_tool_result(
    tool_call_id: str,
    tool_name: str,
    raw_result: str,
    chapter_id: str,
    thread_id: str,
    session_store: ToolSessionStore,
    chapter_summary_schemas: dict[str, dict[str, Any]] | None = None,
    namespace: MemoryNamespace | None = None,
    object_store: Any = None,
    manifest_store: ToolSessionStore | None = None,
) -> dict[str, Any]:
    """保存单次工具调用结果，返回可写入 state.ctx_artifacts 的条目。"""
    if not re.fullmatch(r"[A-Za-z0-9_.:-]{1,200}", tool_call_id):
        raise ValueError("tool_call_id must be a safe opaque identifier")
    if (namespace is None) != (object_store is None):
        raise ValueError("namespace and object_store must be configured together")
    if object_store is not None and manifest_store is None:
        raise ValueError("authoritative manifest_store is required for remote artifacts")
    entry = {
        "tool_call_id": tool_call_id,
        "tool_name": tool_name,
        "chapter_id": chapter_id,
        "summary": extract_summary(raw_result, chapter_id, chapter_summary_schemas or {}),
        "path": None,
        "inline": True,
    }
    if len(raw_result.encode("utf-8")) >= OFFLOAD_THRESHOLD_BYTES:
        key = f"ctx_artifacts/{thread_id}/{tool_call_id}"
        await session_store.save(key, {"raw": raw_result, "tool_name": tool_name, "chapter_id": chapter_id})
        if namespace is not None and object_store is not None:
            artifact_store = ReportMemoryArtifactStore(object_store)
            artifact = await asyncio.to_thread(
                artifact_store.put_json,
                namespace,
                "tool-results",
                {"raw": raw_result, "tool_name": tool_name, "chapter_id": chapter_id},
            )
            manifest = artifact_store.build_manifest(namespace, "tool-results", artifact)
            await manifest_store.save(
                f"report_memory/{namespace.namespace_id}/artifacts/{manifest.artifact_id}",
                manifest.to_dict(),
            )
            entry["artifact_id"] = manifest.artifact_id
        entry["path"] = key
        entry["inline"] = False
    return entry


def build_summary_table(ctx_artifacts: dict[str, dict[str, Any]], chapter_id: str | None = None) -> str:
    """生成注入 ctx_buffer 的工具结果概况表。"""
    entries = list(ctx_artifacts.values())
    if chapter_id is not None:
        entries = [entry for entry in entries if entry.get("chapter_id") == chapter_id]
    if not entries:
        return ""

    lines = ["工具调用结果概况（需要详情请调用 read_local_file）："]
    for entry in entries:
        inline = bool(entry.get("inline", True))
        status = "内联" if inline else f"落盘->{entry.get('path')}"
        summary = str(entry.get("summary", ""))[:100]
        lines.append(f"- [{entry.get('tool_name')}] {summary} | {status}")
    return "\n".join(lines)


def extract_summary(raw: str, chapter_id: str, chapter_summary_schemas: dict[str, dict[str, Any]]) -> str:
    """按章节 schema 提取摘要；无 schema 时返回紧凑文本摘要。"""
    schema = chapter_summary_schemas.get(chapter_id, {})
    keep_fields = schema.get("keep_fields") or []
    if keep_fields:
        try:
            data = json.loads(raw)
        except json.JSONDecodeError:
            return raw[:MAX_SUMMARY_CHARS]
        if isinstance(data, dict):
            fields = {field: data.get(field) for field in keep_fields if field in data}
            return json.dumps(fields, ensure_ascii=False)[:MAX_SUMMARY_CHARS]
    return raw[:MAX_SUMMARY_CHARS]
