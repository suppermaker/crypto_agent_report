from __future__ import annotations

"""Durable, retryable cleanup for a report-memory namespace."""

import asyncio
import hashlib
import json
import logging
import os
import platform
import shutil
import uuid
from contextlib import ExitStack, contextmanager, nullcontext
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any, Protocol
from urllib.parse import quote

from .event_memory import event_namespace_lock
from .models import MemoryNamespace
from .service import ReportMemoryService

LOGGER = logging.getLogger("crypto_agent.report.memory.deletion")


@contextmanager
def _lifecycle_lock(lock_root: Path, thread_id: str):
    if os.name != "posix" or platform.system() != "Linux":
        raise RuntimeError("cascade lifecycle deletion requires Linux/POSIX locking")
    key = quote(thread_id.strip(), safe="")
    if not key or key in {".", ".."} or "/" in key or "\\" in key:
        raise ValueError("thread_id cannot produce a lifecycle lock key")
    lock_root.mkdir(parents=True, exist_ok=True)
    path = lock_root / f"{key}.lock"
    with path.open("a+", encoding="utf-8") as handle:
        import fcntl
        fcntl.flock(handle.fileno(), fcntl.LOCK_EX)
        try:
            yield
        finally:
            fcntl.flock(handle.fileno(), fcntl.LOCK_UN)


class DeletionJournalStore(Protocol):
    async def load(self, key: str) -> dict[str, Any]: ...
    async def update(self, key: str, updater: Any) -> dict[str, Any]: ...


def _now() -> str:
    return datetime.now(UTC).isoformat()


