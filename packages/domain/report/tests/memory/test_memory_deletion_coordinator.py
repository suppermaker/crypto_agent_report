import asyncio
import hashlib
import json
from pathlib import Path

import pytest

from crypto_agent_domain.report.domain.report_memory import MemoryNamespace, ReportMemoryDeletionCoordinator, ReportMemoryService
from crypto_agent_domain.report.tools.sessions import FileSessionStore


class Objects:
    def __init__(self): self.items = {"reports/x/keep.json", "reports/other/a.json"}
    def list_objects(self, prefix): return [item for item in self.items if item.startswith(prefix)]
    def delete_object(self, key): self.items.remove(key); return True


class Checkpoints:
    def __init__(self): self.deleted = []
    def delete_config(self, config): self.deleted.append(config)


def test_deletion_resumes_after_partial_failure(tmp_path):
    async def run():
        store = FileSessionStore(tmp_path / "state")
        service = ReportMemoryService(store)
        ns = MemoryNamespace(tenant_id="t", owner_user_id="u", thread_id="th")
        await service.write(ns, memory_id="m", memory_type="fact", subject="s", predicate="p", value="v", content="v")
        vectors = tmp_path / "vectors" / ns.namespace_id
        vectors.mkdir(parents=True)
        uri = vectors / "memory-r"
        uri.write_bytes(b"db")
        (Path(f"{uri}.manifest.json")).write_text("{}")
        old_uri = vectors / "memory-old"
        old_uri.write_bytes(b"old db")
        (Path(f"{old_uri}.manifest.json")).write_text("{}")
        await service.set_vector_uri(ns, str(uri))
        (Path(f"{uri}.lock")).write_text("")
        scope = hashlib.sha256(json.dumps(["t", "u"], ensure_ascii=False, separators=(",", ":")).encode()).hexdigest()
        lifecycle = tmp_path / "lifecycle" / "scopes" / scope / "report_lifecycle" / "th"
        lifecycle.mkdir(parents=True)
        (lifecycle / "session.json").write_text("{}")
        objects = Objects(); objects.items = {f"reports/{ns.namespace_id}/a.json", "reports/other/a.json"}
        cp = Checkpoints(); failed = {"artifacts": True}
        def hook(stage, *_):
            if failed.get(stage):
                failed[stage] = False
                raise RuntimeError("injected")
        coordinator = ReportMemoryDeletionCoordinator(memory_service=service, store=store, lifecycle_root=tmp_path / "lifecycle", vector_root=tmp_path / "vectors", object_store=objects, checkpoint_saver=cp, stage_hook=hook)
        try: await coordinator.delete(ns)
        except RuntimeError: pass
        journal = await coordinator.load_journal(ns)
        assert journal["status"] == "failed"
        assert journal["completed_stages"] == ["authority", "lifecycle", "vectors"]
        result = await coordinator.delete(ns)
        assert result["status"] == "completed"
        assert objects.items == {"reports/other/a.json"}
        assert cp.deleted
        assert not uri.exists()
        assert not old_uri.exists()
        assert not vectors.exists()
        assert not lifecycle.exists()
        with pytest.raises(PermissionError, match="namespace is deleted"):
            await service.write(ns, memory_id="late", memory_type="fact", subject="s", predicate="p", value="late", content="late")
    asyncio.run(run())


def test_deletion_rejects_vector_outside_namespace_root(tmp_path):
    async def run():
        store = FileSessionStore(tmp_path / "state")
        service = ReportMemoryService(store)
        ns = MemoryNamespace(tenant_id="t", owner_user_id="u", thread_id="th")
        outside = tmp_path / "outside.db"
        outside.write_bytes(b"must survive")
        await service.set_vector_uri(ns, str(outside))
        coordinator = ReportMemoryDeletionCoordinator(
            memory_service=service,
            store=store,
            vector_root=tmp_path / "vectors",
            lifecycle_cleanup_enabled=False,
            artifact_cleanup_enabled=False,
            checkpoint_cleanup_enabled=False,
        )
        with pytest.raises(ValueError):
            await coordinator.delete(ns)
        assert outside.read_bytes() == b"must survive"
        journal = await coordinator.load_journal(ns)
        assert journal["status"] == "failed"
        assert journal["completed_stages"] == ["authority", "lifecycle"]
    asyncio.run(run())


def test_deletion_requires_cleanup_dependencies_unless_explicitly_disabled(tmp_path):
    async def run():
        store = FileSessionStore(tmp_path / "state")
        service = ReportMemoryService(store)
        ns = MemoryNamespace(tenant_id="t", owner_user_id="u", thread_id="th")
        coordinator = ReportMemoryDeletionCoordinator(memory_service=service, store=store)
        with pytest.raises(RuntimeError, match="lifecycle cleanup is enabled"):
            await coordinator.delete(ns)
        journal = await coordinator.load_journal(ns)
        assert journal["status"] == "failed"
        assert journal["completed_stages"] == ["authority"]

    asyncio.run(run())
