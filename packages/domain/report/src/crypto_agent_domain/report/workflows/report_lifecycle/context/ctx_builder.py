from __future__ import annotations

from typing import Any

from .artifact_store import build_summary_table
from .state import ReportState

MAX_CTX_BUFFER_CHARS = 9_000
MAX_SNAPSHOT_CHARS = 1_200
MAX_PREV_SUMMARY_CHARS = 500
MAX_TASK_CHARS = 2_000
MAX_TOOL_TABLE_CHARS = 4_000
TRUNCATION_NOTE = "\n[已按上下文预算裁剪]"


def truncate_text(value: Any, max_chars: int) -> str:
    """按字符预算裁剪文本；中文报告场景下 9000 字约束可稳定压住 6000 tokens。"""
    text = "" if value is None else str(value)
    if max_chars <= 0:
        return ""
    if len(text) <= max_chars:
        return text
    keep = max(0, max_chars - len(TRUNCATION_NOTE))
    return text[:keep].rstrip() + TRUNCATION_NOTE


def clamp_summaries(
    summaries: dict[str, Any],
    max_chars: int = MAX_PREV_SUMMARY_CHARS,
) -> dict[str, str]:
    """归一化 state.summaries，确保每条章节摘要都有稳定长度上限。"""
    return {str(chapter_id): truncate_text(summary, max_chars) for chapter_id, summary in summaries.items()}


def build_ctx_buffer(
    state: ReportState | dict[str, Any],
    section_task: dict[str, Any],
    prev_chapter_id: str | None = None,
) -> str:
    """每 turn 显式重建紧凑上下文，不依赖消息历史承载业务数据。"""
    parts: list[str] = []
    snapshot = state.get("snapshot", {}) or {}
    if snapshot:
        refresh_notes = snapshot.get("refresh_notes") or []
        refresh_note = "\n".join(str(note) for note in refresh_notes) or snapshot.get("refresh_note", "")
        snapshot_text = (
            "## 分析基准\n"
            f"数据时间戳：{snapshot.get('data_timestamp', '未知')}\n"
            f"核心指标：{snapshot.get('metrics_summary', '')}"
            + (f"\n目录刷新：{refresh_note}" if refresh_note else "")
        )
        parts.append(truncate_text(snapshot_text, MAX_SNAPSHOT_CHARS))

    summaries = clamp_summaries(state.get("summaries", {}) or {})
    if prev_chapter_id and prev_chapter_id in summaries:
        summary = truncate_text(summaries[prev_chapter_id], MAX_PREV_SUMMARY_CHARS)
        parts.append(f"## 前章摘要（{prev_chapter_id}）\n{summary}")

    task_text = (
        "## 当前任务\n"
        f"章节：{section_task.get('chapter_id', '')}\n"
        f"要求：{section_task.get('prompt', '')}"
    )
    parts.append(truncate_text(task_text, MAX_TASK_CHARS))

    table = build_summary_table(
        state.get("ctx_artifacts", {}) or {},
        chapter_id=section_task.get("chapter_id"),
    )
    if table:
        parts.append("## 工具结果\n" + truncate_text(table, MAX_TOOL_TABLE_CHARS))
    return truncate_text("\n\n".join(parts), MAX_CTX_BUFFER_CHARS)
