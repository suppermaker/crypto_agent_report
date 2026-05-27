# report 智能体当前工作流程与报告生成流程

日期：2026-05-06

本文按当前代码实现描述 `report` 智能体的运行流程。当前生产入口已经收敛为顶层 `REPORTAgent` 路由到 `image`、`orchestrator`、`qa_problem` 三条 workflow；密评报告生成和材料管理通过 `orchestrator` 的 lifecycle 分支执行。`workflows/report_generation/` 不再作为运行入口，但其 prompt、章节 schema、模板、渲染和审核纯函数仍被 `orchestrator/services` 复用。

## 1. 顶层入口

入口类是 `crypto_agent_domain.report.agent.REPORTAgent`。它的 `router_node` 使用 `qwen3_max.bind_tools(...)` 在 5 个 route 工具中做唯一选择：

| 路由工具 | 进入节点 | 状态更新 | 适用意图 |
|---|---|---|---|
| `route_to_image` | `image` | 无 | 图片理解、图片分析、生成或修改视觉内容 |
| `route_to_orchestrator` | `orchestrator` | 无 | 通用工具编排、已生成报告的编辑/问答类泛化处理 |
| `route_to_generate_report` | `orchestrator` | `orchestrator_lifecycle=True`，`intent_kind="generate_report"` | 生成密评报告、撰写报告 |
| `route_to_manage_materials` | `orchestrator` | `orchestrator_lifecycle=True`，`intent_kind="manage_materials"` | 只整理、提取、入库或更新报告材料 |
| `route_to_qa_problem` | `qa_problem` | 无 | 密码测评题库、标准、规范、流程、合规问答 |

顶层图结构：

```text
START
  -> router
      -> image -> END
      -> orchestrator -> END
      -> qa_problem -> END
```

示例：

```text
用户：请分析这张网络拓扑图里有哪些密码设备。
路由：route_to_image -> image

用户：根据这些材料生成密评报告。
路由：route_to_generate_report -> orchestrator lifecycle

用户：把今天上传的材料先整理入库，暂时不生成报告。
路由：route_to_manage_materials -> orchestrator lifecycle，仅执行材料入库

用户：读取本地 output/a.md 的前 100 行。
路由：route_to_orchestrator -> 普通 orchestrator 工具编排

用户：Q12345 这道密评题怎么选？
路由：route_to_qa_problem -> qa_problem
```

## 2. orchestrator 的两种模式

`workflows/orchestrator/graph.py` 的 `_route_start` 决定进入哪条路径：

```text
if state["orchestrator_lifecycle"] is True:
    START -> load_session
else:
    START -> orchestrator
```

### 2.1 普通工具编排分支

普通分支节点是 `orchestrator_node`，内部调用 `run_context_aware_agent`：

```text
prepare_context_state
  -> 构建或刷新 snapshot
  -> clamp summaries
  -> get_current_section_task
  -> build_ctx_buffer
  -> current_turn + 1
  -> current_chapter_id

_runtime_messages
  -> SystemMessage(ctx_buffer)
  -> 最近 WINDOW_SIZE=6 条历史消息

_BASE_AGENT
  -> qwen3_max
  -> tools: read_local_file, run_image_agent_tool

_sanitize_tool_messages
  -> 大 ToolMessage 通过 FileSessionStore 落盘
  -> messages 中只保留摘要和路径引用
  -> ctx_artifacts 记录工具结果索引
```

普通分支只处理可执行工具任务，不进入报告生命周期版本管理。它的系统 prompt 明确要求：

- 本地文件读取调用 `read_local_file`。
- 附件、图片、抽图、图像分析调用 `run_image_agent_tool`。
- 工具返回图片分析内容后，最终回复直接使用工具原始文本。
- 不把文件全文、图片 session 全量内容或大 JSON 塞进消息历史。

### 2.2 lifecycle 分支

lifecycle 分支是报告生成、材料管理、未来报告问答/编辑的结构化控制面。当前顶层 router 只把 `generate_report` 和 `manage_materials` 绑定到生产入口；`ask_report` 和 `edit_report` 节点在 orchestrator 内保留，但顶层没有对应 route 工具。

当前 lifecycle DAG：

