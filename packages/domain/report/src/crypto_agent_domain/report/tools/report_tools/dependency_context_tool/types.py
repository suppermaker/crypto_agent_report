from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator


class DependencyContextInput(BaseModel):
    """writer 依赖上下文工具输入。"""

    model_config = ConfigDict(extra="ignore")

    action: Literal["build_batches", "format_context"]
    report_plan: list[dict[str, Any]] = Field(default_factory=list)
    dependency_map: dict[str, list[str]] = Field(default_factory=dict)
    generated_data: dict[str, Any] = Field(default_factory=dict)
    dependency_ids: list[str] = Field(default_factory=list)

    @model_validator(mode="after")
    def validate_action_inputs(self) -> "DependencyContextInput":
        if self.action == "build_batches" and not self.report_plan:
            raise ValueError("report_plan is required when action='build_batches'.")
        if self.action == "format_context" and not self.dependency_ids:
            raise ValueError("dependency_ids is required when action='format_context'.")
        return self


class DependencyContextOutput(BaseModel):
    """writer 依赖上下文工具输出。"""

    model_config = ConfigDict(extra="ignore")

    batches: list[list[str]] = Field(default_factory=list)
    context_text: str = ""
