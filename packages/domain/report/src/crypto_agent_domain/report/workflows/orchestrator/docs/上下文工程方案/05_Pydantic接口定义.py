"""
上下文工程核心接口定义 v2（Pydantic v2 + LangGraph TypedDict）
务实版：与 LangGraph StateGraph 原生对齐，去除过度分层
"""

from __future__ import annotations

from typing import Annotated, Any, TypedDict

from langgraph.graph.message import add_messages
from pydantic import BaseModel, ConfigDict, Field


# ===========================================================================
# LangGraph State（主状态，TypedDict 原生，不用 Pydantic）
# ===========================================================================

def replace(_old: Any, new: Any) -> Any:
    """LangGraph reducer：始终用新值覆盖旧值，防止大字段累加。"""
    return new


class ReportState(TypedDict):
    """
    LangGraph StateGraph 的中心状态
    - 全部大字段用 replace reducer（显式覆写，防 context 堆积）
    - 仅 messages 用 add_messages（LangGraph 原生追加）
    """
    thread_id: str
    generated_data_path: str

    # Layer 1: 跨 Turn 持久，显式覆写
    snapshot: Annotated[dict, replace]
    # 结构: {data_timestamp: str, metrics_summary: str, inode_mtime_hash: str, data_path: str, refresh_note?: str}

    summaries: Annotated[dict, replace]
    # 结构: {chapter_id: str}  每章摘要 ≤500字

    artifacts: Annotated[dict, replace]
    # 结构: {tool_call_id: ArtifactEntry}

    # Layer 2: 每 Turn 重建
    ctx_buffer: Annotated[str, replace]
    current_turn: Annotated[int, replace]
    current_chapter_id: Annotated[str, replace]

    # 消息历史（原生追加，实际注入 LLM 时取滑动窗口最近6条）
    messages: Annotated[list, add_messages]


# ===========================================================================
# 数据快照（Pydantic，用于类型安全的 snapshot dict 的值对象）
# ===========================================================================

class DataSnapshot(BaseModel):
    """
    Turn 0 时构建的数据目录基准快照（Metadata Snapshot）
    后续 Turn 通过 Filesystem Polling 检测 inode+mtime 变化。
    若检测到变更：仅刷新 file_index 和 inode_mtime_hash，
    已生成章节的内容不受影响。
    """
    model_config = ConfigDict(extra="ignore")

    data_timestamp: str = Field(..., description="快照构建时间 ISO 8601")
    metrics_summary: str = Field(..., description="核心指标摘要文本，≤200 tokens")
    inode_mtime_hash: str = Field(
        ...,
        description="基于 inode + mtime 的目录状态指纹（非全文 MD5，性能更优）"
    )
    data_path: str = Field(..., description="数据根目录路径")
    file_index: list[str] = Field(
        default_factory=list,
        description="当前已知文件路径列表（相对路径），用于 Diff 计算增量"
    )
    refresh_note: str = Field(
        "",
        description="file_index 刷新说明，作为 system-reminder 注入 LLM，仅含增量路径"
    )
    refresh_count: int = Field(0, ge=0, description="本 Session 已触发刷新次数")


# ===========================================================================
# 工具调用结果条目
# ===========================================================================

class ArtifactEntry(BaseModel):
    """
    单次工具调用结果的存储条目
    - inline=True：结果体积小，summary 直接是可用内容
    - inline=False：结果已落盘，agent 需 read_local_file(path) 获取详情
    """
    model_config = ConfigDict(extra="ignore")

    tool_call_id: str
    tool_name: str
    chapter_id: str
    summary: str = Field(..., description="≤500字摘要，始终在上下文中")
    path: str | None = Field(None, description="落盘路径，inline=False 时有效")
    inline: bool = Field(True, description="True=结果在摘要里; False=需 read_local_file")

    def render_for_context(self) -> str:
        if self.inline:
            return f"[{self.tool_name}] {self.summary}"
        return (
            f"[{self.tool_name}] {self.summary[:80]}...\n"
            f"  → 完整结果已落盘，调用 read_local_file('{self.path}') 获取"
        )


# ===========================================================================
# 章节任务
# ===========================================================================

