from __future__ import annotations

import asyncio
import json
import os
import tempfile
from pathlib import Path
from typing import Any

from .base import ToolSessionStore


class FileSessionStore(ToolSessionStore):
    """基于 JSON 文件的 ToolSessionStore，并把逻辑 key 限制在 root_dir 内。"""

    def __init__(self, root_dir: str | Path) -> None:
        """初始化默认文件型 session store。"""
        self.root_dir = Path(root_dir).expanduser().resolve()
        self.root_dir.mkdir(parents=True, exist_ok=True)

    def path_for(self, key: str) -> Path:
        """把逻辑 key 映射为 JSON 文件路径，并拒绝路径逃逸。"""
        if not key or not key.strip():
            raise ValueError("session key cannot be empty.")
        if Path(key).is_absolute():
            raise ValueError("session key cannot be an absolute path.")
        candidate = (self.root_dir / f"{key}.json").resolve()
        try:
            candidate.relative_to(self.root_dir)
        except ValueError as exc:
            raise ValueError(f"session key escapes root: {key}") from exc
        return candidate

    async def load(self, key: str) -> dict[str, Any]:
        path = self.path_for(key)
        if not path.exists():
            return {}
        return await asyncio.to_thread(self._read_json, path)

    async def save(self, key: str, data: dict[str, Any]) -> None:
        path = self.path_for(key)
        await asyncio.to_thread(self._write_json_atomic, path, data)

    async def exists(self, key: str) -> bool:
        return self.path_for(key).exists()

    @staticmethod
    def _read_json(path: Path) -> dict[str, Any]:
        return json.loads(path.read_text(encoding="utf-8"))

    @staticmethod
    def _write_json_atomic(path: Path, data: dict[str, Any]) -> None:
        """先写同目录临时文件再替换目标文件，避免生成半截 JSON。"""
        path.parent.mkdir(parents=True, exist_ok=True)
        fd, tmp_name = tempfile.mkstemp(prefix=f".{path.name}.", suffix=".tmp", dir=str(path.parent))
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as handle:
                json.dump(data, handle, ensure_ascii=False, indent=2)
            Path(tmp_name).replace(path)
        finally:
            tmp_path = Path(tmp_name)
            if tmp_path.exists():
                tmp_path.unlink()