class ReportMemoryDeletionCoordinator:
    """Execute namespace deletion as idempotent, durable stages."""

    STAGES = ("authority", "lifecycle", "vectors", "artifacts", "checkpoints", "authority_purge")

    def __init__(
        self,
        *,
        memory_service: ReportMemoryService,
        store: DeletionJournalStore,
        lifecycle_root: str | Path | None = None,
        lifecycle_physical_namespace: bool = True,
        vector_root: str | Path | None = None,
        object_store: Any | None = None,
        checkpoint_saver: Any | None = None,
        lifecycle_cleanup_enabled: bool = True,
        vector_cleanup_enabled: bool = True,
        artifact_cleanup_enabled: bool = True,
        checkpoint_cleanup_enabled: bool = True,
        stage_hook: Any | None = None,
    ) -> None:
        self.memory_service = memory_service
        self.store = store
        self.lifecycle_root = Path(lifecycle_root).expanduser().resolve() if lifecycle_root else None
        self.lifecycle_physical_namespace = lifecycle_physical_namespace
        self.vector_root = Path(vector_root).expanduser().resolve() if vector_root else None
        self.object_store = object_store
        self.checkpoint_saver = checkpoint_saver
        self.lifecycle_cleanup_enabled = lifecycle_cleanup_enabled
        self.vector_cleanup_enabled = vector_cleanup_enabled
        self.artifact_cleanup_enabled = artifact_cleanup_enabled
        self.checkpoint_cleanup_enabled = checkpoint_cleanup_enabled
        self.stage_hook = stage_hook

    @staticmethod
    def _key(namespace: MemoryNamespace) -> str:
        # The retry authority must survive deletion of the namespace itself.
        return f"report_memory_deletions/{namespace.namespace_id}"

    def _empty(self, namespace: MemoryNamespace) -> dict[str, Any]:
        now = _now()
        disabled_stages = [
            stage
            for stage, enabled in (
                ("lifecycle", self.lifecycle_cleanup_enabled),
                ("vectors", self.vector_cleanup_enabled),
                ("artifacts", self.artifact_cleanup_enabled),
                ("checkpoints", self.checkpoint_cleanup_enabled),
            )
            if not enabled
        ]
        return {
            "schema_version": "report-memory-deletion-v1",
            "namespace_id": namespace.namespace_id,
            "tenant_id": namespace.tenant_id,
            "owner_user_id": namespace.owner_user_id,
            "thread_id": namespace.thread_id,
            "status": "pending",
            "completed_stages": [],
            "disabled_stages": disabled_stages,
            "attempts": 0,
            "last_error": None,
            "lease_id": None,
            "lease_expires_at": None,
            "created_at": now,
            "updated_at": now,
        }

    async def load_journal(self, namespace: MemoryNamespace) -> dict[str, Any]:
        payload = await self.store.load(self._key(namespace))
        if not payload:
            return self._empty(namespace)
        if payload.get("namespace_id") != namespace.namespace_id:
            raise PermissionError("deletion journal belongs to another namespace")
        if payload.get("schema_version") != "report-memory-deletion-v1":
            raise ValueError("unsupported deletion journal schema")
        identity = (payload.get("tenant_id"), payload.get("owner_user_id"), payload.get("thread_id"))
        if identity != (namespace.tenant_id, namespace.owner_user_id, namespace.thread_id):
            raise PermissionError("deletion journal identity does not match namespace")
        if payload.get("status") not in {"pending", "running", "failed", "completed"}:
            raise ValueError("deletion journal status is invalid")
        completed = payload.get("completed_stages")
        if not isinstance(completed, list) or completed != list(self.STAGES[:len(completed)]):
            raise ValueError("deletion journal completed stages are invalid")
        expected_disabled = self._empty(namespace)["disabled_stages"]
        if payload.get("disabled_stages") != expected_disabled:
            raise ValueError("deletion cleanup policy differs from the persisted journal")
        return payload

    async def delete(self, namespace: MemoryNamespace) -> dict[str, Any]:
        journal = await self.load_journal(namespace)
        if journal["status"] == "completed":
            return journal

        lease_id = uuid.uuid4().hex
        lease_expires_at = (datetime.now(UTC) + timedelta(minutes=10)).isoformat()

        def start(existing: dict[str, Any]) -> dict[str, Any]:
            item = existing or self._empty(namespace)
            current_lease = item.get("lease_id")
            current_expiry = item.get("lease_expires_at")
            if current_lease and current_expiry:
                try:
                    active = datetime.fromisoformat(str(current_expiry)) > datetime.now(UTC)
                except ValueError as exc:
                    raise ValueError("deletion journal lease timestamp is invalid") from exc
                if active:
                    raise RuntimeError("namespace deletion is already running")
            return {**item, "status": "running", "attempts": int(item.get("attempts", 0)) + 1,
                    "last_error": None, "lease_id": lease_id,
                    "lease_expires_at": lease_expires_at, "updated_at": _now()}

        journal = await self.store.update(self._key(namespace), start)
        # Hold the lifecycle thread lock for the full cascade so lifecycle data
        # cannot be recreated after its cleanup stage but before journal commit.
        with self._cascade_lock(namespace):
            for stage in self.STAGES:
                if stage in journal["completed_stages"]:
                    continue
                try:
                    LOGGER.info("memory deletion stage start namespace=%s stage=%s", namespace.namespace_id, stage)
                    if self.stage_hook is not None:
                        result = self.stage_hook(stage, namespace, journal)
                        if asyncio.iscoroutine(result):
                            await result
                    await getattr(self, f"_stage_{stage}")(namespace)

                    def complete_stage(item: dict[str, Any], *, current: str = stage) -> dict[str, Any]:
                        if item.get("lease_id") != lease_id:
                            raise RuntimeError("namespace deletion lease was lost")
                        completed = list(dict.fromkeys([*item.get("completed_stages", []), current]))
                        return {**item, "completed_stages": completed, "updated_at": _now()}

                    journal = await self.store.update(self._key(namespace), complete_stage)
                    LOGGER.info("memory deletion stage complete namespace=%s stage=%s", namespace.namespace_id, stage)
                except Exception as exc:
                    LOGGER.exception("memory deletion stage failed namespace=%s stage=%s", namespace.namespace_id, stage)

                    def fail(item: dict[str, Any]) -> dict[str, Any]:
                        if item.get("lease_id") != lease_id:
                            raise RuntimeError("namespace deletion lease was lost")
                        return {**item, "status": "failed", "last_error": f"{type(exc).__name__}: {exc}",
                                "lease_id": None, "lease_expires_at": None, "updated_at": _now()}

                    await self.store.update(self._key(namespace), fail)
                    raise

        def finish(item: dict[str, Any]) -> dict[str, Any]:
            if item.get("lease_id") != lease_id:
                raise RuntimeError("namespace deletion lease was lost")
            return {**item, "status": "completed", "lease_id": None,
                    "lease_expires_at": None, "updated_at": _now()}

        return await self.store.update(self._key(namespace), finish)

    @contextmanager
    def _cascade_lock(self, namespace: MemoryNamespace):
        with ExitStack() as stack:
            stack.enter_context(event_namespace_lock(self.store, namespace.namespace_id))
            if self.lifecycle_cleanup_enabled and self.lifecycle_root is not None:
                lifecycle_base = self.lifecycle_root
                if self.lifecycle_physical_namespace:
                    scope = hashlib.sha256(json.dumps(
                        [namespace.tenant_id, namespace.owner_user_id], ensure_ascii=False, separators=(",", ":")
                    ).encode("utf-8")).hexdigest()
                    lifecycle_base = lifecycle_base / "scopes" / scope
                stack.enter_context(_lifecycle_lock(lifecycle_base / ".locks", namespace.thread_id))
            yield

    async def _stage_authority(self, namespace: MemoryNamespace) -> None:
        await self.memory_service.delete_namespace(namespace)

    async def _stage_lifecycle(self, namespace: MemoryNamespace) -> None:
        if not self.lifecycle_cleanup_enabled:
            return
        if self.lifecycle_root is None:
            raise RuntimeError("lifecycle cleanup is enabled but lifecycle_root is not configured")
        lifecycle_base = self.lifecycle_root
        if self.lifecycle_physical_namespace:
            scope = hashlib.sha256(json.dumps(
                [namespace.tenant_id, namespace.owner_user_id], ensure_ascii=False, separators=(",", ":")
            ).encode("utf-8")).hexdigest()
            lifecycle_base = lifecycle_base / "scopes" / scope
        root = (lifecycle_base / "report_lifecycle").resolve()
        target = (root / quote(namespace.thread_id, safe="")).resolve()
        target.relative_to(root)
        if target.is_symlink():
            raise ValueError("lifecycle namespace directory must not be a symlink")
        purge_prefix = getattr(self.store, "purge_prefix", None)
        if purge_prefix is not None:
            await purge_prefix(f"report_lifecycle/{quote(namespace.thread_id, safe='')}/")
        if target.exists():
            shutil.rmtree(target)

    async def _stage_vectors(self, namespace: MemoryNamespace) -> None:
        if not self.vector_cleanup_enabled:
            return
        if self.vector_root is None:
            raise RuntimeError("vector cleanup is enabled but vector_root is not configured")
        state = await self.memory_service.load_state(namespace)
        uri = state.deleted_vector_uri
        allowed = (self.vector_root / namespace.namespace_id).resolve()
        allowed.relative_to(self.vector_root)
        if uri:
            target = Path(uri).expanduser().resolve()
            target.relative_to(allowed)
        if allowed.is_symlink():
            raise ValueError("memory vector namespace directory must not be a symlink")
        if allowed.exists():
            if not allowed.is_dir():
                raise NotADirectoryError(allowed)
            # The active URI is only the latest generation. Delete the namespace
            # directory so superseded Milvus databases and manifests cannot leak.
            shutil.rmtree(allowed)

    async def _stage_artifacts(self, namespace: MemoryNamespace) -> None:
        if not self.artifact_cleanup_enabled:
            return
        if self.object_store is None:
            raise RuntimeError("artifact cleanup is enabled but object_store is not configured")
        prefix = f"reports/{namespace.namespace_id}/"
        keys = self.object_store.list_objects(prefix=prefix)
        if keys is None:
            raise RuntimeError("object store returned no object list")
        for key in keys:
            if not isinstance(key, str) or not key.startswith(prefix):
                raise ValueError("object store returned an object outside deletion prefix")
            if self.object_store.delete_object(key) is not True:
                raise RuntimeError(f"object store did not confirm deletion: {key}")

    async def _stage_checkpoints(self, namespace: MemoryNamespace) -> None:
        if not self.checkpoint_cleanup_enabled:
            return
        if self.checkpoint_saver is None:
            raise RuntimeError("checkpoint cleanup is enabled but checkpoint_saver is not configured")
        config = {"configurable": {"tenant_id": namespace.tenant_id,
                                    "user_id": namespace.owner_user_id,
                                    "thread_id": namespace.thread_id}}
        delete = getattr(self.checkpoint_saver, "delete_config", None)
        if not callable(delete):
            raise TypeError("checkpoint saver does not support scoped deletion")
        result = delete(config)
        if asyncio.iscoroutine(result):
            await result

    async def _stage_authority_purge(self, namespace: MemoryNamespace) -> None:
        root_dir = getattr(self.store, "root_dir", None)
        if root_dir is None:
            raise TypeError("cascade deletion requires a file-backed authoritative store")
        root = Path(root_dir).expanduser().resolve()
        memory_root = (root / "report_memory").resolve()
        target = (memory_root / namespace.namespace_id).resolve()
        target.relative_to(memory_root)
        if target.is_symlink():
            raise ValueError("memory namespace directory must not be a symlink")
        purge_prefix = getattr(self.store, "purge_prefix", None)
        if not target.exists() and purge_prefix is None:
            raise RuntimeError("memory authority disappeared before tombstone compaction")
        state_key = f"report_memory/{namespace.namespace_id}/state"
        state = await self.memory_service.load_state(namespace)
        if state.namespace_deleted_at is None:
            raise RuntimeError("memory namespace must be tombstoned before authority compaction")

        # Keep a permanent, minimal tombstone. Removing the whole authority makes
        # a later writer observe an empty namespace and resurrect deleted data.
        compacted = type(state)(
            namespace_id=namespace.namespace_id,
            sequence_number=state.sequence_number,
            namespace_deleted_at=state.namespace_deleted_at,
        ).model_dump(mode="json")
        await self.store.update(state_key, lambda _current: compacted)
        if purge_prefix is not None:
            await purge_prefix(f"report_memory/{namespace.namespace_id}/", keep=state_key)
            if target.exists():
                shutil.rmtree(target)
            return
        state_path = self.store.path_for(state_key)
        lock_path = state_path.with_suffix(state_path.suffix + ".lock")
        for child in list(target.iterdir()):
            if child in {state_path, lock_path}:
                continue
            if child.is_symlink():
                raise ValueError("memory authority contains a symlink")
            if child.is_dir():
                shutil.rmtree(child)
            else:
                child.unlink()
