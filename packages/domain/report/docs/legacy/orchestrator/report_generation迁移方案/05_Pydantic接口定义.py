"""report_generation 迁移完成态接口草案 v2（Pydantic v2 + LangGraph TypedDict）

日期：2026-05-06

说明：
- 本文件位于 docs 下，是方案契约草案，不应被业务代码直接导入。
- 运行时代码应落在 workflows/orchestrator/lifecycle、workflows/orchestrator/services
  与 report/tools/report_tools 下。
- v2 与 v1 的差异：
  * 新增 DataCollectionInputModel、DataCollectionResultModel、PrepareGenerationContextOutputModel。
  * MaterialIngestionResultModel 增加 structured_snapshot、tool_issues 字段，对齐
    workflows/orchestrator/services/material_ingestion.py 的实际产出。
  * ReportGenerationState 增加 key_info_chapter、collection_source、collection_url、
    chapter_specs、generated_content、final_message 等当前实际状态字段。
  * 增加 IntentKindEnum 与 LifecycleNodeName 枚举，明确顶层 13 节点 DAG。
  * MigrationPhase 调整为 v2 的 0–10 阶段。
"""

from __future__ import annotations

from enum import StrEnum
from pathlib import Path
from typing import Annotated, Any, Literal, TypedDict

from langgraph.graph.message import add_messages
from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


def replace(_old: Any, new: Any) -> Any:
    """LangGraph reducer：始终用新值覆盖旧值，防止大字段累加。"""
    return new


# =====================================================================
# Lifecycle 状态切片
# =====================================================================


class IntentKindEnum(StrEnum):
    GENERATE_REPORT = "generate_report"
    MANAGE_MATERIALS = "manage_materials"
    ASK_REPORT = "ask_report"
    EDIT_REPORT = "edit_report"


class LifecycleNodeName(StrEnum):
    """orchestrator graph 13 节点。"""

    ORCHESTRATOR = "orchestrator"
    LOAD_SESSION = "load_session"
    PARSE_INTENT = "parse_intent"
    INGEST_MATERIALS = "ingest_materials"
    SYNC_COLLECTED_INFO = "sync_collected_info"
    PREPARE_GENERATION_CONTEXT = "prepare_generation_context"
    PLAN_REPORT = "plan_report"
    WRITE_CHAPTERS = "write_chapters"
    RENDER_REPORT = "render_report"
    AUDIT_REPORT = "audit_report"
    PUBLISH_REPORT = "publish_report"
    RETRIEVE_REPORT_CONTEXT = "retrieve_report_context"
    BUILD_EDIT_PLAN = "build_edit_plan"
    APPLY_SECTION_PATCH = "apply_section_patch"


class CollectionSource(StrEnum):
    ONLINE = "online"
    SESSION = "session"
    INITIAL_GENERATED_DATA = "initial_generated_data"


class ReportGenerationState(TypedDict, total=False):
    """report_generation 迁移完成后 orchestrator lifecycle 使用的状态切片。"""

    thread_id: str
    owner_user_id: str
    orchestrator_lifecycle: bool
    intent_kind: str

    report_session: Annotated[Any, replace]
    user_intent: Annotated[Any, replace]
    service_result: Annotated[Any, replace]

    # 材料入库
    material_ingestion_result: Annotated[dict[str, Any], replace]
    file_list: Annotated[list[dict[str, Any]], replace]
    current_files: Annotated[list[dict[str, Any]], replace]
    file_vector_uri: Annotated[list[str], replace]
    key_info: Annotated[dict[str, Any], replace]
    core_info: Annotated[dict[str, Any], replace]
    system_key_info_chapter2: Annotated[dict[str, dict[str, Any]], replace]

    # 数据收集
    key_info_chapter: Annotated[dict[str, Any], replace]
    collection_source: Annotated[str, replace]
    collection_url: Annotated[str, replace]

    # 规划与写作
    report_plan: Annotated[list[dict[str, Any]], replace]
    chapter_specs: Annotated[dict[str, Any], replace]
    dependency_map: Annotated[dict[str, list[str]], replace]
    generated_data_path: Annotated[str, replace]
    generated_content: Annotated[dict[str, Any], replace]
    writer_batches: Annotated[list[list[str]], replace]

    # 渲染、审核、发布
    report_draft_path: Annotated[str, replace]
    final_report_path: Annotated[str, replace]
    audit_result: Annotated[dict[str, Any], replace]

    lifecycle_status: Annotated[str, replace]
    lifecycle_error: Annotated[dict[str, Any], replace]
    final_message: Annotated[str, replace]
    active_report_id: Annotated[str, replace]
    active_version_id: Annotated[str, replace]
    artifact_status: Annotated[str, replace]
    section_count: Annotated[int, replace]
    evidence_count: Annotated[int, replace]

    # 上下文工程
    snapshot: Annotated[dict[str, Any], replace]
    summaries: Annotated[dict[str, str], replace]
    ctx_artifacts: Annotated[dict[str, dict[str, Any]], replace]
    ctx_buffer: Annotated[str, replace]
    messages: Annotated[list[Any], add_messages]

    # ask / edit 保留路径
    report_context: Annotated[dict[str, Any], replace]
    edit_plan: Annotated[dict[str, Any], replace]
    section_patch_result: Annotated[dict[str, Any], replace]


