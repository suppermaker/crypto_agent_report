from __future__ import annotations

import asyncio
from collections import defaultdict
import fcntl
import os
import pickle
import tempfile
from pathlib import Path
from typing import Any

from langgraph.checkpoint.base import BaseCheckpointSaver
import hashlib
import json

from langgraph.checkpoint.memory import InMemorySaver


class FileBackedCheckpointSaver(InMemorySaver):
    """Durable single-host saver using InMemorySaver semantics plus atomic snapshots.

    The snapshot must live on a trusted POSIX filesystem. It supports multiple
    processes through flock but does not claim correctness on independent disks.
    """

    def __init__(self, root_dir: str | Path) -> None:
        if os.name != "posix":
            raise RuntimeError("FileBackedCheckpointSaver requires POSIX file locking")
        super().__init__()
        self.root_dir = Path(root_dir).expanduser().resolve()
        self.root_dir.mkdir(parents=True, exist_ok=True)
        self.snapshot_path = self.root_dir / "checkpoints.pickle"
        self.lock_path = self.root_dir / "checkpoints.lock"
        self._load_snapshot()

    def _load_snapshot(self) -> None:
        with self.lock_path.open("a+b") as lock:
            fcntl.flock(lock.fileno(), fcntl.LOCK_SH)
            try:
                if not self.snapshot_path.exists():
                    return
                payload = pickle.loads(self.snapshot_path.read_bytes())
                for thread_id, namespaces in payload["storage"].items():
                    for namespace, checkpoints in namespaces.items():
                        self.storage[thread_id][namespace].update(checkpoints)
                self.writes.update(payload["writes"])
                self.blobs.update(payload["blobs"])
            finally:
                fcntl.flock(lock.fileno(), fcntl.LOCK_UN)

    def _persist_snapshot(self) -> None:
        storage = {
            thread_id: {namespace: dict(checkpoints) for namespace, checkpoints in namespaces.items()}
            for thread_id, namespaces in self.storage.items()
        }
        payload = pickle.dumps(
            {"storage": storage, "writes": dict(self.writes), "blobs": dict(self.blobs)},
            protocol=pickle.HIGHEST_PROTOCOL,
        )
        with self.lock_path.open("a+b") as lock:
            fcntl.flock(lock.fileno(), fcntl.LOCK_EX)
            try:
                fd, temp_name = tempfile.mkstemp(dir=self.root_dir, prefix=".checkpoints-", suffix=".tmp")
                try:
                    with os.fdopen(fd, "wb") as handle:
                        handle.write(payload)
                        handle.flush()
                        os.fsync(handle.fileno())
                    Path(temp_name).replace(self.snapshot_path)
                    dir_fd = os.open(self.root_dir, os.O_RDONLY)
                    try:
                        os.fsync(dir_fd)
                    finally:
                        os.close(dir_fd)
                finally:
                    Path(temp_name).unlink(missing_ok=True)
            finally:
                fcntl.flock(lock.fileno(), fcntl.LOCK_UN)

    def _read_snapshot_unlocked(self) -> dict[str, Any]:
        if not self.snapshot_path.exists():
            return {"storage": {}, "writes": {}, "blobs": {}}
        return pickle.loads(self.snapshot_path.read_bytes())

    def _merge_snapshot_unlocked(self) -> None:
        payload = self._read_snapshot_unlocked()
        self.storage.clear()
        self.writes.clear()
        self.blobs.clear()
        for thread_id, namespaces in payload["storage"].items():
            for namespace, checkpoints in namespaces.items():
                self.storage[thread_id][namespace].update(checkpoints)
        self.writes.update(payload["writes"])
        self.blobs.update(payload["blobs"])

    def _persist_snapshot_unlocked(self) -> None:
        storage = {
            thread_id: {namespace: dict(checkpoints) for namespace, checkpoints in namespaces.items()}
            for thread_id, namespaces in self.storage.items()
        }
        payload = pickle.dumps(
            {"storage": storage, "writes": dict(self.writes), "blobs": dict(self.blobs)},
            protocol=pickle.HIGHEST_PROTOCOL,
        )
        fd, temp_name = tempfile.mkstemp(dir=self.root_dir, prefix=".checkpoints-", suffix=".tmp")
        try:
            with os.fdopen(fd, "wb") as handle:
                handle.write(payload)
                handle.flush()
                os.fsync(handle.fileno())
            Path(temp_name).replace(self.snapshot_path)
            dir_fd = os.open(self.root_dir, os.O_RDONLY)
            try:
                os.fsync(dir_fd)
            finally:
                os.close(dir_fd)
        finally:
            Path(temp_name).unlink(missing_ok=True)

    def get_tuple(self, config):
        with self.lock_path.open("a+b") as lock:
            fcntl.flock(lock.fileno(), fcntl.LOCK_EX)
            try:
                self._merge_snapshot_unlocked()
                return super().get_tuple(config)
            finally:
                fcntl.flock(lock.fileno(), fcntl.LOCK_UN)

    def list(self, config, *, filter=None, before=None, limit=None):
        with self.lock_path.open("a+b") as lock:
            fcntl.flock(lock.fileno(), fcntl.LOCK_EX)
            try:
                self._merge_snapshot_unlocked()
                items = list(super().list(config, filter=filter, before=before, limit=limit))
            finally:
                fcntl.flock(lock.fileno(), fcntl.LOCK_UN)
        yield from items

    async def alist(self, config, *, filter=None, before=None, limit=None):
        items = await asyncio.to_thread(
            lambda: list(self.list(config, filter=filter, before=before, limit=limit))
        )
        for item in items:
            yield item

    def put(self, config, checkpoint, metadata, new_versions):
        with self.lock_path.open("a+b") as lock:
            fcntl.flock(lock.fileno(), fcntl.LOCK_EX)
            try:
                self._merge_snapshot_unlocked()
                result = super().put(config, checkpoint, metadata, new_versions)
                self._persist_snapshot_unlocked()
                return result
            finally:
                fcntl.flock(lock.fileno(), fcntl.LOCK_UN)

    def put_writes(self, config, writes, task_id, task_path=""):
        with self.lock_path.open("a+b") as lock:
            fcntl.flock(lock.fileno(), fcntl.LOCK_EX)
            try:
                self._merge_snapshot_unlocked()
                result = super().put_writes(config, writes, task_id, task_path)
                self._persist_snapshot_unlocked()
                return result
            finally:
                fcntl.flock(lock.fileno(), fcntl.LOCK_UN)

    def delete_thread(self, thread_id: str) -> None:
        with self.lock_path.open("a+b") as lock:
            fcntl.flock(lock.fileno(), fcntl.LOCK_EX)
            try:
                self._merge_snapshot_unlocked()
                super().delete_thread(thread_id)
                self._persist_snapshot_unlocked()
            finally:
                fcntl.flock(lock.fileno(), fcntl.LOCK_UN)

    async def aput(self, config, checkpoint, metadata, new_versions):
        return await asyncio.to_thread(self.put, config, checkpoint, metadata, new_versions)

    async def aput_writes(self, config, writes, task_id, task_path=""):
        return await asyncio.to_thread(self.put_writes, config, writes, task_id, task_path)

    async def adelete_thread(self, thread_id: str) -> None:
        await asyncio.to_thread(self.delete_thread, thread_id)


