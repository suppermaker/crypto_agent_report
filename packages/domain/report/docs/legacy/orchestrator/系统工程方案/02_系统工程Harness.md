# 系统工程 Harness

版本：v3  
日期：2026-04-30

## 1. 任务拆解

### Phase 0：方案与边界冻结

目标：

- 明确最终 `agent.py` 只保留 `orchestrator`、`qa_problem`、`image`。
- 标记 `report_generation` 为迁移来源，不再承载新功能设计。
- 建立系统工程文档集。

交付：

- `01_系统工程Spec.md`
- `02_系统工程Harness.md`
- `03_核心类图.md`
- `04_核心时序图.md`
- `05_Pydantic接口定义.py`
- `06_Pipeline执行报告.md`
- 更新 `docs/AGENT.md`

硬闸门：

```bash
test -f packages/domain/report/src/crypto_agent_domain/report/workflows/orchestrator/docs/系统工程方案/01_系统工程Spec.md
test -f packages/domain/report/src/crypto_agent_domain/report/workflows/orchestrator/docs/系统工程方案/05_Pydantic接口定义.py
```

### Phase 1：生命周期核心

目标：

- 新增 `workflows/orchestrator/lifecycle/`。
- 实现 `ReportSession`、`EvidenceItem`、`ReportArtifact`、`SectionState`、`ReportOperation`、`UserIntent`。
- 实现 `ReportLifecycleStore`，底层使用 `ToolSessionStore`。
- 实现 `validate_thread_id()`、`escape_key_component()`、`compute_content_hash_*()`、`atomic_publish()`。
- 将 `05_Pydantic接口定义.py` 的文档契约转成运行时代码；运行时代码落点以 `lifecycle/types.py` 为准，文档文件不得被业务代码直接导入。

存储与并发要求：

- 默认后端是 `ToolSessionStore` 管理的本地 session 文件；所有 key 必须由 `escape_key_component()` 生成。
- `ReportLifecycleStore` 不接收未校验的绝对路径。
- 新增 `LifecycleLock` 协议；默认实现使用同目录 POSIX advisory file lock。
- 同一 `thread_key` 的写操作必须在锁内串行化；`atomic_publish()` 内部执行 sequence 校验。
- 本地文件后端只允许 Linux/POSIX 单主机多进程并发；Windows、非 POSIX 文件系统或多实例部署必须先实现数据库型 store 并复用同一并发测试。
- artifact 先写临时对象，schema 与 hash 校验通过后发布为不可变 version。
- active version 更新、operation 写入、session `sequence_number` 增加必须同处一个发布临界区。
- `validate_version_chain(report_id, candidate)` 必须覆盖首版本、父版本存在性、循环引用、version 唯一性和同 parent 多后继场景。
- `check_permission(owner_user_id, resource_ref, permission)` 必须覆盖 session、artifact、evidence 的资源级权限。
- `owner_user_id` 必须来自 `RunnableConfig.configurable["user_id"]`，并传入 `ToolExecutionContext.user_id` 与 lifecycle store。
- `sanitize_error_details(raw)` 必须在写入 `ServiceResult.error_details` 前执行。
- 增加 CI 检查，禁止运行时代码导入 `docs/系统工程方案/05_Pydantic接口定义.py`。
- 增加平台检测；本地文件 store 的并发测试只在 Linux/POSIX 环境作为通过条件。
- `operation_log_tail` 必须有 retention limit，完整 operation 仍保存为独立对象。

硬闸门：

```bash
python -m compileall packages/domain/report/src/crypto_agent_domain/report/workflows/orchestrator packages/domain/report/src/crypto_agent_domain/report/tools -q
uv run pytest packages/domain/report/tests/workflows/orchestrator -q
```

新增测试：

| 测试 | 验收 |
|---|---|
| `test_lifecycle_types.py` | Pydantic schema、状态枚举、错误码合法 |
| `test_lifecycle_gates.py` | thread/key/path/hash/permission 校验 |
| `test_lifecycle_store.py` | session save/load、artifact save/load、sequence 冲突、atomic publish |
| `test_lifecycle_concurrency.py` | 同一 thread 并发 publish 只允许一个 sequence 获胜 |
| `test_lifecycle_version_chain.py` | 首版本、父版本、循环引用、重复 version 校验 |
| `test_lifecycle_version_chain_properties.py` | 随机生成版本链并验证无环、唯一性和 active 指针一致性 |
| `test_lifecycle_permission.py` | 非 owner 不能读写 session、artifact、evidence |
| `test_lifecycle_identity.py` | `RunnableConfig.configurable.user_id` 到 `owner_user_id` 的注入与校验 |
| `test_lifecycle_error_sanitizer.py` | `error_details` 不含密钥、token、全文和异常栈 |
| `test_lifecycle_retention.py` | `operation_log_tail` 截断后完整 operation 对象仍可读取 |
| `test_lifecycle_contract.py` | 运行时 Pydantic 类型与文档契约字段保持一致 |

### Phase 2：材料管理迁入 orchestrator

目标：

