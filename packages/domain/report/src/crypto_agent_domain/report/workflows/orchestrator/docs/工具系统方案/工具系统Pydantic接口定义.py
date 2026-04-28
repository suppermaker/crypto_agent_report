"""
Report 智能体工具系统核心接口定义（Pydantic v2 + LangGraph TypedDict）
务实版：面向三阶段工具系统完成态，State 用 TypedDict，工具 I/O 与 session 协议用 Pydantic
"""

from __future__ import annotations

import operator
from typing import Annotated, Any, Literal, NotRequired, TypedDict

from langchain_core.messages import AnyMessage
from langgraph.graph.message import add_messages
from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


# ===========================================================================
# LangGraph State（工具系统相关主状态，TypedDict 原生，不用 Pydantic）
# ===========================================================================


class ReportToolSystemState(TypedDict):
    """
    report 域图运行时共享状态

    约定：
    - messages 使用 add_messages，保持 LangGraph 原生追加行为
    - 其余大字段默认 operator.replace，避免上下文持续堆积
    - 阶段 2 / 3 新增字段直接收进统一状态，不再散落在节点局部变量
    """

    # 会话身份
    thread_id: Annotated[str, operator.replace]
    user_id: Annotated[str, operator.replace]

    # 消息历史
    messages: Annotated[list[AnyMessage], add_messages]

    # 原始输入与附件
    user_input: Annotated[str, operator.replace]
    file_list: Annotated[list[dict[str, Any]], operator.replace]
    file_content: Annotated[list[dict[str, Any]], operator.replace]
    current_files: Annotated[list[dict[str, Any]], operator.replace]

    # preprocessor 中间结果
    file_vector_uri: Annotated[list[str], operator.replace]
    document_embedding_failures: NotRequired[Annotated[list[dict[str, Any]], operator.replace]]
    structured_info_validation_issues: NotRequired[Annotated[list[dict[str, Any]], operator.replace]]
    key_info: Annotated[dict[str, Any], operator.replace]
    core_info: Annotated[dict[str, Any], operator.replace]
    key_info_chapter: Annotated[dict[str, dict[str, Any]], operator.replace]
    system_key_info_chapter2: Annotated[dict[str, dict[str, Any]], operator.replace]
    info_end: Annotated[bool, operator.replace]
    user_message: Annotated[str, operator.replace]

    # writer / renderer 中间产物
    report_plan: Annotated[list[dict[str, Any]], operator.replace]
    generated_content: Annotated[dict[str, Any], operator.replace]
    generated_data_path: Annotated[str, operator.replace]
    report_draft_path: Annotated[str, operator.replace]
    writer_chapter_index: Annotated[int, operator.replace]
    writer_batch_index: Annotated[int, operator.replace]
    writer_batches: Annotated[list[list[str]], operator.replace]

    # 最终产出
    final_report_path: Annotated[str, operator.replace]
    final_message: Annotated[str, operator.replace]


# ===========================================================================
# 通用值对象（Pydantic）
# ===========================================================================


class FileDescriptor(BaseModel):
    """
    消息中声明的附件引用。
    至少提供 id 或 filename 之一，允许保留上游透传字段。
    """

    model_config = ConfigDict(extra="ignore")

    id: str | None = Field(default=None, description="OpenWebUI 或上游系统中的文件 ID")
    filename: str | None = Field(default=None, description="文件名")
    type: str | None = Field(default=None, description="多模态消息项类型，通常是 file")

    @model_validator(mode="after")
    def validate_identity(self) -> "FileDescriptor":
        if not self.id and not self.filename:
            raise ValueError("file descriptor must provide at least one of `id` or `filename`.")
        return self


class ResolvedFileContent(BaseModel):
    """
    已解析的附件详情或正文对象。
    允许额外字段透传，避免把上游 HTTP 返回裁得过薄。
    """

    model_config = ConfigDict(extra="ignore")

    id: str | None = Field(default=None, description="文件 ID")
    filename: str | None = Field(default=None, description="文件名")
    content: str | None = Field(default=None, description="正文或提取文本")
    mime_type: str | None = Field(default=None, description="MIME 类型")
    uri: str | None = Field(default=None, description="上游返回的访问 URI 或中间 URI")


