from __future__ import annotations

from dataclasses import dataclass
from typing import Literal
from pathlib import Path

# 获取项目根目录
PROJECT_ROOT = Path(__file__).parent.parent.resolve()


# 引用格式类型定义
# 支持的引用格式：ieee (IEEE标准)、gbt7714 (国标)、apa (APA格式)
CitationStyle = Literal["ieee", "gbt7714", "apa"]
WritingContextMode = Literal[
    "full_written_sections",
    "chapter_and_summaries",
]


@dataclass(frozen=True)
class ReportConfig:
    """报告生成系统全局配置类

    该类使用 dataclass(frozen=True) 确保配置不可变，集中管理整个报告生成流程的所有超参数。
    """

    # ==================== 基础配置 ====================

    citation_style: CitationStyle = "ieee"
    """引用文献格式偏好（目前仅作为提示/预留字段）

    当前 docx 渲染统一由 Quarto 完成，实际样式由 `quarto_csl_path` 控制。
    """

    debug_research: bool = True
    """研究阶段调试日志开关
    
    启用后，研究阶段（搜索、LLM 去重/筛选/排序、域名过滤等）的详细日志会写入 state.issues_log，
    便于排查搜索质量问题和调试 RAG 流程。生产环境可关闭以减少日志量。
    """

    report_output_dir: str = "workspace"
    """报告导出目录（相对/绝对路径）

    渲染阶段会将最终 .docx 写入该目录。
    - 设为相对路径时，基于当前工作目录（通常为项目根目录）
    - 可设为空字符串或 "." 以输出到当前目录
    """

    report_output_date_format: str = "%Y%m%d"
    """报告文件名日期格式

    文件名默认形如：<报告标题>_<日期>.docx
    该字段控制日期部分的 strftime 格式。
    """

    # ==================== Quarto 渲染配置 ====================

    report_upload_to_oss: bool = True
    """是否将最终报告(docx)上传到对象存储并返回链接。

    - True (默认): 渲染完成后将 docx 上传到 OSS，并在最终输出中展示下载链接。
      注意：仅上传最终 docx；用于渲染的 report.qmd / sources.json 仍会按原逻辑生成并上传到 sandbox。
    - False: 调试模式/本地模式。保持原行为：将 docx 下载到本地输出路径，不走 OSS。
    """

    quarto_bin: str = "quarto"
    """quarto 可执行文件路径

    默认使用 PATH 中的 `quarto`。
    """

    quarto_csl_path: str = ""
    """CSL 样式文件路径（用于 docx 引用样式）

    - 为空字符串时：渲染阶段会根据 `citation_style` 在 `templates/` 下自动选择对应 CSL
      (例如 apa -> templates/apa.csl, gbt7714 -> templates/gbt7714-2015-numeric.csl)。
    - 非空时：强制使用该路径（可为相对/绝对路径）。
    """

    quarto_reference_doc: str = ""
    """docx reference-doc 模板路径（可选）"""

    quarto_docx_toc: bool = True
    """docx 是否生成目录（toc）"""

    quarto_docx_number_sections: bool = True
    """docx 是否自动编号章节（number-sections）"""

    quarto_extra_args: tuple[str, ...] = ()
    """传递给 `quarto render` 的额外参数（可选）"""

    quarto_use_sandbox: bool = True
    """是否使用 Daytona Sandbox 渲染 docx

    启用后，渲染阶段会：
    1) 生成 report.qmd / sources.json（并物化 csl/reference-doc 到输出目录）
    2) 上传到 Daytona Sandbox（默认 snapshot: `quarto_daytona_snapshot`）
    3) 在沙箱内执行 `quarto render`
    4) 下载生成的 docx 到本地输出路径

    关闭后回退为本地 subprocess 调用 `quarto render`。
    """

    quarto_daytona_snapshot: str = "quarto"
    """Daytona Sandbox snapshot 名称（需要预装 Quarto）"""

    quarto_daytona_timeout_sec: int = 30 * 60
    """Daytona Sandbox 渲染超时（秒）

    - 0 表示不设超时（等待至命令结束）
    - 同时用于上传、渲染与下载阶段
    """

    # ==================== 迭代轮次控制 ====================

    max_outline_revision_rounds: int = 1
    """大纲修订最大轮次
    
    在 Planning 阶段，系统可对初始大纲进行多轮优化（基于 LLM 反馈或用户输入）。
    超过此轮次后强制接受当前大纲，防止无限循环。
    """

    max_section_revision_rounds: int = 1
    """单个章节内容修订最大轮次
    
    Writing 阶段，每个章节在 Draft -> Review -> Revise 循环中的最大迭代次数。
    每轮会运行配置的 Reviewers (如数学检查、事实核查) 产生 Issue 列表，然后修正。
    设置过大会增加耗时和成本，设置过小可能导致质量不足。
    """

    max_copyedit_rounds: int = 2
    """全文审校最大轮次
    
    Copyedit 阶段对完整报告进行跨章节一致性检查的最大迭代次数。
    每轮包含 Review (发现问题) 和 Apply (修正问题) 两个子流程。
    """

    # ==================== 审校上下文打包配置 ====================

    copyedit_max_chunk_chars: int = 48000
    """审校阶段单个 chunk 的最大字符数
    
    Copyedit 采用 Map-Reduce 模式，将全文拆分为多个 chunk 并行审查。
    该值控制每个 chunk 的最大字符数，系统会按此限制将报告拆分为多个审校单元。
    
    默认 48000 字符约等于 16K Token（按中英文混合 3 字符/Token 估算），
    为 LLM 上下文窗口留出足够余量。
    """

    # ==================== 研究阶段配置 ====================

    skip_research: bool = False
    """是否跳过 Research 阶段

    启用后，主流程将跳过网络搜索，直接进入写作阶段。
    适用于：
    - 离线测试/开发
    - 已有外部预填充的 sources 数据
    - 快速原型验证（无需引用来源）

    注意：跳过后 state.sources 和 state.citations_by_section 将保持为空
    （除非通过外部方式预填充），写作阶段将无法引用任何来源。
    """

    max_research_results_per_query: int = 5
    """每个搜索查询返回的最大结果数
    
    Research 阶段会为每个章节生成若干搜索查询 (Query)，每个查询调用 Tavily API。
    此参数限制单个查询保留的 top-N 结果数量，防止低质量结果稀释上下文。
    """

    max_queries_per_section: int = 3
    """每个章节生成的最大搜索查询数
    
    系统会根据章节标题和描述自动生成多角度的搜索查询。
    该值越大，覆盖面越广，但也会增加 API 调用次数和耗时。
    """

    search_query_language: str = "en"
    """搜索查询语言约束

    控制 LLM 生成搜索查询时使用的语言。
    可选值：
    - "en"（默认）: 强制使用英文查询（学术搜索引擎对英文支持更好）
    - "zh": 使用中文查询
    - "auto": 跟随报告语言（原有行为）

    推荐默认 "en"，因为 Tavily + 学术来源（arXiv/IEEE/NIST）对英文查询的召回率更高。
    """

    research_append_current_date_to_queries: bool = True
    """Research 阶段是否为每条搜索 query 追加当前日期

    启用后，系统会在发送到搜索工具前，将形如：
        "quantum key distribution standards"
    改写为：
        "quantum key distribution standards 2026-01-28"

    目的：在不依赖时间过滤参数的情况下，提高结果的实时性/近期相关性。
    注意：该策略可能会缩小召回范围，必要时可关闭。
    """

    max_sources_per_section: int = 0
    """每个章节的最大来源数硬上限（可选）
    
    当设置为 > 0 时，覆盖 (max_queries_per_section * max_research_results_per_query) 的乘积，
    强制限制每章节的引用来源总数。设置为 0 表示不启用此硬上限。
    
    例如：max_queries=2, max_results=2 时理论最多 4 个来源，
    若设置 max_sources_per_section=3，则最终只保留搜索工具排序后的 top-3 个。
    """

    # ==================== 事实核查配置 ====================
    max_factcheck_claims: int = 2
    """单章节提取的事实核查声明上限"""

    max_factcheck_queries_per_section: int = 2
    """每个章节的最大事实核查查询数
    
    review_search_verification (工具型事实核查) 会从已生成内容中提取待验证的声明 (Claim)，
    并为每个声明生成新的搜索查询。此参数限制单章节的核查查询数，防止成本过高。
    """

    max_factcheck_results_to_ingest: int = 2
    """事实核查结果摄入数量上限
    
    事实核查返回的新来源会被加入 allowed_citations，供后续修订引用。
    此参数控制最多摄入 top-N 个高质量结果，避免引入过多噪声。
    """

    max_total_tool_calls: int = 60
    """全流程工具调用总数上限（安全阀）
    
    防止异常情况下（如 LLM 陷入循环调用）导致的 runaway cost。
    工具调用包括：搜索 API、LLM 生成、Review 函数等。
    超过此限制后流程会强制终止并抛出异常。
    """

    # ==================== 章节审查器配置 ====================

    section_reviewers: tuple[str, ...] = (
        # "review_math",                  # 数学公式检查器：检测 LaTeX 语法错误、未定义符号等
        # "review_consistency",           # 一致性检查器：检测术语不一致、逻辑矛盾等
        "review_search_verification",  # 搜索验证检查器：对关键声明执行实时搜索核查
        "review_source_alignment",  # 来源对齐检查器：确保引用内容与来源原文一致（原 run_source_alignment_check）
    )
    """章节写作阶段启用的审查器列表
    
    在 Writing Loop 的 Review 阶段，系统会并行运行这里配置的所有 Reviewer，
    每个 Reviewer 产出一组 Issue（问题列表），然后 Revise 节点根据这些 Issue 修正内容。
    
    可用的审查器：
    - review_math: 检查数学公式格式、符号定义、单位一致性
    - review_consistency: 检查章节内术语、定义、逻辑一致性
    - review_search_verification: 对可疑声明执行实时网络搜索验证（需 Tavily API）
    - review_source_alignment: 检查引用内容是否忠实于原始来源，防止捏造引用
    
    注意：启用的 Reviewer 越多，质量越高，但耗时和成本也越高。
    """

    # ==================== 魔法数字与启发式参数 ====================
    # 这些参数避免在代码中硬编码阈值，集中管理便于调优

    memory_section_summaries_window: int = 15
    """章节记忆窗口大小
    
    Writing 阶段采用 滑动窗口 机制维护「上下文记忆」：
    - 写完每个章节后，系统会生成该章节的摘要 (Summary)
    - 写作后续章节时，将最近 N 个摘要作为上下文注入 Prompt
    - 该值控制窗口大小，越大则上下文越丰富，但 Prompt 也越长
    
    默认 5 可平衡上下文连贯性与 Token 开销。
    """

    max_section_summary_input_chars: int = 6000
    """生成章节摘要时的最大输入字符数
    
    为防止章节过长导致摘要生成 Prompt 超限，系统会截断输入文本。
    该值控制截断阈值，超过部分会被丢弃（通常保留开头部分）。
    """

    # NOTE: The system no longer uses word-count targets for content control.
    # Depth is controlled via per-section `detail_level` in the outline.

    factcheck_claim_match_prefix_chars: int = 24
    """事实核查声明匹配前缀长度
    
    事实核查时，系统需要将 Claim（待核查声明）映射回原文的具体位置。
    使用前缀匹配启发式：提取 Claim 的前 N 个字符，在原文中查找匹配。
    
    该值越大，匹配越精确，但容错性降低（如 Claim 被改写会匹配失败）。
    """

    research_min_sources_per_section_cap: int = 0
    """研究阶段每章节来源数的最小保底值
    
    当系统自动计算 max_sources_per_section 时（如根据报告长度动态调整），
    会确保不低于此值，防止来源过少导致内容单薄。
    """

    short_source_id_len: int = 12
    """短来源 ID 长度（UUID 截断）
    
    为便于日志和调试，系统会为每个来源生成短 ID（取 UUID 的前 N 位十六进制）。
    该值控制短 ID 长度，12 位可提供约 16^12 的唯一性，冲突概率极低。
    """

    # ==================== 写作上下文注入配置 ====================

    inject_sources_in_writing: bool = True
    """写作时是否注入来源完整内容
    
    启用时，Writer/Reviser Prompt 会包含 allowed_source_ids 对应的原始文本，
    而非仅提供来源 ID。这显著提升引用质量和事实准确性，但会增加 Prompt 长度。
    
    关闭时（False），Prompt 仅包含来源 ID 列表，LLM 需「记住」之前的来源内容，
    易导致捏造引用或引用不准确。
    """

    max_source_content_chars: int = 3000
    """单个来源注入的最大字符数
    
    当 inject_sources_in_writing=True 时，每个来源的文本会被截断到此长度。
    这是一个安全阀，防止单个来源过长（如长文）导致 Prompt 爆炸。
    
    默认 2000 字符约等于 600-700 Token（中英文混合），足够包含关键信息。
    """

    max_sources_in_prompt: int = 12
    """单次 Prompt 中注入的最大来源数量
    
    当章节的 allowed_source_ids 过多时，按评分 (score) 降序排列，
    只注入 top-N 个来源，防止 Prompt 过长。
    
    默认 12 个来源 × 2000 字符 ≈ 8K Token（上下文的重要组成部分）。
    """

    prefer_raw_content: bool = True
    """是否优先使用来源的原始内容（raw_content）
    
    SourceItem 包含两个字段：
    - snippet: Tavily 返回的高亮片段（通常较短，约 200-500 字符）
    - raw_content: 完整抓取的网页文本（可能有数千字符）
    
    启用时（True），系统优先注入 raw_content（若存在），提供更完整的上下文；
    关闭时（False），仅使用 snippet，节省 Token 但可能丢失关键信息。
    
    建议保持 True，配合 max_source_content_chars 截断控制即可。
    """

    writing_context_mode: WritingContextMode = "full_written_sections"
    """写作阶段的上下文感知模式

    可选值：
    - full_written_sections:
        - Writer Prompt 能看到所有已撰写章节的完整内容（full text）。
        - 为节省 Token，会跳过“其他章节摘要/已知表图公式清单”等额外注入。
    - chapter_and_summaries:
        - Writer Prompt 能看到“本章（一级标题）”下已撰写内容的完整文本，
          并能看到其他章节的标题；若章节已撰写，则在标题下附带摘要。
        - 仍可按 inject_assets_in_writing 注入全局表/图/公式清单，用于跨章去重。
    """

    writing_unit_level: int = 2
    """写作阶段的撰写单位（按大纲层级）

    - 2（默认）：以二级标题为主要撰写单位；对于有子章节的一级标题，仅生成承上启下的过渡段落。
    - 1：以一级标题为撰写单位（不再单独生成二级标题内容，适合快速粗写/减少调用次数的场景）。
    """

    writing_full_history_max_chars: int = 60000
    """full_written_sections 模式下注入“已写章节全文”的最大字符数（安全阀）

    当已写内容过长时，会保留最接近当前的尾部内容并截断前部。
    """

    writing_chapter_context_max_chars: int = 60000
    """chapter_and_summaries 模式下注入“本章已写内容全文”的最大字符数（安全阀）"""

    writing_other_sections_outline_max_chars: int = 16000
    """chapter_and_summaries 模式下注入“其他章节标题+摘要”的最大字符数（安全阀）"""

    # ==================== Quarto 交叉引用资产追踪 ====================

    inject_assets_in_writing: bool = True
    """写作时是否注入已生成的表/图/公式列表

    启用后，Writer Prompt 会包含全局资产清单，鼓励模型复用已有资产并使用 @tbl-/@fig-/@eq-
    的 crossref 引用，而不是重复生成相同表格/图/公式。
    """

    max_assets_in_prompt: int = 30
    """注入 Prompt 的资产条目上限

    控制 Prompt 长度。若资产数量超过该值，将按 (type, section_id, id) 排序截断。
    """

    namespace_quarto_asset_ids: bool = True
    """是否对每个章节的 tbl/fig/eq id 自动做命名空间隔离

    这是一个安全网：即使模型生成了重复 id，也能通过追加 section_id 的稳定后缀避免冲突。
    """

    # ==================== 写作 Agent 配置 ====================

    writing_agent_enabled: bool = True
    """是否启用 ReAct Agent 模式进行章节写作

    启用时，写作阶段使用 create_react_agent 构建自主决策的 Agent，
    可在写作过程中调用搜索工具获取额外资料。

    关闭时（False），回退到原有的单次 LLM 调用模式。
    """

    agent_max_iterations: int = 6
    """写作 Agent 的最大迭代次数（工具调用 + 生成循环）

    每次迭代可能包含一次工具调用或一次内容生成。
    设置过大会增加耗时和成本，设置过小可能导致 Agent 无法完成复杂任务。

    默认 5 次足够完成"搜索-阅读-写作"的典型流程。
    """

    agent_max_search_per_section: int = 2
    """单个章节写作时 Agent 的最大搜索次数

    限制单章节的搜索工具调用次数，防止 Agent 过度搜索导致成本失控。
    与 agent_max_iterations 独立计数。
    """

    agent_search_max_queries: int = 2
    """Agent 单次搜索工具调用的最大查询数

    限制写作 Agent 搜索工具的 queries 参数最大长度。
    """

    agent_search_max_keep: int = 5
    """Agent 单次搜索的最大保留来源数

    限制写作 Agent 搜索工具的 max_keep 参数上限。
    """


# ==================== 默认配置实例 ====================

DEFAULT_CONFIG = ReportConfig()
"""全局默认配置实例

该实例在整个应用中共享，作为所有报告生成任务的默认配置。
如需自定义配置，可通过 `ReportConfig(...)` 创建新实例，或在运行时覆盖特定字段。

    示例：
        # 使用默认配置
        from core.config import DEFAULT_CONFIG

        # 创建自定义配置
        custom_config = ReportConfig(
            quarto_csl_path=str(PROJECT_ROOT / "templates/ieee.csl"),
            max_section_revision_rounds=3,
        )
"""
