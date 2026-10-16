from __future__ import annotations

import re
from pathlib import Path
from typing import Any, Protocol

from .models import MemoryNamespace, MemoryRecord, MemoryStatus


class MemoryVectorRuntime(Protocol):
    def index_segments(self, uri: str, segments: list[dict[str, Any]]) -> str: ...
    def query(self, uri: str, query: str, k: int = 3) -> Any: ...
    def validate_segment_index(self, uri: str) -> None: ...


class ReportMemoryVectorIndex:
    """Derived, rebuildable semantic index over authoritative memory records."""

    def __init__(self, runtime: MemoryVectorRuntime, root_dir: str | Path) -> None:
        self.runtime = runtime
        self.root_dir = Path(root_dir).expanduser().resolve()

    def rebuild(self, namespace: MemoryNamespace, records: list[MemoryRecord], revision_id: str) -> str:
        mismatched = [record.memory_id for record in records if record.namespace_id != namespace.namespace_id]
        if mismatched:
            raise PermissionError(f"memory records belong to another namespace: {mismatched}")
        active = [record for record in records if record.status == MemoryStatus.ACTIVE]
        if not active:
            raise ValueError("cannot build memory vector index without active records")
        if not re.fullmatch(r"[A-Za-z0-9_-]+", revision_id):
            raise ValueError("revision_id contains unsafe characters")
        target = self.root_dir / namespace.namespace_id / f"memory-{revision_id}"
        target.parent.mkdir(parents=True, exist_ok=True)
        segments = []
        for record in active:
            text = record.content.strip()
            if not text:
                raise ValueError(f"memory content is empty: {record.memory_id}")
            segments.append({
                "segment_id": record.memory_id,
                "source_id": record.namespace_id,
                "source_name": record.memory_type.value,
                "char_start": 0,
                "char_end": len(text),
                "token_count": max(1, len(text) // 2),
                "text": text,
            })
        uri = self.runtime.index_segments(str(target), segments)
        self.validate(namespace, uri)
        return uri

    def search(self, namespace: MemoryNamespace, uri: str, query: str, *, k: int = 5) -> Any:
        self.validate(namespace, uri)
        return self.runtime.query(uri, query, k=k)

    def validate(self, namespace: MemoryNamespace, uri: str) -> None:
        """Validate an existing derived index without executing a query."""
        target = Path(uri).expanduser().resolve()
        allowed_root = (self.root_dir / namespace.namespace_id).resolve()
        try:
            target.relative_to(allowed_root)
        except ValueError as exc:
            raise PermissionError("memory vector index belongs to a different namespace") from exc
        self.runtime.validate_segment_index(uri)