class SectionTask(BaseModel):
    """当前章节任务描述"""
    model_config = ConfigDict(extra="ignore")

    chapter_id: str
    prompt: str = Field(..., description="章节生成指令")
    dependencies: list[str] = Field(default_factory=list, description="依赖的前置章节 ID")
    output_schema: dict[str, Any] = Field(default_factory=dict)
    retry_count: int = Field(0, ge=0)
    max_retries: int = Field(2, ge=0)


# ===========================================================================
# 章节摘要 Schema 配置（业务侧扩展）
# ===========================================================================

class ChapterSummarySchema(BaseModel):
    """
    按章节配置摘要提取策略
    趋势类章节保留统计值；风险类章节保留关键标识符
    """
    model_config = ConfigDict(extra="ignore")

    chapter_pattern: str = Field(..., description="匹配章节 ID 的前缀，如 'chapter_05_risk'")
    keep_fields: list[str] = Field(default_factory=list, description="从 JSON 结果中保留的字段名")
    max_summary_chars: int = Field(500, ge=50, le=2000)
    preserve_raw_identifiers: bool = Field(
        False,
        description="True=保留 Tx Hash/地址等原始标识符（风险类章节用）"
    )


# ===========================================================================
# 上下文预算估算（轻量版，不依赖 tokenizer）
# ===========================================================================

class CtxBudgetEstimate(BaseModel):
    """
    保守估算：1 token ≈ 1.5 中文字 ≈ 4 英文字符
    不需要接入真实 tokenizer，误差在可接受范围内
    """
    model_config = ConfigDict(extra="ignore")

    snapshot_chars: int = Field(0)
    prev_summary_chars: int = Field(0)
    section_task_chars: int = Field(0)
    artifacts_table_chars: int = Field(0)
    message_window_chars: int = Field(0)
    output_reserved_tokens: int = Field(4096)
    model_max_tokens: int = Field(128_000)

    @property
    def total_chars(self) -> int:
        return (
            self.snapshot_chars
            + self.prev_summary_chars
            + self.section_task_chars
            + self.artifacts_table_chars
            + self.message_window_chars
        )

    @property
    def estimated_tokens(self) -> int:
        return int(self.total_chars / 1.5)  # 中文保守估算

    @property
    def is_over_budget(self) -> bool:
        return self.estimated_tokens + self.output_reserved_tokens > self.model_max_tokens

    @property
    def budget_warning(self) -> str | None:
        ratio = self.estimated_tokens / (self.model_max_tokens - self.output_reserved_tokens)
        if ratio > 0.9:
            return f"⚠️ 上下文预算告警：已用 {ratio:.0%}，建议减少 artifacts 或前章摘要"
        return None


# ===========================================================================
# 运行时目录变更检测配置（Filesystem Polling / Metadata Snapshot Diffing）
# ===========================================================================

class DirWatchConfig(BaseModel):
    """
    运行时目录状态变更检测配置（Filesystem Polling / Metadata Snapshot Diffing）

    在一次 Session 的多个 Turn 之间，周期性检测 generated_data_path 目录
    的文件集合是否发生变化（新增 / 修改），以便刷新 file_index。

    检测方式：inode + mtime 比对（非全目录 MD5，避免性能瓶颈）。

    边界条件注意：
    - 脏读防护：外部进程可能未完成写入，需过滤临时文件后缀（.tmp / .part）
    - Checkpointer 一致性：file_index 须纳入持久化 State，防止图回放时状态与磁盘脱节
    - Reminder 膨胀：每次刷新只追加增量路径，并做 LRU 裁剪，防止 context 膨胀
    """
    model_config = ConfigDict(extra="ignore")

    enabled: bool = Field(True)
    check_every_n_turns: int = Field(1, ge=1, description="每 N 个 Turn 执行一次 Filesystem Polling")
    max_refreshes_per_session: int = Field(
        5,
        description="单次 Session 最多触发 file_index 刷新次数上限"
    )
    tmp_file_suffixes: list[str] = Field(
        default_factory=lambda: [".tmp", ".part", ".swp"],
        description="脏读防护：轮询时忽略这些临时文件后缀"
    )