class ToolExecutionContextModel(BaseModel):
    """
    工具统一执行上下文。
    不允许各个工具自己从 state / config / runtime 中零散拼装。
    """

    model_config = ConfigDict(extra="ignore")

    thread_id: str | None = Field(default=None, description="当前会话 thread_id")
    user_id: str | None = Field(default=None, description="当前用户 ID")
    allowed_roots: list[str] = Field(default_factory=list, description="文件工具允许访问的根目录")
    message_content: Any = Field(default=None, description="多模态消息原始内容")
    file_list: list[FileDescriptor] = Field(default_factory=list, description="消息声明的附件列表")
    file_content: list[ResolvedFileContent] = Field(default_factory=list, description="已解析附件详情或正文")
    state: dict[str, Any] = Field(default_factory=dict, description="workflow 当前状态快照")
    configurable: dict[str, Any] = Field(default_factory=dict, description="RunnableConfig.configurable")
    metadata: dict[str, Any] = Field(default_factory=dict, description="执行过程附加元数据")

    @field_validator("allowed_roots")
    @classmethod
    def validate_allowed_roots(cls, value: list[str]) -> list[str]:
        for item in value:
            if not item or not item.strip():
                raise ValueError("allowed_roots cannot contain empty path values.")
        return value


class ValidationResultModel(BaseModel):
    """工具输入校验结果。"""

    model_config = ConfigDict(extra="ignore")

    ok: bool
    message: str = ""
    error_code: str = ""

    @model_validator(mode="after")
    def validate_message(self) -> "ValidationResultModel":
        if not self.ok and not self.message:
            raise ValueError("validation failure must provide `message`.")
        return self


class PermissionResultModel(BaseModel):
    """工具权限检查结果。"""

    model_config = ConfigDict(extra="ignore")

    behavior: Literal["allow", "deny", "ask"] = "allow"
    message: str = ""

    @model_validator(mode="after")
    def validate_message(self) -> "PermissionResultModel":
        if self.behavior != "allow" and not self.message:
            raise ValueError("permission rejection/ask must provide `message`.")
        return self


class ToolResultEnvelope(BaseModel):
    """
    ToolResult 的稳定外层协议。
    data 是结构化业务结果；文本裁剪只允许发生在 format_result 后，不允许改写 data。
    """

    model_config = ConfigDict(extra="ignore")

    data: Any
    new_messages: list[str] = Field(default_factory=list, description="需要注入消息流的新消息")
    metadata: dict[str, Any] = Field(default_factory=dict, description="执行元信息")


# ===========================================================================
# 公共工具接口（阶段 1 / 阶段 3 orchestrator 暴露）
# ===========================================================================


class FileReadInputModel(BaseModel):
    """read_local_file 输入。"""

    model_config = ConfigDict(extra="ignore")

    path: str = Field(..., min_length=1, description="绝对或相对文件路径")
    offset: int | None = Field(default=None, description="起始行号，正数从头开始，负数从尾部开始")
    limit: int | None = Field(default=None, gt=0, description="最多返回多少行")
    encoding: str = Field(default="utf-8", min_length=1, description="非 docx 文件的文本编码")

    @field_validator("offset")
    @classmethod
    def validate_offset(cls, value: int | None) -> int | None:
        if value == 0:
            raise ValueError("`offset=0` is ambiguous; use positive or negative values.")
        return value


class FileReadOutputModel(BaseModel):
    """read_local_file 输出。"""

    model_config = ConfigDict(extra="ignore")

    path: str = Field(..., min_length=1)
    content: str = Field(..., description="带行号的文本内容")
    start_line: int = Field(..., ge=1)
    end_line: int = Field(..., ge=1)
    total_lines: int = Field(..., ge=0)
    truncated: bool


class ImageAgentInputModel(BaseModel):
    """run_image_agent_tool 输入。"""

    model_config = ConfigDict(extra="ignore")

    message: str = Field(default="", description="用户文本消息")
    message_content: Any = Field(default=None, description="多模态消息内容")
    thread_id: str = Field(..., min_length=1, description="会话 thread_id，必须是真实值")
    file_list: list[FileDescriptor] = Field(default_factory=list, description="消息声明的附件")
    file_content: list[ResolvedFileContent] = Field(default_factory=list, description="已解析的附件详情/正文")
    force_extract_mode: bool | None = Field(default=None, description="是否强制进入图片提取模式")

    @field_validator("thread_id")
    @classmethod
    def validate_thread_id(cls, value: str) -> str:
        if value in {"default_user", "default_thread"}:
            raise ValueError("`thread_id` cannot be a placeholder value.")
        return value