```text
START
  -> load_session
  -> parse_intent
  -> ingest_materials
      -> END                         # manage_materials
      -> plan_report                 # generate_report
          -> write_chapters
          -> render_report
          -> audit_report
          -> publish_report
          -> END

parse_intent
  -> retrieve_report_context -> END   # ask_report，当前未开放顶层入口
  -> build_edit_plan -> apply_section_patch -> END  # edit_report，当前未开放顶层入口
  -> orchestrator -> END              # 其他意图
```

每个 lifecycle 阶段返回 `ServiceResult`。节点根据 `result.status` 写入 `lifecycle_status`，失败则通过 gate 停止后续阶段，不发布报告版本。

## 3. 运行配置与目录

生命周期配置从 `RunnableConfig.configurable` 和 state 合并而来，核心函数是 `_lifecycle_runtime_config`。

默认运行根：

```text
CRYPTO_AGENT_REPORT_RUNTIME_ROOT 环境变量
或 Path.cwd()/output/report_orchestrator
```

默认派生目录：

| 字段 | 默认值 | 用途 |
|---|---|---|
| `lifecycle_root` | `<runtime_root>/lifecycle` | `ReportSession`、evidence、artifact、operation 的持久化根 |
| `writer_output_dir` | `<runtime_root>/writer` | writer artifact JSON 输出目录 |
| `render_output_dir` | `<runtime_root>/render` | docx 初稿/终稿输出目录 |
| `template_roots` | `workflows/report_generation/renderer/templates` | 当前 docx 模板允许根 |
| `generated_data_roots` | `[writer_output_dir]` | 渲染和发布读取 writer artifact 的允许根 |
| `report_draft_roots` | `[render_output_dir]` | 审核、发布读取 docx 的允许根 |
| `final_report_roots` | `[render_output_dir]` | 发布读取最终 docx 的允许根 |

路径读取和写入不是自由路径：`graph.py`、`rendering.py`、`auditing.py`、`publishing.py` 都会校验目标路径必须位于配置的允许 roots 内；`lifecycle_root` 还会拒绝带 symlink component 的路径。

`thread_id` 和 `user_id` 是 lifecycle 写操作的必需身份链路。缺少 `user_id` 时，`load_session` 会失败并返回：

```text
报告生成未完成：会话初始化失败，请确认请求 metadata 中包含有效的 chat_id 和 user_id。
```

## 4. 报告生成主流程

`intent_kind="generate_report"` 的完整流程如下。

### 4.1 load_session

输入：

- `thread_id`
- `user_id`
- `lifecycle_root`
- `lifecycle_root_roots`

处理：

- 用 `FileReportLifecycleStore.from_root(lifecycle_root)` 构建 store。
- `load_session(thread_id, user_id)` 读取会话。
- 若 session 不存在，创建新的 `ReportSession(thread_id, owner_user_id)`。
- 若 session 已存在，校验 `owner_user_id` 与当前 `user_id` 一致。

输出：

- `thread_id`
- `owner_user_id`
- `report_session`

### 4.2 parse_intent

输入：

- `intent_kind`
- 可选 `question`
- 可选 `target_sections`

处理：

- 当前生产入口的 intent 不是 LLM 二次分类，而是顶层 route 工具显式写入。
- 构建 `UserIntent(intent=IntentKind(...), confidence_score=1.0, confidence_reason="explicit lifecycle intent")`。

输出：

- `user_intent`

### 4.3 ingest_materials

服务：`MaterialIngestionService`

输入来源：

- `messages`
- `file_list` 或 `existing_files`
- `resolved_files`
- `file_vector_uri` 或 `existing_vector_uris`
- `data_dir`
- `user_text`
- `text_chunks`
- `structured_prompts`
- `structured_extract_enabled`
- `conflict_resolution`
- 当前 state 作为 `context_state`

处理顺序：

1. 调用 `AttachmentInfoTool` 从消息和已有文件中解析附件，输出 `file_list` 和 `current_files`。
2. 如果同时有 `resolved_files` 和 `data_dir`，调用 `DocumentEmbeddingTool` 生成或复用向量 URI。
3. 将用户文本和当前附件写入 evidence index。evidence ID 基于内容 hash，例如 `ev_text_<hash>`、`ev_file_<hash>`；相同内容会被识别为 duplicate evidence。
4. 如果存在 `text_chunks` 和结构化 prompts，调用 `StructuredInfoExtractTool` 提取并合并结构化信息。
5. 调用 `CoreInfoChapterMapTool` 把结构化核心信息映射到第二章相关字段。
6. 生成 `StructuredInfoSnapshot`，并作为 `structured_extract` 类型 evidence 写入 session。

