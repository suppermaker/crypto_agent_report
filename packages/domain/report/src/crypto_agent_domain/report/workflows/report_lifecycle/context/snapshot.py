from __future__ import annotations

import hashlib
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Callable
from zoneinfo import ZoneInfo


BEIJING_TZ = ZoneInfo("Asia/Shanghai")


@dataclass(frozen=True)
class DirWatchConfig:
    """数据目录变更检测配置。"""

    enabled: bool = True
    check_every_n_turns: int = 1
    max_refreshes_per_session: int = 5
    tmp_file_suffixes: list[str] = field(default_factory=lambda: [".tmp", ".part", ".swp"])
    max_refresh_notes: int = 3


def build_snapshot(
    generated_data_path: str,
    metrics_extractor: Callable[[str], str] | None = None,
    tmp_file_suffixes: list[str] | None = None,
) -> dict:
    """Turn 0 构建数据目录 Metadata Snapshot。"""
    suffixes = tmp_file_suffixes or [".tmp", ".part", ".swp"]
    file_index = scan_file_index(generated_data_path, suffixes)
    metrics_summary = metrics_extractor(generated_data_path) if metrics_extractor else ""
    return {
        "data_timestamp": datetime.now(BEIJING_TZ).isoformat(),
        "metrics_summary": metrics_summary,
        "inode_mtime_hash": inode_mtime_hash(generated_data_path, suffixes),
        "file_index": file_index,
        "data_path": generated_data_path,
        "refresh_note": "",
        "refresh_notes": [],
        "refresh_count": 0,
    }


def check_dir_changed(snapshot: dict, config: DirWatchConfig | None = None) -> bool:
    """通过 inode + mtime 指纹判断目录状态是否变化。"""
    cfg = config or DirWatchConfig()
    if not cfg.enabled:
        return False
    return inode_mtime_hash(snapshot["data_path"], cfg.tmp_file_suffixes) != snapshot.get("inode_mtime_hash")


def refresh_snapshot(old_snapshot: dict, config: DirWatchConfig | None = None) -> dict | None:
    """目录变化时生成新 snapshot；无变化时返回 None。"""
    cfg = config or DirWatchConfig()
    if not cfg.enabled:
        return None
    if old_snapshot.get("refresh_count", 0) >= cfg.max_refreshes_per_session:
        return None
    if not check_dir_changed(old_snapshot, cfg):
        return None

    data_path = old_snapshot["data_path"]
    new_index = scan_file_index(data_path, cfg.tmp_file_suffixes)
    old_files = set(old_snapshot.get("file_index", []))
    added_or_changed = [path for path in new_index if path not in old_files]
    note = f"[file_index refreshed] {len(added_or_changed)} changed file(s): {added_or_changed[:5]}"
    notes = [*old_snapshot.get("refresh_notes", []), note][-cfg.max_refresh_notes :]

    return {
        **old_snapshot,
        "inode_mtime_hash": inode_mtime_hash(data_path, cfg.tmp_file_suffixes),
        "file_index": new_index,
        "refresh_note": note,
        "refresh_notes": notes,
        "refresh_count": old_snapshot.get("refresh_count", 0) + 1,
    }


def scan_file_index(path: str, tmp_file_suffixes: list[str] | None = None) -> list[str]:
    """扫描目录文件索引，返回相对路径列表并过滤临时文件后缀。"""
    root = Path(path).expanduser().resolve()
    suffixes = tmp_file_suffixes or []
    if not root.exists():
        return []
    files: list[str] = []
    for file_path in sorted(root.rglob("*")):
        if not file_path.is_file():
            continue
        if any(file_path.name.endswith(suffix) for suffix in suffixes):
            continue
        files.append(file_path.relative_to(root).as_posix())
    return files


def inode_mtime_hash(path: str, tmp_file_suffixes: list[str] | None = None) -> str:
    """基于相对路径、inode、mtime、size 计算目录状态指纹。"""
    root = Path(path).expanduser().resolve()
    suffixes = tmp_file_suffixes or []
    digest = hashlib.md5()
    if not root.exists():
        return digest.hexdigest()[:16]
    for file_path in sorted(root.rglob("*")):
        if not file_path.is_file():
            continue
        if any(file_path.name.endswith(suffix) for suffix in suffixes):
            continue
        stat = file_path.stat()
        rel_path = file_path.relative_to(root).as_posix()
        digest.update(f"{rel_path}|{stat.st_ino}|{stat.st_mtime_ns}|{stat.st_size}".encode())
    return digest.hexdigest()[:16]