- 新增 `MaterialIngestionService`。
- 从 `preprocessor/graph.py` 抽出材料解析、文件内容拉取、结构化抽取、章节映射。
- 继续复用 `AttachmentInfoTool`、`DocumentEmbeddingTool`、`StructuredInfoExtractTool`、`CoreInfoChapterMapTool`。
- 输出 evidence 和 structured snapshot，不直接推进 writer。

硬闸门：

```bash
uv run pytest packages/domain/report/tests/tools/test_attachment_info_tool.py \
  packages/domain/report/tests/tools/test_document_embedding_tool.py \
  packages/domain/report/tests/tools/test_structured_info_extract_tool.py \
  packages/domain/report/tests/tools/test_core_info_chapter_map_tool.py -q
```

新增测试：

| 测试 | 验收 |
|---|---|
| `test_material_ingestion_service.py` | 同一材料 hash 去重；新材料生成 evidence；抽取结果写入 session |

### Phase 3：规划与写作迁入 orchestrator

目标：

- 新增 `ReportPlanningService`。
- 新增 `ChapterWritingService`。
- 保留 `planner/config/schema.py` 作为章节 schema 来源。
- 复用 `DependencyContextTool`、`WriterArtifactStoreTool`、`ImageSessionReadTool`、`ScoreSummaryTool`。
- writer 不再由 `report_generation/writer/graph.py` 控制。

硬闸门：

```bash
uv run pytest packages/domain/report/tests/tools/test_writer_tools.py -q
```

新增测试：

| 测试 | 验收 |
|---|---|
| `test_report_planning_service.py` | 计划可加载，章节 ID 与 schema 对齐 |
| `test_chapter_writing_service.py` | 批次拓扑正确，writer artifact 写入，确定性章节计算通过 |

### Phase 4：渲染、审核、发布迁入 orchestrator

目标：

- 新增 `ReportRenderingService`。
- 新增 `ReportAuditingService`。
- 新增 `ReportPublishingService`。
- 渲染服务读取 writer artifact 和模板资源，输出 docx。
- 审核服务输出 `AuditResult`。
- 发布服务调用 `ReportLifecycleStore.atomic_publish()`。

硬闸门：

```bash
python -m compileall packages/domain/report/src/crypto_agent_domain/report/workflows/orchestrator packages/domain/report/src/crypto_agent_domain/report/workflows/report_generation/renderer -q
```

新增测试：

| 测试 | 验收 |
|---|---|
| `test_report_rendering_service.py` | 模板存在、变量合并、输出 docx 路径存在 |
| `test_report_auditing_service.py` | 完整性/一致性结果结构化 |
| `test_report_publishing_service.py` | artifact、operation、active version 一致 |

### Phase 5：orchestrator 图接管报告生成/问答/修改

目标：

- 扩展 `workflows/orchestrator/graph.py`。
- 增加节点：`load_session`、`parse_intent`、`ingest_materials`、`plan_report`、`write_chapters`、`render_report`、`audit_report`、`publish_report`、`retrieve_report_context`、`build_edit_plan`、`apply_section_patch`。
- 报告生成、问答、修改都从 orchestrator 入口完成。

硬闸门：

```bash
uv run pytest packages/domain/report/tests/workflows/orchestrator -q
```

新增 smoke：

```bash
uv run python -m crypto_agent_domain.report.workflows.orchestrator.harness.smoke_report_lifecycle \
  --input-path word/1689639379401088.pdf \
  --thread-id orchestrator_lifecycle_smoke \
  --skip-external \
  --output-json /tmp/orchestrator_lifecycle_smoke.json
```

验收 JSON：

```json
{
  "status": "passed",
  "active_report_id": "...",
  "active_version_id": "...",
  "artifact_status": "published",
  "section_count": 1,
  "evidence_count": 1
}
```

### Phase 6：顶层路由收敛

目标：

- 修改 `report/agent.py`。
- 移除 `report_subgraph`、`route_to_report_agent()`、`report_agent` 节点。
- 用户报告生成、文档信息提取和材料管理都路由到 `orchestrator`。
- 报告生成和材料管理路由必须注入 `orchestrator_lifecycle=True` 和明确 `intent_kind`；通用工具编排不注入 lifecycle update。
- 报告编辑和报告问答的内部节点保留为预留能力，但顶层 router 不绑定 `route_to_edit_report` 或 `route_to_ask_report`。
- `intent_kind="manage_materials"` 只执行材料入库链路，不能继续推进报告生成与发布链路。

硬闸门：

```bash
rg -n "report_agent|route_to_report_agent|report_subgraph|workflows[.]report_generation[.]agent" packages/domain/report/src/crypto_agent_domain/report/agent.py
```

期望：无匹配。

新增测试：

| 测试 | 验收 |
|---|---|
| `test_report_agent_router.py` | 报告生成/材料管理路由到 orchestrator 并注入 lifecycle intent；编辑/问答请求不进入 lifecycle edit/QA 分支；通用工具编排不注入 lifecycle update；题库路由到 qa；图片路由到 image |
| `test_orchestrator_lifecycle_graph.py` | 材料管理在 `ingest_materials` 后停止，生成/发布字段保持空值 |

