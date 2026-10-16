from __future__ import annotations

import hashlib

import pytest

from crypto_agent_domain.report.domain.report_memory import MemoryNamespace, MemoryRecord, ReportMemoryVectorIndex


class FakeRuntime:
    def __init__(self) -> None:
        self.segments = []
        self.validated = None

    def index_segments(self, uri, segments):
        self.segments = segments
        return f"{uri}.db"

    def validate_segment_index(self, uri):
        self.validated = uri

    def query(self, uri, query, k=3):
        return {"uri": uri, "query": query, "k": k}


def _record(namespace: MemoryNamespace, memory_id: str, status: str = "active") -> MemoryRecord:
    return MemoryRecord(
        memory_id=memory_id, namespace_id=namespace.namespace_id,
        tenant_id=namespace.tenant_id, owner_user_id=namespace.owner_user_id,
        thread_id=namespace.thread_id, memory_type="fact", subject="s", predicate="p",
        value="v", content=f"content-{memory_id}", content_hash=hashlib.sha256(f"content-{memory_id}".encode()).hexdigest(),
        confidence=1, status=status, created_at="2026-01-01T00:00:00Z",
        updated_at="2026-01-01T00:00:00Z",
    )


def test_rebuild_only_indexes_active_records(tmp_path) -> None:
    namespace = MemoryNamespace(tenant_id="tenant", owner_user_id="user", thread_id="thread")
    runtime = FakeRuntime()
    index = ReportMemoryVectorIndex(runtime, tmp_path)
    uri = index.rebuild(namespace, [_record(namespace, "active"), _record(namespace, "stale", "stale")], "r1")
    assert [item["segment_id"] for item in runtime.segments] == ["active"]
    assert namespace.namespace_id in uri


def test_search_rejects_cross_namespace_uri(tmp_path) -> None:
    namespace = MemoryNamespace(tenant_id="tenant", owner_user_id="user", thread_id="thread")
    index = ReportMemoryVectorIndex(FakeRuntime(), tmp_path)
    with pytest.raises(PermissionError):
        index.search(namespace, str(tmp_path / "another" / "memory.db"), "query")
