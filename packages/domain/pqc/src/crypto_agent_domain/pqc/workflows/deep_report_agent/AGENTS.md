# AGENTS.md - 报告生成 Agent 开发指南

本项目是一个基于 LangGraph 的自动化报告生成系统

##  技术栈 (Tech Stack)

- **Python 环境**: 使用 `conda activate lang`
- **核心框架**: 
  - [LangGraph](https://github.com/langchain-ai/langgraph) (图编排)
  - [LangChain](https://github.com/langchain-ai/langchain) (LLM 抽象层)
  - [LiteLLM](https://github.com/BerriAI/litellm) (多模型统一调用)
- **大模型** (通过阿里云 DashScope API 调用):
  - **默认**: `qwen3_max_thinking` - Qwen3-Max 启用 Thinking 模式 (`enable_thinking: True`)
  - **备选**:
    - `deepseek_r1` - DeepSeek-R1 (启用 Thinking 模式)
    - `deepseek_v32` - DeepSeek-V3.2 (启用 Thinking 模式)
    - `qwen3_coder_plus` - Qwen3-Coder-Plus (代码生成优化)
    - `qwen3_next_80b_a3b_instruct` - Qwen3-Next-80B-A3B-Instruct
  - **模型切换**: 在 `core/models.py` 中修改 `default_model` 变量
- **数据校验**: [Pydantic v2](https://docs.pydantic.dev/latest/) (状态管理与结构化输出)
- **搜索增强 (RAG/Web Search)**:
  - **Web 搜索**: [Tavily API](https://tavily.com/) (`langchain_tavily.TavilySearch`)
  - **向量检索**: Milvus（通过 `crypto_agent_infra.storage.vector.milvus_store.MilvusVectorStore` 接口调用；默认仍使用本地 `workspace/milvus_0.6b.db`）
  - **Embedding**: `QwenTextEmbeddingV4Embeddings` 封装类，调用 `openai/text-embedding-v4`
  - **Rerank**: `qwen3_reranker` 函数，调用阿里云 `qwen3-rerank` API
  - **域名过滤**: 域名过滤策略由 domain 模块定义（例如 PQC 域默认仅保留学术来源 + NIST；默认域仅做简单网页搜索）
  - **Domain 配置**: domain 专属的搜索/向量检索参数由 domain 模块内部维护默认值（不在 `core/config.py` 中声明），但仍可通过 `state.config` 覆盖
- **Agent 框架**: `langchain.agents.create_agent` (用于 Writing Agent 模式)
- **文档渲染**: 
  - `Quarto` (Pandoc based) + `citeproc` (Word docx 生成)
  - 支持 Quarto 交叉引用 (`@tbl-`, `@fig-`, `@eq-`, `@sec-`)
  - 默认通过 Daytona Sandbox 远程执行渲染

---

## 项目架构与文件作用 (Project Structure)

本项目采用模块化设计，核心逻辑位于 `core/` 和 `stages/` 中。

### 根目录

| 文件 | 作用 |
|------|------|
| `graph.py` | **主程序入口**，定义顶层 LangGraph 流程：`init_config` → `draft_outline` → `research` → `write_sections` → `copyedit_review` → `copyedit_apply` → `render`。包含条件路由逻辑（跳过研究、审校循环控制）。最终导出 `pqc_deep_report_workflow` 编译图和 `pqc_deep_report_agent` 子代理。 |
| `langgraph.json` | LangGraph 配置文件，指向 `graph.py:app`。 |
| `requirements.txt` | Python 依赖列表。 |

### `core/` (核心组件)

| 文件 | 作用 |
|------|------|
| `states.py` | 定义全生命周期的状态对象 `ReportState` 及 Pydantic 数据模型：`Requirements`（需求）、`OutlineNode`（大纲节点）、`SourceItem`（来源）、`ImportantContextItem`（历史重要上下文）、`GeneratedAsset`（已生成资产）、`Counters`（计数器）。 |
| `config.py` | 全局配置类 `ReportConfig`（dataclass），包含所有超参数：迭代轮次控制、研究阶段配置、写作上下文注入、Quarto 渲染配置、Agent 配置等。导出 `DEFAULT_CONFIG` 实例。 |
| `models.py` | LLM 初始化：定义 `qwen3_max`、`qwen3_max_thinking`、`deepseek_r1`、`deepseek_v32` 等模型实例；定义 `qwen_text_embedding_v4` 函数和 `QwenTextEmbeddingV4Embeddings` 封装类；定义 `qwen3_reranker` 重排序函数。导出 `embed_model`、`rerank_model`、`default_model`。 |
| `prompts.py` | 所有 Prompt 模板：`OUTLINE_PROMPT`、`SECTION_DRAFT_TEXT_PROMPT`、`SECTION_REVISE_TEXT_PROMPT`、`FACT_REVIEW_PROMPT`、`FACTCHECK_PLAN_PROMPT`、`FACTCHECK_EVAL_PROMPT`、`REQUIREMENTS_PARSE_PROMPT`、`RESEARCH_QUERY_GEN_PROMPT`、`SECTION_SUMMARY_PROMPT`、`COPYEDIT_PROMPT`、`COPYEDIT_APPLY_SECTION_TEXT_PROMPT`、`SECTION_ORDER_PLANNER_PROMPT`。 |
| `tools.py` | Writing Agent 工具定义：`create_pqc_search_tool_with_callback`（带回调的搜索工具）、`create_pqc_writing_tools`（创建工具列表）。工具使用 `@tool` 装饰器以便 LangGraph Agent 调用。 |

### `stages/` (流水线阶段)

#### `stages/scoping/` (需求分析与大纲生成)

| 文件 | 作用 |
|------|------|
| `api.py` | 对外导出 `init_config`（初始化配置、解析需求、提取历史重要上下文）和 `draft_outline`（生成大纲、深度剪枝、详细程度归一化）。 |
| `outline.py` | `render_outline_markdown`：将大纲树渲染为 Markdown 预览格式。 |
| `requirements_parse.py` | `parse_requirements_from_user_input`：使用 LLM 从用户输入解析结构化需求（标题、受众、语言、详细程度、引用风格）。 |

#### `stages/research/` (研究搜索阶段)

| 文件 | 作用 |
|------|------|
| `api.py` | 对外导出 `research`，包装 `run_research_subgraph` 并发送 UI 状态消息。 |
| `graph.py` | 研究子图实现：`make_research_plan`（生成搜索计划）、`run_research_item`（执行单个搜索任务）、`reduce_research`（聚合结果到 state.sources）、`run_research_subgraph`（编排并行搜索）。使用 `StateGraph` + `batch` 实现 Map-Reduce 并行。 |
| `source_context.py` | `build_sources_context`：构建 LLM 友好的来源上下文字符串，用于注入写作 Prompt。 |

#### `stages/writing/` (核心写作阶段)

| 文件 | 作用 |
|------|------|
| `api.py` | 对外导出 `write_sections`，包装 `run_writing_subgraph` 并发送 UI 状态消息。 |
| `graph.py` | 写作子图定义：`plan` → `select` → `write` → `review_prepare` → [4 个并行 Reviewer] → `review_merge` → `revise`/`summarize` → `finalize`。使用 `StateGraph` 编排，支持条件路由（review 后决定 revise 或 summarize）。 |
| `nodes.py` | 所有写作子图节点函数：`plan_sections`、`select_next_section`、`write_single_section`（含 Agent 模式）、`review_prepare`、`review_*_node`（4 个 Reviewer）、`merge_review`、`revise_section_node`、`summarize_section_node`、`build_global_summary_node`、路由函数。 |
| `section_plan.py` | `plan_writing_order_by_unit`：规划写作顺序（主体章节优先、总结类章节后置、过渡段落最后）。 |
| `writer.py` | `summarize_section`：生成章节摘要；`build_global_summary`：构建全局摘要。 |
| `reviewers.py` | `run_source_alignment_check`：来源对齐检查（防止幻觉引用）。返回 `ReviewResult`。 |
| `revise.py` | `revise_section`：根据 Issue 修订章节内容，保持 Quarto 兼容性。 |
| `factcheck.py` | 事实核查逻辑：`plan_fact_checks`（提取待核查声明）、`run_fact_verifiability_check`（执行搜索验证）、`apply_factcheck_result_to_state`（将结果应用到状态）。返回 `FactCheckResult`。 |
| `states.py` | `WritingSectionState`：写作子图的 TypedDict 状态定义，包含当前章节、Review 轮次、Agent 相关字段等。 |

#### `stages/copyedit/` (全文审校阶段)

| 文件 | 作用 |
|------|------|
| `api.py` | 对外导出 `copyedit_review`（审查）和 `copyedit_apply`（应用修正），包含生命周期状态消息。 |
| `copyedit.py` | `build_copyedit_chunks`：将全文按 `copyedit_max_chunk_chars` 拆分为 chunk（按 section 边界）；`copyedit_single_chunk`：对单个 chunk 执行审校 LLM 调用。 |
| `review_graph.py` | 审查子图（Map-Reduce）：`plan_copyedit_chunks` → `route_to_chunk_workers` → `copyedit_review_chunk`（并行）→ `merge_copyedit_issues`。 |
| `apply_graph.py` | 应用子图（Map-Reduce）：`plan_apply` → `route_to_apply_workers` → `apply_section`（并行）→ `merge_apply`。 |
| `states.py` | `CopyeditChunk`、`CopyeditMapState`、`CopyeditApplyState`：审校阶段的状态定义。 |


### `demo/` (演示/测试)

| 文件 | 作用 |
|------|------|
| `custom_event_test.py` | 自定义事件测试脚本。 |
| `daytona_test.py` | Daytona Sandbox 渲染测试脚本。 |

### `templates/` (模板文件)

| 文件 | 作用 |
|------|------|
| `ieee.csl` | IEEE 引用样式文件（CSL 格式），用于 Quarto 渲染。 |
| `apa.csl` | APA 引用样式文件（CSL 格式），用于 Quarto 渲染。 |
| `gbt7714-2015-numeric.csl` | GB/T 7714-2015 顺序编码制引用样式文件（CSL 格式），用于 Quarto 渲染。 |

---

## 数据流动与流程 (Data Flow & Workflow)

系统通过单一的 `ReportState` 对象贯穿整个生命周期，不同阶段负责填充 State 中的特定字段。

1.  **初始化与规划 (Init & Planning)**
    - **输入**: 用户指令 (`user_input`)。
    - **输出**: 结构化大纲树 (`state.outline_tree`) 和 需求对象 (`state.requirements`)。

    说明：系统不再使用「字数/篇幅」来控制输出长度，而是使用「详细程度挡位」控制内容深度。
    - 全局默认挡位：`state.requirements.detail_level`（brief/normal/detailed/exhaustive）
    - 章节挡位：`OutlineNode.detail_level`（由 LLM 在生成大纲时为每个章节自动指定，并在 scoping 阶段做兜底规范化）
    - 大纲层级：最多 **2 级**（例如 `3.2`），scoping 阶段会对超过 2 级的节点做剪枝并合并信息到二级摘要中。

2.  **研究阶段 (Research)**
    - **输入**: 大纲树。
    - **过程**: 将大纲打平为搜索任务 -> 并发执行 Tavily 与（LLM 生成 questions + Milvus 向量检索/重排）-> 合并结果 -> 按话题相关性去重/筛选/排序。
    - **可选（提高实时性）**: `config.research_append_current_date_to_queries = True` 会在每条 query 后追加当前日期（UTC, `YYYY-MM-DD`）。
    - **输出**: 来源列表 (`state.sources`) 和 分章节的引用索引 (`state.citations_by_section`)。
    - **跳过研究阶段**: 通过 `config.skip_research = True` 可跳过此阶段，直接进入写作阶段。适用于离线测试、已有外部来源数据、或快速原型验证场景。跳过时会在 `state.issues_log` 中记录 `research_skipped` 警告。

3.  **写作阶段 (Writing Loop)**
    - **输入**: 大纲节点 + 关联的搜索来源。
    - **过程**: 逐章生成 Quarto Markdown（引用使用 `[@source_id]`）。
        - **章节规划 (Plan)**: 优先生成二级标题的主体内容（排除 引言/概述/摘要/总结/结论 等"总览/总结类"章节），随后生成这些"总览/总结类"章节，最后生成一级标题的过渡段落（当一级标题包含子章节时）。
        - **来源继承 (Source Inheritance)**: 当写作一级标题的"过渡段落"（`is_transition=True`）时，系统会自动合并该章节所有子章节的来源（`allowed_sources`），确保过渡段落能够引用子章节研究阶段收集的参考资料。此逻辑同时应用于写作、审核和修订阶段。
        - **上下文模式 (Context Mode)**: 通过 `config.writing_context_mode` 控制写作 Prompt 的上下文感知方式：
            - `full_written_sections`: 注入所有已写章节的完整内容（full text），并跳过"其他章节摘要/全局表图公式清单"等额外注入。**此模式下会跳过章节摘要生成（`summarize_section`），因为摘要仅用于 `chapter_and_summaries` 模式。**
            - `chapter_and_summaries`: 注入本章（一级标题）下已写内容全文；其他章节仅注入标题，若已写则在标题下附带摘要；全局表图公式清单仍可按 `inject_assets_in_writing` 注入。
        - **写作单位 (Writing Unit)**: 通过 `config.writing_unit_level` 控制写作粒度，默认 `2`（按二级标题撰写）；设为 `1` 时按一级标题撰写（不再单独生成二级标题内容）。
        - **写作模式 (Writing Mode)**: 通过 `config.writing_agent_enabled` 控制写作方式：
            - **Agent 模式 (默认启用)**: 使用 `langchain.agents.create_agent` 构建自主决策的 Agent。Agent 可在写作过程中调用 `search_academic_sources` 工具搜索额外的学术论文和 NIST 标准，自主判断何时需要补充资料、何时完成写作。
                - **工具列表**: `search_academic_sources` - 搜索学术来源（arXiv, IEEE, ACM, NIST 等）
                - **迭代控制**: 通过 `config.agent_max_iterations` 控制最大迭代次数（默认 5），通过 `config.agent_max_search_per_section` 控制单章节最大搜索次数（默认 3）
                - **新来源处理**: Agent 搜索到的新来源会同步更新到 `state.sources` 和 `state.citations_by_section`，后续章节可复用
                - **回退机制**: Agent 执行异常时自动回退到传统单次 LLM 调用模式
            - **传统模式**: 单次 LLM 调用生成章节内容，不支持动态搜索
        - **Draft (Write)**: LLM 生成章节 body Markdown。
            - **技术要点**: 
                - 强制使用 `$` (行内) 和 `$$` (独立) 数学公式符号（禁止 `\( \)`）。
                - 支持 Quarto 交叉引用：公式 `{#eq-id}`, 图 `{#fig-id}`, 表 `{#tbl-id}`。
                - 公式 Label 必须与 display math 的结尾 `$$` 同行：`$$ ... $$ {#eq-id}`，正文引用用 `@eq-id`；禁止孤立 `{#eq-id}` 单行 label 与手工编号（如 `式(1)` / `Eq. (1)`）。
                - 格式修复：写作与渲染前会运行 `normalize_markdown_for_pandoc`，对常见 LLM 误差做 best-effort 修复（例如将误写在公式内容行内的 `{#eq-id}` 移到关闭 `$$` 行，避免在 docx 中原样泄漏）。
                - 图（image/figure）Caption 必须写在图片 alt text，Label 必须挂在同一行属性：`![caption](path){#fig-id ...}`，正文引用用 `@fig-id`；禁止单独 caption 行包含 `{#fig-id}`、以及孤立 `{#fig-id}` 单行 label 与手工编号（如 `图1:` / `Figure 1:`）。
                - 表格 Caption 必须使用 Quarto 规范：表格后紧跟 `: 表题 {#tbl-id}`，正文引用用 `@tbl-id`；禁止手工编号（如 `表1:`/`Table 1:`）、`**表1：...**` 伪标题、以及裸 `{#tbl-id}` 单行 label。
                - 禁止输出 Heading（由系统外层自动包裹 `<!-- section_id -->` 和 Markdown 标题）。
        - **Review**: 并行运行 Reviewers (Math, Consistency, SearchVerification, SourceAlignment) 产生 Issue 列表。
        - **Revise**: 根据 Issue 修正 Markdown，保持 Quarto 兼容性。
    - **输出**: `state.section_markdown` + `state.report_markdown`。

    详细程度挡位语义（约束的是“内容形态/深度”，不是字数）：
    - brief（简述）：概念综述为主，尽量避免推导与过多细节
    - normal（常规）：一般步骤与流程介绍，包含工程落地要点
    - detailed（详尽）：包含原理解释 + 公式/方程 + 适当的图表/表格
    - exhaustive（事无巨细）：包含更深入原理、推导式讲解、分析（如复杂度/安全性/假设/局限/对比数据）等

4.  **审校与渲染 (Copyedit & Render)**
    - **Copyedit (Map-Reduce)**:
        - **Review Subgraph**: 
            - **Map**: 将 `state.report_markdown` 拆分为文本块 (`plan_copyedit_chunks`)。
            - **Worker**: 并行执行审查 (`copyedit_review_chunk`)。
            - **Reduce**: 聚合 Issues (`merge_copyedit_issues`)。
        - **Apply Subgraph**:
            - **Map**: 识别受影响章节 (`plan_apply`)。
            - **Worker**: 并行修正章节 (`apply_section`)。
            - **Reduce**: 合并回主文档 (`merge_apply`)。
    - **Render**: 使用 `Quarto` 将文档渲染为 `.docx`。
        - **输出目录结构**：所有输出文件统一存放在 `_outputs/{timestamp}/` 下（时间戳格式 `YYYYMMDD_HHMMSS`）：
            ```
            _outputs/
            └── 20260126_153045/
                ├── {title}.docx      # 最终 Word 报告（以报告标题命名）
                ├── report.qmd        # Quarto 源文件
                └── sources.json      # CSL JSON 引用库
            ```
        - 过程：
            1. 生成 `report.qmd`（包含 YAML Header, Bibliography 设置）。
            2. 生成 `sources.json` (CSL JSON 格式)。
            3. 调用 `quarto render report.qmd --to docx`。

---

## 引用最佳实践 (Citations Best Practice)

- **统一 citekey**：整个流水线只允许使用 `state.sources[*].source_id` 作为 citekey，写作/审校阶段必须原样引用（不要自行添加/删除 `src_` 前缀）。
- **渲染前纠错**：渲染阶段会对正文中的 Pandoc 引用做兼容性归一（例如 `src_123`/`123` 的历史混用），并将未知 citekey 记录到 `state.issues_log`，避免 `... ?` 泄漏到 docx。

### 跨章节交叉引用解析

渲染阶段会自动解析跨章节的 Quarto 交叉引用（`@tbl-`/`@fig-`/`@eq-`）。

**背景问题**：
- 每个章节的资产 ID 会被添加命名空间后缀（如 `tbl-params` → `tbl-params-895a07`）以避免冲突
- 当其他章节引用该资产时，引用会被错误地添加不同后缀（如 `@tbl-params-acff46`）
- 这导致 Quarto 找不到对应定义，渲染时显示 `?`

**解决方案**：
- `resolve_crossref_ids` 函数在渲染前扫描全文
- 建立 base_id → full_id 映射表
- 将未匹配的引用重写为正确的完整 ID

**限制与建议**：
- 如果多个章节定义了相同 base_id（如都写 `{#tbl-params}`），系统会选择文档中第一个定义并记录警告
- 建议使用具体的、带语义前缀的 ID（如 `tbl-hqc-security-params`）以避免歧义

---

## Quarto 依赖

本项目渲染 docx **默认使用 Daytona Sandbox**（snapshot: `quarto_daytona_snapshot`）执行 `quarto render`，
因此本机不再强制要求安装 Quarto（本机仅负责生成/上传 `report.qmd` 与 `sources.json`；最终 `.docx` 默认不落地本地，而是从 Sandbox 下载为字节并上传到 OSS 生成下载链接；如需调试，可关闭 `report_upload_to_oss` 回退为下载 `.docx` 到本地输出路径）。

如需使用本机 Quarto 渲染（不走 Sandbox），将 `config.quarto_use_sandbox = False`，此时才需要本机安装 `Quarto`
（以及其内置的 Pandoc）。

安装提示：
- 访问 [Quarto 官网](https://quarto.org/docs/get-started/) 下载并安装。
- 确保 `quarto` 在系统 PATH 中。

渲染配置（见 `utils/quarto_render.py`）：
- 自动生成 YAML Front Matter (title, bibliography, csl, format 等)。
- 支持 `quarto_csl_path`（可选）。为空时会根据 `citation_style` 在 `templates/` 下自动选择 CSL；缺少则回退到 `templates/ieee.csl`。
- Sandbox 渲染相关配置：
  - `quarto_use_sandbox`（默认 True）
  - `quarto_daytona_snapshot`（默认 "quarto"）
  - `quarto_daytona_timeout_sec`（默认 1800，0 表示不设超时）

---

## 开发规范 (Conventions)

- **文档同步**: 修改代码后，对应修改AGENTS.md。
- **类型检查**: 所有新函数必须包含类型注解，且通过 `from __future__ import annotations` 支持延迟求值。
- **状态修改**: 严禁在节点函数外修改全局状态。所有变更必须通过返回新的或修改后的 `ReportState` 实现。
- **错误处理**: 调用外部 API（LLM/Search）必须包裹 `try-except`，并将非致命错误记录到 `state.issues_log`。
- **公式规范**: 内部统一使用 LaTeX 字符串，渲染层负责转换。

## 忽略的文件

不要查看以下文件
- TODO.md，不允许查看和修改
- .env，假设所有环境变量已经配置好