输出：

- `material_ingestion_result`
- `file_list`
- `current_files`
- `file_vector_uri`
- `key_info`
- `core_info`
- `system_key_info_chapter2`

如果 intent 是 `manage_materials`，图在这里结束，并设置 `lifecycle_status="passed"`，不会继续规划、写作、渲染、审核或发布。

### 4.4 plan_report

服务：`ReportPlanningService`

输入：

- 可选 `chapter_ids`

处理：

- 从 `REPORT_STRUCTURE` 加载章节顺序。
- 如果传入 `chapter_ids`，只保留这些章节。
- 对每个章节读取 `CHAPTER_SCHEMAS`：
  - `prompts`
  - `key_info_filter`
  - `dep_chapters`
  - `dep_pictures`
- 校验章节 ID 存在、计划非空、无重复章节、依赖章节在计划中。

输出：

- `report_plan`
- `chapter_specs`
- `dependency_map`

当前 `REPORT_STRUCTURE` 的顺序不是文档自然顺序，而是 writer 数据流顺序：附录 A、部分 5/6 章、第四章汇总和分析、系统信息、第 7 章、第 1/2/3 章、前置摘要与建议。

### 4.5 write_chapters

服务：`ChapterWritingService`

输入：

- `report_plan`
- `dependency_map`
- `context_state`
- 可选 `initial_generated_data`
- `writer_output_dir`
- `generation_mode`
- `writer_max_concurrency`
- 可选 `writer_llm`
- 可选 `image_session_store`

生成模式：

| 模式 | 触发条件 | 行为 |
|---|---|---|
| `deterministic_only` | 配置或 state 显式给了 `chapter_ids` 时默认 | 只生成确定性章节，其他章节跳过 |
| `with_llm` | 未指定 `chapter_ids` 时默认 | 确定性章节用工具计算，其他章节调用 writer LLM 按 prompt 输出 JSON |

处理顺序：

1. 调用 `ReportPlanningService` 解析计划。
2. 调用 `DependencyContextTool(action="build_batches")` 按依赖关系生成 writer 批次。
3. 调用 `WriterArtifactStoreTool(action="init")` 初始化 writer artifact JSON；若有 `initial_generated_data`，先写入 artifact。
4. 按批次并发写章节，默认最大并发 `4`。
5. 每个章节：
   - 如果在确定性章节集合中，调用 `ScoreSummaryTool` 计算 payload。
   - 如果是 `deterministic_only` 且不是确定性章节，记录为 skipped。
   - 如果是 `with_llm`，组装基本信息、依赖章节上下文、图片证据说明，然后逐个 prompt 调用 writer LLM，要求直接返回合法 JSON object。
6. 每个批次有新章节写入时，调用 `WriterArtifactStoreTool(action="save")` 保存完整 JSON。

当前确定性章节集合：

```text
section_5_2
section_3_1_3
section_7
front_overall_3_1
front_overall_3_10
```

输出：

- `generated_data_path`
- `generated_content`
- `writer_batches`

### 4.6 render_report

服务：`ReportRenderingService`

输入：

- `generated_data_path`
- `generated_data_roots`
- 可选 `template_path`
- `template_roots`
- 可选 `render_output_dir`
- `render_output_root`
- 可选 `render_context`

处理：

1. 校验模板路径存在，并位于 `template_roots` 内。
2. 校验 writer artifact JSON 位于 `generated_data_roots` 内。
3. 校验输出目录位于 `render_output_root` 内。
4. 读取 `generated_data_path` 的 JSON object。
5. 用 `merge_up_one_layer(generated_data)` 展平章节数据。
6. 合并调用方传入的 `render_context`。
7. 用 `pre_process_data` 做渲染上下文预处理。
8. 使用 `DocxTemplate` 渲染 docx。
9. 输出文件名格式为 `crypto_report_<UTC timestamp>.docx`。

输出：

- `report_draft_path`

### 4.7 audit_report

服务：`ReportAuditingService`

输入：

- `report_draft_path`
- `report_draft_roots`
- `key_info`

处理：

