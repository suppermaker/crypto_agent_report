from __future__ import annotations

import time
import re
import hashlib
from pathlib import Path
from typing import Any

from .file_session_store import FileSessionStore


REPORT_IMAGE_SESSION_MAX_AGE_SECONDS = 7 * 24 * 60 * 60
REPORT_IMAGE_SESSION_MAX_STORAGE_MB = 10_240
REPORT_IMAGE_SESSION_CLEANUP_INTERVAL_SECONDS = 24 * 60 * 60


def default_report_image_session_dir() -> Path:
    """返回报告图片工作流的统一 session 目录。"""
    return Path(__file__).resolve().parents[2] / "workflows" / "image" / "nodes" / "sessions_data"


def image_session_key(thread_id: str) -> str:
    """把 thread_id 映射为跨工具一致的图片 session 逻辑 key。"""
    raw_id = str(thread_id or "").strip()
    if not raw_id:
        raise ValueError("thread_id is required for image session access.")
    if raw_id in {"default_user", "default_thread"}:
        raise ValueError("thread_id cannot be a placeholder for image session access.")
    if not re.search(r"[a-zA-Z0-9]", raw_id):
        raise ValueError("thread_id must contain at least one alphanumeric character.")
    readable = re.sub(r"[^a-zA-Z0-9_\-]", "_", raw_id).strip("_")[:48] or "thread"
    digest = hashlib.sha256(raw_id.encode("utf-8")).hexdigest()[:24]
    return f"{readable}--{digest}"


def build_report_image_session_store(root_dir: str | Path | None = None) -> FileSessionStore:
    """构造报告图片 session store，调用方只持有逻辑 key。"""
    return FileSessionStore(root_dir or default_report_image_session_dir())


def report_image_session_path(thread_id: str, root_dir: str | Path | None = None) -> Path:
    """按统一 key 协议返回图片 session 物理路径，供 renderer 兼容旧接口。"""
    store = build_report_image_session_store(root_dir)
    return store.path_for(image_session_key(thread_id))


async def load_report_image_session(thread_id: str, store: FileSessionStore | None = None) -> dict[str, Any]:
    """从统一图片 session store 读取当前线程图片数据。"""
    active_store = store or build_report_image_session_store()
    return await active_store.load(image_session_key(thread_id))


async def save_report_image_session(
    thread_id: str,
    data: dict[str, Any],
    store: FileSessionStore | None = None,
) -> None:
    """通过统一图片 session store 保存当前线程图片数据。"""
    active_store = store or build_report_image_session_store()
    await active_store.save(image_session_key(thread_id), data)


def cleanup_report_image_sessions(
    root_dir: str | Path | None = None,
    *,
    max_age_seconds: int = REPORT_IMAGE_SESSION_MAX_AGE_SECONDS,
    max_storage_size_mb: int = REPORT_IMAGE_SESSION_MAX_STORAGE_MB,
) -> int:
    """按时间与总容量策略清理图片 session 文件，返回删除数量。"""
    root = Path(root_dir or default_report_image_session_dir()).expanduser().resolve()
    root.mkdir(parents=True, exist_ok=True)
    now = time.time()
    deleted_count = 0
    live_files: list[tuple[Path, float, int]] = []

    for path in root.glob("*.json"):
        try:
            stat = path.stat()
        except FileNotFoundError:
            continue
        age = now - stat.st_mtime
        if age > max_age_seconds:
            try:
                path.unlink()
                deleted_count += 1
            except FileNotFoundError:
                pass
            continue
        live_files.append((path, stat.st_mtime, stat.st_size))

    total_size = sum(size for _, _, size in live_files)
    limit_bytes = max_storage_size_mb * 1024 * 1024
    if total_size <= limit_bytes:
        return deleted_count

    for path, _, size in sorted(live_files, key=lambda item: item[1]):
        try:
            path.unlink()
            deleted_count += 1
        except FileNotFoundError:
            pass
        total_size -= size
        if total_size <= int(limit_bytes * 0.8):
            break

    return deleted_count