class ImageAgentOutputModel(BaseModel):
    """run_image_agent_tool 输出。"""

    model_config = ConfigDict(extra="ignore")

    thread_id: str = Field(..., min_length=1)
    session_file: str = Field(..., min_length=1, description="session 文件绝对路径")
    extract_mode: bool
    analyzed_count: int = Field(..., ge=0)
    visible_count: int = Field(..., ge=0)
    summary: str = Field(..., description="面向 orchestrator/LLM 的摘要文本")
    details: list[dict[str, Any]] = Field(default_factory=list, description="图片分析细节")
    report_images: dict[str, Any] = Field(default_factory=dict, description="可直接写入 report 的图片结果")


# ===========================================================================
# preprocessor 内部工具接口（阶段 2）
# ===========================================================================


class AttachmentInfoInputModel(BaseModel):
    """AttachmentInfoTool 输入。"""

    model_config = ConfigDict(extra="ignore")

    messages: list[Any] = Field(default_factory=list, description="当前 turn 的消息列表")
    file_list: list[FileDescriptor] = Field(default_factory=list, description="已有附件声明")
    file_content: list[ResolvedFileContent] = Field(default_factory=list, description="已有解析结果")


class AttachmentInfoOutputModel(BaseModel):
    """AttachmentInfoTool 输出。"""

    model_config = ConfigDict(extra="ignore")

    file_list: list[FileDescriptor] = Field(default_factory=list, description="统一后的附件声明列表")
    current_files: list[FileDescriptor] = Field(default_factory=list, description="本轮新增文件")
    file_content: list[ResolvedFileContent] = Field(default_factory=list, description="统一后的附件详情")


class DocumentEmbeddingFailureModel(BaseModel):
    """单文件向量化失败项。"""

    model_config = ConfigDict(extra="ignore")

    file_id: str = Field(..., min_length=1)
    reason: str = Field(..., min_length=1)


class DocumentEmbeddingInputModel(BaseModel):
    """DocumentEmbeddingTool 输入。"""

    model_config = ConfigDict(extra="ignore")

    file_content: list[ResolvedFileContent] = Field(default_factory=list, description="已解析文档内容")
    current_files: list[FileDescriptor] = Field(default_factory=list, description="当前轮次新增文件")
    file_vector_uri: list[str] = Field(default_factory=list, description="已有索引 URI")
    data_dir: str = Field(..., min_length=1, description="向量化输出基目录")


class DocumentEmbeddingOutputModel(BaseModel):
    """DocumentEmbeddingTool 输出。"""

    model_config = ConfigDict(extra="ignore")

    file_vector_uri: list[str] = Field(default_factory=list, description="完整索引 URI 列表")
    new_vector_uri: list[str] = Field(default_factory=list, description="本轮新增索引 URI")
    failures: list[DocumentEmbeddingFailureModel] = Field(default_factory=list, description="失败项列表")


class StructuredInfoValidationIssueModel(BaseModel):
    """结构化抽取过程中的明确错误/问题项。"""

    model_config = ConfigDict(extra="ignore")

    stage: str = Field(..., min_length=1, description="产生问题的阶段，如 chunk/schema/merge")
    path: str = Field(..., min_length=1, description="错误字段路径或对象路径")
    message: str = Field(..., min_length=1, description="问题描述")


class StructuredInfoExtractInputModel(BaseModel):
    """StructuredInfoExtractTool 输入。"""

    model_config = ConfigDict(extra="ignore")

    text: str = Field(..., min_length=1, description="待抽取原始文本")
    schema: dict[str, Any] = Field(default_factory=dict, description="目标结构 schema")
    prompt_template: str = Field(..., min_length=1, description="抽取 prompt 模板")
    target_depth: int = Field(2, ge=1, description="schema 递归深度")
    chunk_size: int = Field(20_000, gt=0, description="切块大小")
    window_size: int = Field(1_000, ge=0, description="窗口重叠大小")

    @model_validator(mode="after")
    def validate_chunking(self) -> "StructuredInfoExtractInputModel":
        if self.window_size >= self.chunk_size:
            raise ValueError("`window_size` must be smaller than `chunk_size`.")
        return self


