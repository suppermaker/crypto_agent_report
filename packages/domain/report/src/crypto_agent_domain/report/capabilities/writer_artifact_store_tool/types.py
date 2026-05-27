from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator


class WriterArtifactStoreInput(BaseModel):
    """writer 中间产物读写工具输入。"""

    model_config = ConfigDict(extra="ignore")

    action: Literal["init", "load", "save"]
    path: str | None = None
    thread_id: str | None = None
    output_dir: str | None = None
    force_clear: bool = False
    payload: dict[str, Any] | None = None

    @model_validator(mode="after")
    def validate_action_inputs(self) -> "WriterArtifactStoreInput":
        if self.action == "init" and not self.thread_id:
            raise ValueError("thread_id is required when action='init'.")
        if self.action in {"load", "save"} and not self.path:
            raise ValueError("path is required when action is 'load' or 'save'.")
        if self.action == "save" and self.payload is None:
            raise ValueError("payload is required when action='save'.")
        return self


class WriterArtifactStoreOutput(BaseModel):
    """writer 中间产物读写工具输出。"""

    model_config = ConfigDict(extra="ignore")

    path: str
    payload: dict[str, Any] = Field(default_factory=dict)