1. 校验报告 docx 位于允许 roots 内。
2. 调用 `auditor_tools.integrity_check(report_path)`。
3. 调用 `auditor_tools.consistency_check(report_path, key_info)`。
4. 合并为 `AuditResult`：
   - `passed`
   - `integrity_passed`
   - `consistency_passed`
   - `issues`
   - `audit_ref`

输出：

- `audit_result`
- `final_report_path` 当前等于 `report_draft_path`

当前图节点只在 service 失败时阻断后续阶段；`AuditResult.passed=False` 会被保留在 artifact 中，但 `audit_report_node` 本身仍返回 `status="succeeded"`。

### 4.8 publish_report

服务：`ReportPublishingService`

输入：

- `report_id`
- `parent_version_id`
- `generated_data_path`
- `generated_data_roots`
- `report_draft_path`
- `report_draft_roots`
- `final_report_path`
- `final_report_roots`
- `audit_result`
- `user_intent`
- `section_titles`

处理：

1. 校验最终 docx、writer artifact、draft docx 均位于允许 roots 内。
2. 读取 writer artifact JSON。
3. 计算内容 hash，hash 输入包含：
   - final report 文件 sha256
   - generated data
   - audit result
4. 生成或继承 `report_id`。
5. 用 `report_id`、`session.sequence_number + 1` 和内容 hash 生成 `version_id`。
6. 构建 `ReportArtifact`：
   - `status=REVIEWED`，进入 store 后发布为 `PUBLISHED`
   - `writer_artifact_ref`
   - `generated_data_path`
   - `report_draft_path`
   - `final_report_path`
   - `section_index`
   - `audit_result`
7. 构建 `ReportOperation(status=RUNNING)`。
8. 调用 `FileReportLifecycleStore.atomic_publish(...)`：
   - 获取 per-thread 文件锁
   - 校验 owner 权限
   - 校验 sequence number
   - 校验版本链
   - 保存 artifact
   - 保存 operation
   - 更新 session 的 active report/version、report index、operation tail、sequence number

输出：

- `report_session`
- `active_report_id`
- `active_version_id`
- `artifact_status="published"`
- `section_count`
- `evidence_count`
- `final_report_path`
- `final_message`
- `lifecycle_status="passed"`

最终消息格式：

```text
🎉 **报告生成与审核通过**
✅ **报告版本**: <active_version_id>
📄 **报告文件路径**: <final_report_path>
```

## 5. 产物模型

### 5.1 session

`ReportSession` 是线程级生命周期状态：

```text
thread_id
owner_user_id
active_report_id
active_version_id
evidence_index
report_index
operation_log_tail
operation_count
sequence_number
updated_at
```

### 5.2 evidence

`EvidenceItem` 表示可追溯材料：

```text
evidence_id
source_type: user_text | uploaded_file | image | online_form | structured_extract | generated_section
source_ref
content_hash
extracted_text_ref
structured_ref
vector_ref
summary
created_at
```

### 5.3 artifact

`ReportArtifact` 表示一个报告版本：

```text
report_id
version_id
parent_version_id
status
writer_artifact_ref
generated_data_path
report_draft_path
final_report_path
download_ref
section_index
audit_result
created_at
```

### 5.4 operation

`ReportOperation` 表示一次生命周期操作：

```text
operation_id
intent
status
target_report_id
target_version_id
target_sections
evidence_ids
gate_results
result_ref
error_code
session_sequence
duration_ms
created_at
finished_at
```

## 6. 示例

### 6.1 最小生成示例

这个例子只生成 `system_info_table`，使用调用方传入的 `initial_generated_data` 和临时模板。它对应当前测试 `test_orchestrator_lifecycle_graph_generates_a_published_artifact` 的核心路径。