class StructuredInfoExtractOutputModel(BaseModel):
    """StructuredInfoExtractTool 输出。"""

    model_config = ConfigDict(extra="ignore")

    merged_info: dict[str, Any] = Field(default_factory=dict, description="最终合并后的结构化信息")
    chunk_info: list[dict[str, Any]] = Field(default_factory=list, description="逐 chunk 抽取结果")
    validation_issues: list[StructuredInfoValidationIssueModel] = Field(
        default_factory=list,
        description="schema 不匹配、未知字段、冲突等问题项",
    )


class MeasuredInfoSyncInputModel(BaseModel):
    """MeasuredInfoSyncTool 输入。"""

    model_config = ConfigDict(extra="ignore")

    key_info: dict[str, Any] = Field(default_factory=dict)
    core_info: dict[str, Any] = Field(default_factory=dict)
    key_info_chapter: dict[str, dict[str, Any]] = Field(default_factory=dict)
    system_key_info_chapter2: dict[str, dict[str, Any]] = Field(default_factory=dict)
    user_message: str = Field(default="", description="用户意图补充信息")
    thread_id: str | None = Field(default=None, description="会话 ID")
    user_id: str | None = Field(default=None, description="用户 ID")


class MeasuredInfoSyncOutputModel(BaseModel):
    """MeasuredInfoSyncTool 输出。"""

    model_config = ConfigDict(extra="ignore")

    key_info: dict[str, Any] = Field(default_factory=dict)
    key_info_chapter: dict[str, Any] = Field(default_factory=dict)
    system_key_info_chapter2: dict[str, dict[str, Any]] = Field(default_factory=dict)
    info_end: bool = Field(..., description="是否结束关键信息采集阶段")
    user_message: str | None = Field(default=None, description="回写到 graph 的用户提示")


class CoreInfoChapterMapInputModel(BaseModel):
    """CoreInfoChapterMapTool 输入。"""

    model_config = ConfigDict(extra="ignore")

    merged_info: dict[str, Any] = Field(default_factory=dict)
    key_info: dict[str, Any] = Field(default_factory=dict)
    core_info: dict[str, Any] = Field(default_factory=dict)
    system_key_info_chapter2: dict[str, dict[str, Any]] = Field(default_factory=dict)


class CoreInfoChapterMapOutputModel(BaseModel):
    """CoreInfoChapterMapTool 输出。"""

    model_config = ConfigDict(extra="ignore")

    key_info: dict[str, Any] = Field(default_factory=dict)
    core_info: dict[str, Any] = Field(default_factory=dict)
    system_key_info_chapter2: dict[str, dict[str, Any]] = Field(default_factory=dict)
    key_info_chapter: dict[str, dict[str, Any]] = Field(default_factory=dict)


# ===========================================================================
# writer 内部工具接口（阶段 3）
# ===========================================================================


class WriterArtifactStoreInputModel(BaseModel):
    """WriterArtifactStoreTool 输入。"""

    model_config = ConfigDict(extra="ignore")

    operation: Literal["prepare", "load", "save"]
    thread_id: str = Field(default="", description="prepare 时必填")
    path: str = Field(default="", description="load/save 时必填")
    payload: dict[str, Any] = Field(default_factory=dict, description="save 时写入的数据")
    force_clear: bool = Field(False, description="prepare 时是否清理旧目录")

    @model_validator(mode="after")
    def validate_by_operation(self) -> "WriterArtifactStoreInputModel":
        if self.operation == "prepare" and not self.thread_id:
            raise ValueError("`thread_id` is required when operation=`prepare`.")
        if self.operation in {"load", "save"} and not self.path:
            raise ValueError("`path` is required when operation is `load` or `save`.")
        return self


