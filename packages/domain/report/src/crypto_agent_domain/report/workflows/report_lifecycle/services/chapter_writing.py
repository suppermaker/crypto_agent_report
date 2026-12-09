from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field

from crypto_agent_domain.report.tools import ToolExecutor
from crypto_agent_domain.report.domain.report_manifest import (
    DETERMINISTIC_CHAPTER_IDS,
    FRONTEND_MILESTONE_CONFIG,
)

from ..lifecycle import ReportSession, ServiceResult
from .planning import ReportPlanningService
from ..writer import ChapterWritingError, ChapterWritingServiceFacade
from ..writer.errors import chapter_failure_detail as _chapter_failure_detail
from ..writer.progress import notify as _notify
from ..writer.service_facade import (
    _chapter_dependencies,
    _core_info_from_key_info,
    _has_present_value,
    _post_process_chapter_payload,
    _system_info_source_from_state,
)


class ChapterWritingInput(BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True)

    report_plan: list[dict[str, str]] | None = None
    dependency_map: dict[str, list[str]] | None = None
    context_state: dict[str, Any] = Field(default_factory=dict)
    initial_generated_data: dict[str, Any] = Field(default_factory=dict)
    generated_data_path: str | None = None
    writer_output_dir: str | None = None
    database_url: str | None = Field(default=None, exclude=True, repr=False)
    writer_revision: str = "1"
    force_clear: bool = True
    target_chapter_ids: list[str] | None = None
    generation_mode: Literal["deterministic_only", "with_llm"] = "deterministic_only"
    max_concurrency: int = Field(default=4, ge=1)
    writer_llm: Any = Field(default=None, exclude=True)
    writer_llm_routes: dict[str, Any] = Field(default_factory=dict, exclude=True)
    session_store: Any = Field(default=None, exclude=True)
    retrieval_runtime: Any = Field(default=None, exclude=True)
    progress_callback: Any = Field(default=None, exclude=True)
    max_model_calls: int | None = Field(default=None, ge=1)
    max_total_tokens: int | None = Field(default=None, ge=1)


class ChapterWritingResult(BaseModel):
    report_plan: list[dict[str, str]]
    writer_batches: list[list[str]]
    generated_data_path: str | None = None
    writer_run_id: str | None = None
    generated_data: dict[str, Any]
    written_chapter_ids: list[str] = Field(default_factory=list)
    skipped_chapter_ids: list[str] = Field(default_factory=list)
    blocked_chapter_ids: list[str] = Field(default_factory=list)
    failed_chapters: list[dict[str, Any]] = Field(default_factory=list)
    section_evidence_map: dict[str, list[str]] = Field(default_factory=dict)
    retrieval_manifest_path: str | None = None
    chapter_evidence_bundles: dict[str, dict[str, Any]] = Field(default_factory=dict)
    evidence_quality_reports: dict[str, dict[str, Any]] = Field(default_factory=dict)
    model_usage: list[dict[str, Any]] = Field(default_factory=list)
    model_calls: int = 0
    accounted_tokens: int = 0


class ChapterWritingService:
    """Compatibility facade for the report writer service."""

    def __init__(
        self,
        *,
        tool_executor: ToolExecutor | None = None,
        planning_service: ReportPlanningService | None = None,
    ) -> None:
        self._facade = ChapterWritingServiceFacade(
            result_model=ChapterWritingResult,
            tool_executor=tool_executor,
            planning_service=planning_service,
        )
        self.tool_executor = self._facade.tool_executor
        self.planning_service = self._facade.planning_service

    async def write(
        self,
        session: ReportSession,
        payload: ChapterWritingInput,
    ) -> ServiceResult:
        return await self._facade.write(session, payload)