```python
from pathlib import Path
from docx import Document
from langchain_core.messages import HumanMessage

from crypto_agent_domain.report.workflows.orchestrator.graph import orchestrator


def write_template(path: Path) -> None:
    doc = Document()
    doc.add_paragraph("{{ system_name }} {{ conclusion }}")
    doc.save(path)


async def run(tmp_path: Path) -> dict:
    template_path = tmp_path / "template.docx"
    writer_output_dir = tmp_path / "writer"
    render_output_dir = tmp_path / "render"
    write_template(template_path)

    return await orchestrator.ainvoke(
        {
            "orchestrator_lifecycle": True,
            "messages": [HumanMessage(content="生成报告")],
            "user_text": "系统A 材料",
            "initial_generated_data": {
                "system_info_table": {
                    "system_name": "系统A",
                    "conclusion": "符合",
                }
            },
            "key_info": {"system_name": "系统A"},
        },
        config={
            "configurable": {
                "intent_kind": "generate_report",
                "thread_id": "thread-demo",
                "user_id": "user-demo",
                "lifecycle_root": str(tmp_path / "lifecycle"),
                "lifecycle_root_roots": [str(tmp_path)],
                "chapter_ids": ["system_info_table"],
                "writer_output_dir": str(writer_output_dir),
                "generated_data_roots": [str(writer_output_dir)],
                "template_path": str(template_path),
                "template_roots": [str(tmp_path)],
                "render_output_dir": str(render_output_dir),
                "render_output_root": str(tmp_path),
                "report_draft_roots": [str(render_output_dir)],
                "final_report_roots": [str(render_output_dir)],
                "report_id": "report_demo",
                "section_titles": {"system_info_table": "系统信息表"},
                "structured_extract_enabled": False,
            }
        },
    )
```

预期关键输出：

```json
{
  "lifecycle_status": "passed",
  "active_report_id": "report_demo",
  "artifact_status": "published",
  "section_count": 1,
  "evidence_count": 1,
  "final_report_path": "/tmp/.../render/crypto_report_....docx"
}
```

这个例子中：

- `user_text="系统A 材料"` 会形成一条 `user_text` evidence。
- `chapter_ids=["system_info_table"]` 使 writer 默认进入 `deterministic_only`。
- `initial_generated_data` 已包含模板需要的字段，因此 writer artifact 可直接用于渲染。
- 发布后 session 的 `active_report_id` 为 `report_demo`，`active_version_id` 由内容 hash 生成。

### 6.2 只整理材料示例

```python
from langchain_core.messages import HumanMessage

from crypto_agent_domain.report.workflows.orchestrator.graph import orchestrator


result = await orchestrator.ainvoke(
    {
        "orchestrator_lifecycle": True,
        "messages": [HumanMessage(content="整理材料")],
        "user_text": "系统A 新增材料：使用国密 SSL VPN 进行远程接入。",
    },
    config={
        "configurable": {
            "intent_kind": "manage_materials",
            "thread_id": "thread-materials-demo",
            "user_id": "user-materials-demo",
            "lifecycle_root": "/tmp/report-lifecycle",
            "lifecycle_root_roots": ["/tmp"],
            "structured_extract_enabled": False,
        }
    },
)
```

预期行为：

```json
{
  "lifecycle_status": "passed",
  "material_ingestion_result": {
    "evidence_ids": ["ev_text_..."]
  },
  "report_plan": [],
  "generated_data_path": null,
  "active_version_id": null
}
```

该流程不会调用 `plan_report`、`write_chapters`、`render_report`、`audit_report`、`publish_report`。

### 6.3 结构化信息抽取示例

当 `user_text` 较长且 `structured_extract_enabled` 未关闭时，节点会：

```text
user_text
  -> split_text_to_chunks(user_text, 20000)
  -> generate_prompts(structured_info_schema, target_depth=2)
  -> StructuredInfoExtractTool
  -> CoreInfoChapterMapTool
  -> key_info/core_info/system_key_info_chapter2
  -> StructuredInfoSnapshot evidence
```

例如用户输入：

```text
被测系统名称为统一身份认证平台，部署在政务云。
互联网接入边界部署 SSL VPN，使用 SM2 证书认证和 SM4 会话加密。
数据库敏感字段使用 SM4 加密存储，重要日志每日生成 SM3 摘要。
```

可能形成的状态片段：

```json
{
  "key_info": {
    "系统名称": "统一身份认证平台",
    "部署环境": "政务云",
    "数据在互联网或内网传输时，采用何种加密协议": "SSL VPN，SM2 证书认证，SM4 会话加密",
    "数据库中敏感字段（或文件系统）是否加密，存储在什么介质上": "数据库敏感字段使用 SM4 加密存储"
  },
  "core_info": {
    "...": "..."
  },
  "system_key_info_chapter2": {
    "section_2_2": {
      "...": "..."
    }
  }
}
```