# =====================================================================
# 公共枚举
# =====================================================================


class MigrationPhase(StrEnum):
    BASELINE = "baseline"
    SCHEMA = "schema"
    PROMPT_LOADER = "prompt_loader"
    WRITER_ALGORITHMS = "writer_algorithms"
    RENDERING = "rendering"
    PREPROCESSOR = "preprocessor"
    AUDIT = "audit"
    DATA_COLLECTION = "data_collection"
    WRITER_OUTPUT = "writer_output"
    SMOKE = "smoke"
    DELETE_OLD_DIR = "delete_old_dir"


class MigrationStatus(StrEnum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    BLOCKED = "blocked"
    PASSED = "passed"
    FAILED = "failed"


class ServiceStatus(StrEnum):
    SUCCEEDED = "succeeded"
    FAILED = "failed"
    SKIPPED = "skipped"
    BLOCKED = "blocked"


class ReportGenerationErrorCode(StrEnum):
    SCHEMA_MISMATCH = "schema_mismatch"
    SECTION_NOT_FOUND = "section_not_found"
    SECTION_SCHEMA_INVALID = "section_schema_invalid"
    PROMPT_NOT_FOUND = "prompt_not_found"
    TOOL_EXECUTION_FAILED = "tool_execution_failed"
    EXTERNAL_SERVICE_FAILED = "external_service_failed"
    EVIDENCE_NOT_FOUND = "evidence_not_found"
    PATH_OUTSIDE_ALLOWED_ROOT = "path_outside_allowed_root"
    OLD_REFERENCE_REMAINING = "old_reference_remaining"
    TEMPLATE_NOT_FOUND = "template_not_found"
    AUDIT_FAILED = "audit_failed"
    PUBLISH_CONFLICT = "publish_conflict"


class QualityGateResultModel(BaseModel):
    """阶段硬闸门结果。"""

    model_config = ConfigDict(extra="ignore")

    gate: str = Field(..., min_length=1)
    passed: bool
    message: str = ""
    command: str | None = None
    error_code: ReportGenerationErrorCode | None = None
    error_details: dict[str, str | int | float | bool | None] = Field(default_factory=dict)

    @model_validator(mode="after")
    def validate_failure_has_message(self) -> "QualityGateResultModel":
        if not self.passed and not self.message:
            raise ValueError("failed quality gate must provide message")
        return self


class ServiceResultModel(BaseModel):
    """service 层统一返回信封。"""

    model_config = ConfigDict(extra="ignore")

    status: ServiceStatus
    data: dict[str, Any] = Field(default_factory=dict)
    gate_results: list[QualityGateResultModel] = Field(default_factory=list)
    error_code: ReportGenerationErrorCode | None = None
    error_details: dict[str, str | int | float | bool | None] = Field(default_factory=dict)
    message: str = ""

    @model_validator(mode="after")
    def validate_failed_result(self) -> "ServiceResultModel":
        if self.status == ServiceStatus.FAILED and self.error_code is None:
            raise ValueError("failed service result must provide error_code")
        return self


# =====================================================================
# Schema / Prompt Loader 资源
# =====================================================================


class ReportStructureItemModel(BaseModel):
    """报告计划中的章节条目。"""

    model_config = ConfigDict(extra="forbid")

    id: str = Field(..., min_length=1)
    title: str = Field(..., min_length=1)


class ChapterSchemaModel(BaseModel):
    """章节 schema：prompt、字段切片、前置章节依赖与图片依赖。"""

    model_config = ConfigDict(extra="forbid")

    prompts: list[str] = Field(default_factory=list)
    key_info_filter: list[str] | None = None
    dep_chapters: list[str] = Field(default_factory=list)
    dep_pictures: list[str] = Field(default_factory=list)


class ReportSchemaSnapshotModel(BaseModel):
    """schema repository 完整快照，用于测试与 smoke 记录。"""

    model_config = ConfigDict(extra="ignore")

    structure: list[ReportStructureItemModel]
    chapter_schemas: dict[str, ChapterSchemaModel]
    schema_hash: str = Field(..., min_length=8)

    @model_validator(mode="after")
    def validate_all_structure_ids_have_schema(self) -> "ReportSchemaSnapshotModel":
        missing = [item.id for item in self.structure if item.id not in self.chapter_schemas]
        if missing:
            raise ValueError(f"chapter schema missing for structure ids: {missing}")
        return self


class PromptMetadataModel(BaseModel):
    """markdown prompt frontmatter。"""

    model_config = ConfigDict(extra="ignore")

    name: str = Field(..., min_length=1)
    source_path: str = Field(..., min_length=1)
    body_start: int = Field(..., ge=0)


class PromptLoadResultModel(BaseModel):
    """prompt loader 输出。"""

    model_config = ConfigDict(extra="ignore")

    prompt_name: str
    prompt_text: str
    source_path: str
    cache_hit: bool = False


# =====================================================================
# 材料入库
# =====================================================================


class MaterialIngestionInputModel(BaseModel):
    """材料入库服务输入。"""

    model_config = ConfigDict(arbitrary_types_allowed=True, extra="ignore")

    messages: list[Any] = Field(default_factory=list, exclude=True)
    existing_files: list[dict[str, Any]] = Field(default_factory=list)
    resolved_files: list[dict[str, Any]] = Field(default_factory=list)
    existing_vector_uris: list[str] = Field(default_factory=list)
    data_dir: str | None = None
    user_text: str = ""
    text_chunks: list[str] = Field(default_factory=list)
    prompts: list[dict[str, Any]] = Field(default_factory=list)
    conflict_resolution: bool = True
    context_state: dict[str, Any] = Field(default_factory=dict)
    runtime: Any = Field(default=None, exclude=True)


class StructuredInfoSnapshotModel(BaseModel):
    """结构化信息快照（作为 evidence 写入 lifecycle store）。"""

    model_config = ConfigDict(extra="ignore")

    structured_info: dict[str, Any] = Field(default_factory=dict)
    core_info: dict[str, Any] = Field(default_factory=dict)
    key_info: dict[str, Any] = Field(default_factory=dict)
    system_key_info_chapter2: dict[str, Any] = Field(default_factory=dict)
    snapshot_hash: str | None = None


class MaterialIngestionResultModel(BaseModel):
    """材料入库服务输出。

    与 services/material_ingestion.py::MaterialIngestionResult 对齐：
    - structured_snapshot 与 tool_issues 是 v1 缺失的字段，v2 补回。
    """

    model_config = ConfigDict(extra="ignore")

    file_list: list[dict[str, Any]] = Field(default_factory=list)
    current_files: list[dict[str, Any]] = Field(default_factory=list)
    file_vector_uri: list[str] = Field(default_factory=list)
    evidence_ids: list[str] = Field(default_factory=list)
    duplicate_evidence_ids: list[str] = Field(default_factory=list)
    structured_snapshot: StructuredInfoSnapshotModel | None = None
    core_info: dict[str, Any] = Field(default_factory=dict)
    key_info: dict[str, Any] = Field(default_factory=dict)
    system_key_info_chapter2: dict[str, dict[str, Any]] = Field(default_factory=dict)
    tool_issues: list[dict[str, Any]] = Field(default_factory=list)


# =====================================================================
# 数据收集（v2 新增）
# =====================================================================


class DataCollectionInputModel(BaseModel):
    """数据收集服务输入。

    对齐 services/data_collection.py::DataCollectionInput。
    数据来源优先级：online_edit_base_api 配置 → 在线系统；否则使用 session 中已提取信息。
    """

    model_config = ConfigDict(arbitrary_types_allowed=True, extra="ignore")

    key_info: dict[str, Any] = Field(default_factory=dict)
    core_info: dict[str, Any] = Field(default_factory=dict)
    system_key_info_chapter2: dict[str, Any] = Field(default_factory=dict)
    key_info_chapter: dict[str, Any] = Field(default_factory=dict)
    online_edit_base_api: str | None = None
    user_jump_url: str | None = None
    project_id: str = "3"
    file_id: str = "1"
    version_id: str = "1"


class DataCollectionResultModel(BaseModel):
    """数据收集服务输出（save_extracted 与 load_for_generation 共用）。"""

    model_config = ConfigDict(extra="ignore")

    collection_source: CollectionSource
    key_info_chapter: dict[str, Any] = Field(default_factory=dict)
    key_info: dict[str, Any] = Field(default_factory=dict)
    core_info: dict[str, Any] = Field(default_factory=dict)
    system_key_info_chapter2: dict[str, Any] = Field(default_factory=dict)
    collection_url: str | None = None


class PrepareGenerationContextOutputModel(BaseModel):
    """prepare_generation_context 节点的状态更新。"""

    model_config = ConfigDict(extra="ignore")

    collection_source: CollectionSource | None = None
    collection_url: str | None = None
    key_info_chapter: dict[str, Any] = Field(default_factory=dict)
    key_info: dict[str, Any] = Field(default_factory=dict)
    core_info: dict[str, Any] = Field(default_factory=dict)
    system_key_info_chapter2: dict[str, Any] = Field(default_factory=dict)
    fallback_to_initial_generated_data: bool = False


class SyncCollectedInfoOutputModel(BaseModel):
    """sync_collected_info 节点的状态更新。"""

    model_config = ConfigDict(extra="ignore")

    collection_source: CollectionSource
    collection_url: str | None = None
    key_info_chapter: dict[str, Any] = Field(default_factory=dict)
    key_info: dict[str, Any] = Field(default_factory=dict)
    core_info: dict[str, Any] = Field(default_factory=dict)
    system_key_info_chapter2: dict[str, Any] = Field(default_factory=dict)
    final_message: str = ""
    lifecycle_status: Literal["passed", "failed"] = "passed"


# =====================================================================
# 规划
# =====================================================================


class ReportPlanningInputModel(BaseModel):
    """计划加载输入。"""

    model_config = ConfigDict(extra="forbid")

    chapter_ids: list[str] | None = None


class ReportChapterPlanItemModel(BaseModel):
    """单章节计划规格。"""

    model_config = ConfigDict(extra="forbid")

    id: str
    title: str
    prompts: list[str] = Field(default_factory=list)
    key_info_filter: list[str] | None = None
    dep_chapters: list[str] = Field(default_factory=list)
    dep_pictures: list[str] = Field(default_factory=list)


class ReportPlanningResultModel(BaseModel):
    """计划加载输出。"""

    model_config = ConfigDict(extra="ignore")

    report_plan: list[ReportStructureItemModel]
    chapter_specs: dict[str, ReportChapterPlanItemModel]
    dependency_map: dict[str, list[str]]
    picture_dependency_map: dict[str, list[str]]
    prompt_map: dict[str, list[str]]


# =====================================================================
# 章节写作
# =====================================================================


class ChapterWritingMode(StrEnum):
    DETERMINISTIC_ONLY = "deterministic_only"
    WITH_LLM = "with_llm"


class ChapterWritingInputModel(BaseModel):
    """章节写作服务输入。"""

    model_config = ConfigDict(arbitrary_types_allowed=True, extra="ignore")

    report_plan: list[dict[str, str]] | None = None
    dependency_map: dict[str, list[str]] | None = None
    context_state: dict[str, Any] = Field(default_factory=dict)
    initial_generated_data: dict[str, Any] = Field(default_factory=dict)
    generated_data_path: str | None = None
    writer_output_dir: str | None = None
    writer_output_root: str | None = None
    force_clear: bool = True
    generation_mode: ChapterWritingMode = ChapterWritingMode.DETERMINISTIC_ONLY
    max_concurrency: int = Field(default=4, ge=1)
    writer_llm: Any = Field(default=None, exclude=True)
    session_store: Any = Field(default=None, exclude=True)


class ChapterWritingResultModel(BaseModel):
    """章节写作服务输出。"""

    model_config = ConfigDict(extra="ignore")

    report_plan: list[dict[str, str]]
    writer_batches: list[list[str]]
    generated_data_path: str
    generated_data: dict[str, Any]
    written_chapter_ids: list[str] = Field(default_factory=list)
    skipped_chapter_ids: list[str] = Field(default_factory=list)


# =====================================================================
# 渲染
# =====================================================================


class ReportRenderingInputModel(BaseModel):
    """渲染服务输入。"""

    model_config = ConfigDict(extra="forbid")

    generated_data_path: str
    generated_data_roots: list[str] = Field(default_factory=list)
    template_path: str | None = None
    template_roots: list[str] = Field(default_factory=list)
    output_dir: str | None = None
    output_root: str | None = None
    render_context: dict[str, Any] = Field(default_factory=dict)

    @model_validator(mode="after")
    def validate_roots(self) -> "ReportRenderingInputModel":
        if not self.generated_data_roots:
            raise ValueError("generated_data_roots is required")
        if not self.template_roots:
            raise ValueError("template_roots is required")
        if self.output_dir and not self.output_root:
            raise ValueError("output_root is required when output_dir is customized")
        return self


class ReportRenderingResultModel(BaseModel):
    """渲染服务输出。"""

    model_config = ConfigDict(extra="ignore")

    template_path: str
    generated_data_path: str
    report_draft_path: str
    render_key_count: int = Field(..., ge=0)


# =====================================================================
# 审核
# =====================================================================


class AuditIssueModel(BaseModel):
    """审核问题。"""

    model_config = ConfigDict(extra="ignore")

    code: str
    message: str
    evidence_ref: str | None = None
    severity: Literal["info", "warning", "error"] = "warning"


class AuditResultModel(BaseModel):
    """审核结果。"""

    model_config = ConfigDict(extra="ignore")

    passed: bool
    integrity_passed: bool
    consistency_passed: bool
    issues: list[AuditIssueModel] = Field(default_factory=list)
    audit_ref: str | None = None


class ReportAuditingInputModel(BaseModel):
    """审核服务输入。"""

    model_config = ConfigDict(extra="forbid")

    report_draft_path: str
    report_draft_roots: list[str] = Field(default_factory=list)
    key_info: dict[str, Any] = Field(default_factory=dict)

    @field_validator("report_draft_roots")
    @classmethod
    def validate_report_draft_roots(cls, value: list[str]) -> list[str]:
        if not value:
            raise ValueError("report_draft_roots is required")
        return value


# =====================================================================
# 发布
# =====================================================================


class ReportPublishingInputModel(BaseModel):
    """发布服务输入。"""

    model_config = ConfigDict(extra="ignore")

    report_id: str | None = None
    parent_version_id: str | None = None
    writer_artifact_ref: str | None = None
    generated_data_path: str | None = None
    generated_data_roots: list[str] = Field(default_factory=list)
    report_draft_path: str | None = None
    report_draft_roots: list[str] = Field(default_factory=list)
    final_report_path: str
    final_report_roots: list[str] = Field(default_factory=list)
    download_ref: str | None = None
    audit_result: AuditResultModel | dict[str, Any] | None = None
    user_intent: dict[str, Any] | None = None
    operation_id: str | None = None
    section_titles: dict[str, str] = Field(default_factory=dict)

    @field_validator("final_report_roots")
    @classmethod
    def validate_final_report_roots(cls, value: list[str]) -> list[str]:
        if not value:
            raise ValueError("final_report_roots is required")
        return value


# =====================================================================
# 工具系统 I/O
# =====================================================================


class WriterArtifactStoreInputModel(BaseModel):
    """writer artifact 工具输入。"""

    model_config = ConfigDict(extra="forbid")

    action: Literal["init", "load", "save"]
    thread_id: str | None = None
    path: str | None = None
    output_dir: str | None = None
    output_root: str | None = None
    force_clear: bool = False
    payload: dict[str, Any] = Field(default_factory=dict)

    @model_validator(mode="after")
    def validate_action_fields(self) -> "WriterArtifactStoreInputModel":
        if self.action == "init" and not self.thread_id:
            raise ValueError("thread_id is required for init")
        if self.action in {"load", "save"} and not self.path:
            raise ValueError("path is required for load/save")
        return self


class WriterArtifactStoreOutputModel(BaseModel):
    """writer artifact 工具输出。"""

    model_config = ConfigDict(extra="ignore")

    path: str
    payload: dict[str, Any] = Field(default_factory=dict)


class DependencyContextInputModel(BaseModel):
    """依赖上下文工具输入。"""

    model_config = ConfigDict(extra="forbid")

    action: Literal["build_batches", "format_context"]
    report_plan: list[dict[str, Any]] = Field(default_factory=list)
    dependency_map: dict[str, list[str]] = Field(default_factory=dict)
    generated_data: dict[str, Any] = Field(default_factory=dict)
    dependency_ids: list[str] = Field(default_factory=list)


class DependencyContextOutputModel(BaseModel):
    """依赖上下文工具输出。"""

    model_config = ConfigDict(extra="ignore")

    batches: list[list[str]] = Field(default_factory=list)
    context_text: str = ""


class ScoreSummaryInputModel(BaseModel):
    """确定性章节计算工具输入。"""

    model_config = ConfigDict(extra="forbid")

    chapter_id: str
    all_data: dict[str, Any] = Field(default_factory=dict)
    state_info: dict[str, Any] = Field(default_factory=dict)


class ScoreSummaryOutputModel(BaseModel):
    """确定性章节计算工具输出。"""

    model_config = ConfigDict(extra="ignore")

    chapter_id: str
    payload: dict[str, Any]


# =====================================================================
# 迁移与 smoke 记录
# =====================================================================


class MigrationStepModel(BaseModel):
    """迁移步骤记录。"""

    model_config = ConfigDict(extra="ignore")

    phase: MigrationPhase
    status: MigrationStatus
    source_paths: list[str] = Field(default_factory=list)
    target_paths: list[str] = Field(default_factory=list)
    old_references_before: list[str] = Field(default_factory=list)
    old_references_after: list[str] = Field(default_factory=list)
    gates: list[QualityGateResultModel] = Field(default_factory=list)
    notes: str = ""


class SmokeStepModel(BaseModel):
    """真实输入 smoke 步骤。"""

    model_config = ConfigDict(extra="ignore")

    name: str
    status: Literal["passed", "failed", "blocked", "skipped"]
    detail: str = ""
    metadata: dict[str, Any] = Field(default_factory=dict)


class FullGenerationAcceptanceModel(BaseModel):
    """完整报告生成的最低验收信封。"""

    model_config = ConfigDict(extra="ignore")

    material_ingestion_passed: bool = False
    data_collection_passed: bool = False
    planning_passed: bool = False
    writing_passed: bool = False
    rendering_passed: bool = False
    auditing_passed: bool = False
    publishing_passed: bool = False
    writer_artifact_path: str | None = None
    report_draft_path: str | None = None
    active_report_id: str | None = None
    active_version_id: str | None = None
    artifact_status: str | None = None
    section_count: int = Field(0, ge=0)
    evidence_count: int = Field(0, ge=0)

    @property
    def passed(self) -> bool:
        return (
            self.material_ingestion_passed
            and self.planning_passed
            and self.writing_passed
            and self.rendering_passed
            and self.auditing_passed
            and self.publishing_passed
            and bool(self.writer_artifact_path)
            and bool(self.report_draft_path)
            and bool(self.active_report_id)
            and bool(self.active_version_id)
            and self.artifact_status == "published"
            and self.section_count >= 1
            and self.evidence_count >= 1
        )


class SmokeReportModel(BaseModel):
    """真实输入 smoke 输出。"""

    model_config = ConfigDict(extra="ignore")

    status: Literal["passed", "failed", "blocked"]
    input_path: str
    thread_id: str
    user_id: str
    active_report_id: str | None = None
    active_version_id: str | None = None
    artifact_status: str | None = None
    section_count: int = Field(0, ge=0)
    evidence_count: int = Field(0, ge=0)
    steps: list[SmokeStepModel] = Field(default_factory=list)
    full_generation: FullGenerationAcceptanceModel | None = None

    @model_validator(mode="after")
    def validate_passed_report(self) -> "SmokeReportModel":
        if self.status == "passed":
            if not self.active_report_id or not self.active_version_id:
                raise ValueError("passed smoke must provide active report and version ids")
            if self.artifact_status != "published":
                raise ValueError("passed smoke must publish artifact")
            required = {
                "material_ingestion",
                "planning",
                "writing",
                "rendering",
                "auditing",
                "publishing",
            }
            passed_steps = {step.name for step in self.steps if step.status == "passed"}
            if not required.issubset(passed_steps):
                raise ValueError(
                    f"passed smoke must include full generation steps: {sorted(required)}"
                )
            if self.full_generation is not None and not self.full_generation.passed:
                raise ValueError("passed smoke full_generation acceptance must pass")
        return self


# =====================================================================
# 路径校验辅助
# =====================================================================


def assert_path_under_roots(path: str, roots: list[str]) -> Path:
    """文档契约辅助函数：路径必须位于允许根目录下。"""
    target = Path(path).expanduser().resolve()
    resolved_roots = [Path(root).expanduser().resolve() for root in roots]
    if not any(_is_relative_to(target, root) for root in resolved_roots):
        raise ValueError("path is outside allowed roots")
    return target


def _is_relative_to(path: Path, root: Path) -> bool:
    try:
        path.relative_to(root)
        return True
    except ValueError:
        return False