class IdentityIsolatingCheckpointSaver(BaseCheckpointSaver):
    """Map trusted logical identity to a physical thread key at the saver boundary."""

    def __init__(self, delegate):
        super().__init__(serde=delegate.serde)
        self.delegate = delegate

    @staticmethod
    def _physical(config):
        configurable = dict(config.get("configurable", {}))
        if configurable.get("_checkpoint_identity_v1"):
            return config
        tenant = str(configurable.get("tenant_id") or "").strip()
        user = str(configurable.get("user_id") or configurable.get("owner_user_id") or "").strip()
        logical = str(configurable.get("thread_id") or "").strip()
        if not tenant or not user or not logical:
            raise ValueError("tenant_id, user_id and thread_id are required for checkpoint isolation")
        raw = json.dumps(["checkpoint-identity-v1", tenant, user, logical], ensure_ascii=False, separators=(",", ":"))
        physical = "checkpoint:" + hashlib.sha256(raw.encode("utf-8")).hexdigest()
        configurable["logical_thread_id"] = logical
        configurable["thread_id"] = physical
        configurable["checkpoint_ns"] = configurable.get("checkpoint_ns", "")
        configurable["_checkpoint_identity_v1"] = True
        return {**config, "configurable": configurable}

    def get_tuple(self, config):
        return self.delegate.get_tuple(self._physical(config))

    def list(self, config, **kwargs):
        return self.delegate.list(self._physical(config) if config else config, **kwargs)

    def put(self, config, checkpoint, metadata, new_versions):
        return self.delegate.put(self._physical(config), checkpoint, metadata, new_versions)

    def put_writes(self, config, writes, task_id, task_path=""):
        return self.delegate.put_writes(self._physical(config), writes, task_id, task_path)

    def delete_config(self, config):
        physical = self._physical(config)["configurable"]["thread_id"]
        return self.delegate.delete_thread(physical)

    async def aget_tuple(self, config):
        return await self.delegate.aget_tuple(self._physical(config))

    async def alist(self, config, **kwargs):
        async for item in self.delegate.alist(self._physical(config) if config else config, **kwargs):
            yield item

    async def aput(self, config, checkpoint, metadata, new_versions):
        return await self.delegate.aput(self._physical(config), checkpoint, metadata, new_versions)

    async def aput_writes(self, config, writes, task_id, task_path=""):
        return await self.delegate.aput_writes(self._physical(config), writes, task_id, task_path)
