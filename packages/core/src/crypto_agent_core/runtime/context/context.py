import uuid
from datetime import datetime, timezone
from typing import Any, Optional

from langchain_core.runnables import RunnableConfig
from langgraph.checkpoint.base import (
    BaseCheckpointSaver,
    CheckpointMetadata,
    copy_checkpoint,
    empty_checkpoint,
)
from langgraph.checkpoint.memory import MemorySaver
from langgraph.config import get_config

global_checkpointer = MemorySaver()


class ThreadStateContext:
    """线程状态上下文管理器，用于存储和检索线程相关的状态信息。"""

    def __init__(
        self, checkpointer: BaseCheckpointSaver = None, thread_id: Optional[str] = None
    ):
        self.checkpointer = checkpointer or global_checkpointer
        self._thread_id = thread_id

    def _get_config(self) -> RunnableConfig:
        if self._thread_id:
            thread_id = self._thread_id
        else:
            try:
                current_config = get_config()
                thread_id = current_config["configurable"]["thread_id"]
            except (RuntimeError, KeyError):
                thread_id = "default_thread"

        return RunnableConfig(
            configurable={"thread_id": thread_id, "checkpoint_ns": ""}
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

        try:
            self.checkpointer.put(config, checkpoint, metadata, new_versions)
            return True
        except Exception as e:
            print(f"Failed to update checkpoint: {e}")
            return False

    def set(self, key: str, value: Any) -> bool:
        return self.update({key: value})