### Phase 7：移除 report_generation 运行入口

目标：

- `report_generation` 不再作为 workflow 入口导入。
- 可复用配置、模板、prompt、纯函数已经被 orchestrator services 或 tools 使用。
- 旧 graph 文件只在迁移完成后删除，删除前必须有 orchestrator smoke 覆盖。

硬闸门：

```bash
rg -n "workflows[.]report_generation[.]agent|report_generation[.]agent" \
  packages/domain/report/src \
  packages/domain/report/tests \
  --glob '*.py' \
  --glob '!**/docs/**'
```

期望：无运行入口依赖。

## 2. 迁移检查清单

| 检查项 | 通过标准 |
|---|---|
| 顶层入口 | `agent.py` 只有 `orchestrator`、`qa_problem`、`image` |
| report_generation | 不再被顶层路由调用 |
| 材料管理 | 通过 `MaterialIngestionService` 和工具系统完成 |
| 计划 | 通过 `ReportPlanningService` 加载并校验 |
| 写作 | 通过 `ChapterWritingService` 写 writer artifact |
| 渲染 | 通过 `ReportRenderingService` 生成 docx |
| 审核 | 通过 `ReportAuditingService` 输出结构化审核 |
| 发布 | 通过 `ReportPublishingService` 和 `atomic_publish()` 更新 active version |
| 问答 | 只基于 active artifact 的章节和 evidence 回答 |
| 修改 | 生成新 version，不覆盖旧 version |

## 2.1 阶段提交边界

每个 Phase 都必须以硬闸门通过作为完成条件。若某 Phase 未通过：

- 不推进到后续 Phase。
- 不删除旧运行入口。
- 不更新顶层 `report/agent.py` 的报告路由。
- 已新增的服务或类型只能作为未接入代码存在，不能被生产入口调用。

`report_agent` 的删除只能发生在 Phase 6，且必须满足：

1. Phase 1-5 的单元测试和 orchestrator lifecycle smoke 均通过。
2. 报告生成和材料管理已由 orchestrator 覆盖；报告问答和报告修改仍为预留能力，生产入口未开放。
3. `rg -n "workflows[.]report_generation[.]agent|report_generation[.]agent" packages/domain/report/src packages/domain/report/tests --glob '*.py' --glob '!**/docs/**'` 不再发现运行入口依赖。

迁移期间，Phase 1-5 的新 lifecycle/services 不得接入生产路由；它们只允许被单元测试、harness smoke 和人工验证命令调用。Phase 6 修改顶层路由时，需要在审查记录中列出旧 `report_agent` 入口的调用点清单和删除证据。

## 3. 通用硬闸门

每个阶段至少运行：

```bash
python -m compileall packages/domain/report/src/crypto_agent_domain/report/workflows/orchestrator packages/domain/report/src/crypto_agent_domain/report/tools -q
uv run pytest packages/domain/report/tests/tools packages/domain/report/tests/workflows/orchestrator -q
```

触及顶层路由时增加：

```bash
python -m compileall packages/domain/report/src/crypto_agent_domain/report/agent.py -q
```

Phase 1 起增加：

```bash
python -c "import os, platform, sys; sys.exit(0 if os.name == 'posix' and platform.system() == 'Linux' else 1)"
rg -n "系统工程方案/05_Pydantic接口定义|05_Pydantic接口定义" \
  packages/domain/report/src/crypto_agent_domain/report \
  --glob '*.py' \
  --glob '!**/workflows/orchestrator/docs/系统工程方案/05_Pydantic接口定义.py'
rg -n "lifecycle|ReportLifecycleStore|ReportPublishingService" \
  packages/domain/report/src/crypto_agent_domain/report/agent.py \
  packages/domain/report/src/crypto_agent_domain/report/workflows/orchestrator/graph.py
```

期望：前两条命令通过；第三条在 Phase 1-5 期望无生产路由接入匹配，Phase 6 后按路由收敛审查重新评估。

触及渲染/审核时增加：

```bash
python -m compileall packages/domain/report/src/crypto_agent_domain/report/workflows/report_generation/renderer packages/domain/report/src/crypto_agent_domain/report/workflows/report_generation/auditor -q
```

Phase 4 模板路径检查：

```bash
uv run pytest packages/domain/report/tests/workflows/orchestrator/test_report_rendering_service.py -q
```

必须覆盖：`ReportRenderingConfig.template_root` 存在、模板路径位于 `allowed_roots` 内、路径遍历被拒绝。

## 4. 审查重点

- 是否还在新增对旧报告入口模块的依赖。
- 是否把 graph 控制逻辑复制到新位置但没有抽象服务接口。
- 是否绕过 `ToolExecutor` 调用工具实现。
- 是否把材料全文、章节全文或工具大结果注入 prompt。
- 是否缺少 active version、evidence、operation、artifact 的一致性记录。
- 是否用章节号关键词或文件名特例代替 schema/索引。
- 是否缺少 `ReportLifecycleStore` 的 Protocol/ABC 方法签名。
- 是否缺少 `ReportRenderingService` 的模板路径配置注入。
