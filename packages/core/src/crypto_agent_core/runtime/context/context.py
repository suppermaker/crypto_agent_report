import hashlib
import json
import os
import uuid
from pathlib import Path
from datetime import datetime, timezone
from typing import Any, Optional

from langchain_core.runnables import RunnableConfig
from langgraph.checkpoint.base import (
    BaseCheckpointSaver,
    CheckpointMetadata,
    copy_checkpoint,
    empty_checkpoint,
)
from langgraph.config import get_config

from .file_checkpointer import FileBackedCheckpointSaver, IdentityIsolatingCheckpointSaver

checkpoint_root = Path(
    os.environ.get("CRYPTO_AGENT_CHECKPOINT_ROOT") or Path.cwd() / "output" / "checkpoints"
)
global_checkpointer = IdentityIsolatingCheckpointSaver(
    FileBackedCheckpointSaver(checkpoint_root)
)


class ThreadStateContext:
    """线程状态上下文管理器，用于存储和检索线程相关的状态信息。"""

    def __init__(
        self, checkpointer: BaseCheckpointSaver = None, thread_id: Optional[str] = None
    ):
        self.checkpointer = global_checkpointer if checkpointer is None else checkpointer
        self._thread_id = thread_id

    def _get_config(self) -> RunnableConfig:
        if self._thread_id:
            thread_id = self._thread_id
        else:
            try:
                current_config = get_config()
                thread_id = current_config["configurable"]["thread_id"]
            except (RuntimeError, KeyError) as exc:
                raise RuntimeError("a real configurable.thread_id is required") from exc
        if not str(thread_id).strip() or str(thread_id).lower() in {"default_thread", "unknown_thread"}:
            raise ValueError("a real configurable.thread_id is required")

        try:
            current_config = get_config()
            configurable = dict(current_config.get("configurable", {}))
        except (RuntimeError, KeyError):
            configurable = {}
        tenant_id = str(configurable.get("tenant_id") or os.environ.get("CRYPTO_AGENT_TENANT_ID") or "crypto_agent")
        user_id = str(configurable.get("user_id") or configurable.get("owner_user_id") or "")
        if not user_id:
            raise RuntimeError("a real configurable.user_id is required for checkpoint isolation")
        checkpoint_ns = hashlib.sha256(
            json.dumps([tenant_id, user_id], ensure_ascii=False).encode("utf-8")
        ).hexdigest()[:32]
        return RunnableConfig(
            configurable={"thread_id": thread_id, "checkpoint_ns": checkpoint_ns, "tenant_id": tenant_id, "user_id": user_id}
        )

    def get(self, key: str, default=None) -> Any:
        config = self._get_config()
        checkpoint_tuple = self.checkpointer.get_tuple(config)
        if checkpoint_tuple and checkpoint_tuple.checkpoint:
            return checkpoint_tuple.checkpoint.get("channel_values", {}).get(
                key, default
            )
        return default

    def update(self, updates: dict) -> bool:
        config = self._get_config()
        checkpoint_tuple = self.checkpointer.get_tuple(config)

        if not checkpoint_tuple:
            checkpoint = empty_checkpoint()
            checkpoint["id"] = str(uuid.uuid4())
            checkpoint["channel_values"] = dict(updates)
            checkpoint["channel_versions"] = {k: 1 for k in updates.keys()}

            metadata: CheckpointMetadata = {
                "source": "update",
                "step": 0,
                "parents": {},
            }
            new_versions = {k: 1 for k in updates.keys()}
        else:
            checkpoint = copy_checkpoint(checkpoint_tuple.checkpoint)
            checkpoint["channel_values"].update(updates)
            checkpoint["id"] = str(uuid.uuid4())
            step = checkpoint_tuple.metadata.get("step", 0)
            metadata: CheckpointMetadata = {
                "source": "update",
                "step": step + 1,
                "parents": {
                    checkpoint_tuple.checkpoint["id"]: checkpoint_tuple.checkpoint["id"]
                },
            }

            new_versions = {}
            for key in updates.keys():
                current_version = checkpoint["channel_versions"].get(key)
                new_version = self.checkpointer.get_next_version(current_version, None)
                checkpoint["channel_versions"][key] = new_version
                new_versions[key] = new_version

        checkpoint["ts"] = datetime.now(timezone.utc).isoformat()

        self.checkpointer.put(config, checkpoint, metadata, new_versions)
        return True

    def set(self, key: str, value: Any) -> bool:
        return self.update({key: value})