class WriterArtifactStoreOutputModel(BaseModel):
    """WriterArtifactStoreTool 输出。"""

    model_config = ConfigDict(extra="ignore")

    path: str | None = Field(default=None, description="prepare/load/save 对应的目标路径")
    payload: dict[str, Any] | None = Field(default=None, description="load 得到的内容")
    saved: bool = Field(False, description="save 是否成功")


class DependencyContextInputModel(BaseModel):
    """DependencyContextTool 输入。"""

    model_config = ConfigDict(extra="ignore")

    operation: Literal[
        "build_batches",
        "dependency_context",
        "section_6_weaknesses",
        "layer_context",
        "layer_has_risk",
    ]
    plan: list[dict[str, Any]] = Field(default_factory=list, description="章节计划")
    generated_data: dict[str, Any] = Field(default_factory=dict, description="已生成章节数据")
    dependency_ids: list[str] = Field(default_factory=list, description="前置章节 ID")
    chapter_id: str = Field(default="", description="当前章节 ID")


class DependencyContextOutputModel(BaseModel):
    """DependencyContextTool 输出。"""

    model_config = ConfigDict(extra="ignore")

    batches: list[list[str]] = Field(default_factory=list, description="按依赖切分后的执行批次")
    text: str = Field(default="", description="拼装后的上下文文本")
    has_risk: bool | None = Field(default=None, description="当前层是否存在风险")


class ImageSessionReadInputModel(BaseModel):
    """ImageSessionReadTool 输入。"""

    model_config = ConfigDict(extra="ignore")

    thread_id: str = Field(..., min_length=1, description="会话 thread_id")
    picture_vars: list[str] = Field(default_factory=list, description="希望提取的图片变量名")


class ImageSessionReadOutputModel(BaseModel):
    """ImageSessionReadTool 输出。"""

    model_config = ConfigDict(extra="ignore")

    session_data: dict[str, Any] = Field(default_factory=dict, description="原始 session 数据")
    picture_context: str = Field(default="", description="writer 可直接消费的图片上下文")


class ScoreSummaryInputModel(BaseModel):
    """ScoreSummaryTool 输入。"""

    model_config = ConfigDict(extra="ignore")

    chapter_id: Literal[
        "section_5_2",
        "section_3_1_3",
        "section_7",
        "front_overall_3_1",
        "front_overall_3_10",
    ]
    all_data: dict[str, Any] = Field(default_factory=dict, description="全量章节数据")
    state_info: dict[str, Any] = Field(default_factory=dict, description="运行时状态补充")


class ScoreSummaryOutputModel(BaseModel):
    """ScoreSummaryTool 输出。"""

    model_config = ConfigDict(extra="ignore")

    payload: dict[str, Any] = Field(default_factory=dict, description="章节计算后的结构化结果")


class WriterChapterPostProcessInputModel(BaseModel):
    """WriterChapterPostProcessTool 输入。"""

    model_config = ConfigDict(extra="ignore")

    chapter_id: str = Field(..., min_length=1, description="当前章节 ID")
    content: str = Field(..., min_length=1, description="LLM 输出的 JSON 文本")
    generated_data: dict[str, Any] = Field(default_factory=dict, description="已生成章节数据")


class WriterChapterPostProcessOutputModel(BaseModel):
    """WriterChapterPostProcessTool 输出。"""

    model_config = ConfigDict(extra="ignore")

    payload: dict[str, Any] = Field(default_factory=dict, description="严格解析和归一化后的章节结果")


# ===========================================================================
# 统一图片 Session 协议（阶段 3 最关键的收口边界）
# ===========================================================================


class ReportImageSessionMetaModel(BaseModel):
    """
    session 顶层元数据。
    这是所有消费者必须共享的一份协议，不允许 vision_node / writer / renderer 各自扩展私货。
    """

    model_config = ConfigDict(extra="ignore")

    processed_file_ids: list[str] = Field(default_factory=list, description="已处理文件 ID 列表")
    visual_hashes: list[str] = Field(default_factory=list, description="图片视觉指纹列表")


class ReportImageEntryModel(BaseModel):
    """通用单图条目。"""

    model_config = ConfigDict(extra="ignore")

    img: str = Field(..., min_length=1, description="图片 base64 或图片标识")
    txt: str = Field(default="", description="图片说明文本")
    display_title: str = Field(default="", description="报告中的显示标题")