具体字段名由 `structured_info_schema` 和 `CoreInfoChapterMapTool` 决定，不由节点硬编码。

### 6.4 writer 依赖示例

以 `appendix_a_4` 为例，其章节 schema 声明：

```text
prompts: ["prompt_A_4_table1"]
dep_chapters: ["appendix_a_2"]
dep_pictures: ["var_A_4_images"]
```

写作该章节时：

```text
slice_chapter_key_info(state, "appendix_a_4")
  -> 基本信息 JSON

DependencyContextTool(action="format_context", dependency_ids=["appendix_a_2"])
  -> 已生成的 A.2 章节上下文

ImageSessionReadTool(thread_id=session.thread_id, picture_vars=["var_A_4_images"])
  -> 图片证据说明

writer_llm.ainvoke([
  SystemMessage(load_prompt("prompt_A_4_table1") + STRICT_JSON_SUFFIX),
  HumanMessage(context_text),
])
  -> JSON object
```

模型输出必须是合法 JSON object；解析失败会抛出 `ChapterWritingError`，service 返回 `ServiceResult(status="failed", gate="writing")`。

## 7. 当前边界和未开放能力

- `report/agent.py` 当前没有 `route_to_ask_report` 或 `route_to_edit_report`。因此报告问答和报告编辑节点虽存在于 orchestrator 内部，但不是顶层生产入口。
- `workflows/report_generation/` 当前仍被 `orchestrator/services` 读取资源和纯函数，包括章节结构、章节 schema、prompt loader、docx 模板、渲染预处理、审核工具。
- `manage_materials` 是严格的材料入库流程；成功后必须停止，不生成报告版本。
- `ReportAuditingService` 会产出 `AuditResult.passed`，但当前 graph 只按 service 是否执行失败来决定是否继续发布。
- 普通 orchestrator 分支只暴露 `read_local_file` 和 `run_image_agent_tool` 两个 LangChain 工具；生命周期服务内部使用 report tool system 的 `ToolExecutor` 调用更多类式工具。

## 8. 快速定位

| 主题 | 当前代码位置 |
|---|---|
| 顶层路由 | `packages/domain/report/src/crypto_agent_domain/report/agent.py` |
| orchestrator 图 | `packages/domain/report/src/crypto_agent_domain/report/workflows/orchestrator/graph.py` |
| 普通工具 adapter | `packages/domain/report/src/crypto_agent_domain/report/workflows/orchestrator/tools.py` |
| prompt | `packages/domain/report/src/crypto_agent_domain/report/workflows/orchestrator/prompts.py` |
| 上下文状态 | `packages/domain/report/src/crypto_agent_domain/report/workflows/orchestrator/context/state.py` |
| ctx buffer | `packages/domain/report/src/crypto_agent_domain/report/workflows/orchestrator/context/ctx_builder.py` |
| lifecycle 模型 | `packages/domain/report/src/crypto_agent_domain/report/workflows/orchestrator/lifecycle/types.py` |
| lifecycle store | `packages/domain/report/src/crypto_agent_domain/report/workflows/orchestrator/lifecycle/store.py` |
| 材料入库 | `packages/domain/report/src/crypto_agent_domain/report/workflows/orchestrator/services/material_ingestion.py` |
| 报告规划 | `packages/domain/report/src/crypto_agent_domain/report/workflows/orchestrator/services/planning.py` |
| 章节写作 | `packages/domain/report/src/crypto_agent_domain/report/workflows/orchestrator/services/chapter_writing.py` |
| 报告渲染 | `packages/domain/report/src/crypto_agent_domain/report/workflows/orchestrator/services/rendering.py` |
| 报告审核 | `packages/domain/report/src/crypto_agent_domain/report/workflows/orchestrator/services/auditing.py` |
| 报告发布 | `packages/domain/report/src/crypto_agent_domain/report/workflows/orchestrator/services/publishing.py` |
| 章节顺序 | `packages/domain/report/src/crypto_agent_domain/report/workflows/report_generation/planner/config/chapter.py` |
| 章节 schema | `packages/domain/report/src/crypto_agent_domain/report/workflows/report_generation/planner/config/schema.py` |
| lifecycle 图测试 | `packages/domain/report/tests/workflows/orchestrator/test_orchestrator_lifecycle_graph.py` |
