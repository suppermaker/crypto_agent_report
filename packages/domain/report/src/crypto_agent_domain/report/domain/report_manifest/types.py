from __future__ import annotations

from pydantic import BaseModel, Field


class WriterExecutionManifest(BaseModel):
    """Writer execution policy that is independent from orchestration code."""

    deterministic_chapter_ids: set[str] = Field(default_factory=set)
    frontend_milestones: dict[str, str] = Field(default_factory=dict)
    default_max_concurrency: int = Field(default=3, ge=1)