class ReportImageTripleEntryModel(BaseModel):
    """三图拼接桶条目，例如 var_B_4_1_images。"""

    model_config = ConfigDict(extra="ignore")

    img1: str = ""
    txt1: str = ""
    display_title1: str = ""
    img2: str = ""
    txt2: str = ""
    display_title2: str = ""
    img3: str = ""
    txt3: str = ""
    display_title3: str = ""


class ReportImageStructuredSectionModel(BaseModel):
    """
    带 text + images 的结构化图片桶。
    适用于 B 章表格类、图文混合类 session section。
    """

    model_config = ConfigDict(extra="ignore")

    text: dict[str, Any] = Field(default_factory=dict, description="结构化字段文本")
    images: list[ReportImageEntryModel] = Field(default_factory=list, description="图片列表")


class ReportImageSessionPayloadModel(BaseModel):
    """
    统一图片 session 顶层协议。

    说明：
    - `_meta` 是固定入口
    - 其余字段按 section_name 动态展开
    - 普通 section 用 list[ReportImageEntryModel]
    - 特殊结构化 section 用 ReportImageStructuredSectionModel
    - 三图 section 用 list[ReportImageTripleEntryModel]
    """

    model_config = ConfigDict(extra="ignore")

    meta: ReportImageSessionMetaModel = Field(
        default_factory=ReportImageSessionMetaModel,
        alias="_meta",
        description="session 顶层元数据",
    )
    sections: dict[str, Any] = Field(default_factory=dict, description="按 section_name 存储的图片桶")

    @field_validator("sections")
    @classmethod
    def validate_sections(cls, value: dict[str, Any]) -> dict[str, Any]:
        triple_sections = {"var_B_4_1_images"}
        structured_sections = {
            "var_B_1_table_1",
            "var_B_2_table_2",
            "var_B_3_table_3",
            "var_B_3_table_4",
            "var_B_5_table_1",
            "var_B_2_1",
            "var_B_3_table_1",
            "var_B_3_table_2",
        }

        for section_name, section_value in value.items():
            if section_name in triple_sections:
                if not isinstance(section_value, list):
                    raise ValueError(f"{section_name} must be a list of triple image entries.")
                for item in section_value:
                    ReportImageTripleEntryModel.model_validate(item)
                continue

            if section_name in structured_sections:
                ReportImageStructuredSectionModel.model_validate(section_value)
                continue

            if not isinstance(section_value, list):
                raise ValueError(f"{section_name} must be a list of image entries.")
            for item in section_value:
                ReportImageEntryModel.model_validate(item)

        return value


# ===========================================================================
# 运行时依赖边界的轻量配置对象（非 client 实现，只是契约）
# ===========================================================================


class ToolRuntimeBinding(BaseModel):
    """
    runtime/client 注入摘要。
    这里不定义实现，只定义 assembler 注入时必须满足的依赖清单。
    """

    model_config = ConfigDict(extra="ignore")

    has_http_client: bool = Field(False, description="是否注入 ReportHttpClient")
    has_llm_client: bool = Field(False, description="是否注入 ReportLLMClient")
    has_vector_client: bool = Field(False, description="是否注入 ReportDocumentVectorClient")
    has_event_sink: bool = Field(False, description="是否注入 ReportEventSink")
    has_session_store: bool = Field(False, description="是否注入 ToolSessionStore / ReportImageSessionStore")


# ===========================================================================
# 工具注册摘要（方便 adapter / assembler 做暴露检查）
# ===========================================================================


class ToolRegistrationRecord(BaseModel):
    """
    registry 中单个工具的稳定摘要。
    不是运行时对象替身，只用于对外暴露、文档化和测试核对。
    """

    model_config = ConfigDict(extra="ignore")

    name: str = Field(..., min_length=1)
    description: str = Field(default="", description="工具描述")
    exposure: Literal["LLM_PUBLIC", "INTERNAL_ONLY"] = Field(..., description="暴露级别")
    input_model_name: str = Field(..., min_length=1)
    output_model_name: str = Field(..., min_length=1)
    read_only: bool = Field(False)
    destructive: bool = Field(False)
    concurrency_safe: bool = Field(False)
