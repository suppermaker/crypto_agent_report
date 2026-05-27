# 系统工程 Spec

版本：v3  
日期：2026-04-30

## 1. 最终目标

最终 `report/agent.py` 只保留三条 workflow：

| workflow | 目标职责 |
|---|---|
| `orchestrator` | 报告生命周期控制面：材料管理、报告生成、报告修改、报告问答、通用工具编排；当前生产入口只开放报告生成和材料管理，报告修改和报告问答为预留能力 |
| `qa_problem` | 与具体报告版本无关的密评题库、标准、规范、流程问答 |
| `image` | 独立视觉理解、图片抽取、图片分析任务 |

`workflows/report_generation` 的固定子图逐步退出顶层运行入口。它内部可复用能力必须被拆分为 orchestrator 下的服务、工具或纯函数，而不是以 `report_agent` 子图形式继续存在。

## 2. 背景与当前基线

当前代码结构中：

- `report/agent.py` 顶层路由仍包含 `report_agent`、`orchestrator`、`qa`、`image_agent`。
- `workflows/report_generation/agent.py` 是固定流水线：`preprocessor -> planner -> writer -> renderer -> auditor`。
- `workflows/orchestrator/graph.py` 已具备上下文工程能力：`snapshot`、`summaries`、`ctx_buffer`、`ctx_artifacts`、工具结果瘦身。
- `report/tools/` 已具备类式工具系统：`BaseTool`、`ToolExecutor`、`ToolRegistry`、`ToolSessionStore`、`OrchestratorToolAdapter`。
- `report_generation/preprocessor` 和 `writer` 已经开始调用工具系统中的可复用工具。

因此系统工程的正确方向是：把 `report_generation` 的 orchestration 权限迁到 `orchestrator`，把可复用算法保留下来，删除重复 graph 控制层。

## 3. 迁移原则

| 原则 | 说明 |
|---|---|
| 控制面唯一 | 报告生命周期只由 `orchestrator` 决定，不再由旧报告入口模块决定 |
| 能力可复用 | 材料解析、章节计划、章节写作、渲染、审核发布拆成服务/工具 |
| 状态可追溯 | 报告会话、证据、章节、版本、操作记录全部结构化 |
| 上下文有界 | 不把材料全文、章节全文、工具大结果直接塞入 prompt |
| 工具统一 | 文件、session、外部 client、确定性计算必须通过工具系统或服务接口 |
| 无冗余入口 | `report/agent.py` 不再同时暴露 `report_agent` 和 `orchestrator` 两条报告入口 |
| 不写样例特例 | 章节定位、依赖、证据绑定必须来自 schema、索引或稳定算法 |

## 4. 最终架构

```text
report/agent.py
  router
    ├── orchestrator
    ├── qa_problem
    └── image

workflows/orchestrator/
  graph.py
  lifecycle/
    types.py
    constants.py
    ids.py
    gates.py
    store.py
    intent.py
    routing.py
    evidence.py
    retrieval.py
    edit_plan.py
  services/
    material_ingestion.py
    report_planning.py
    chapter_writing.py
    report_rendering.py
    report_auditing.py
    report_publishing.py
  context/
    state.py
    snapshot.py
    ctx_builder.py
    artifact_store.py
```

`workflows/report_generation` 的目标状态：

| 当前目录 | 目标处理 |
|---|---|
| `preprocessor/graph.py` | 控制逻辑迁入 `orchestrator/services/material_ingestion.py`；可复用 prompt/schema/utils 留存或迁到工具 |
| `planner/graph.py` | 固定计划加载迁入 `orchestrator/services/report_planning.py` |
| `planner/config/` | 保留为章节 schema 配置，作为 orchestrator 依赖来源 |
| `writer/graph.py` | 控制逻辑迁入 `orchestrator/services/chapter_writing.py` |
| `writer/tools.py`、`scoring.py`、`chapter_3_calculator.py` | 可复用纯函数迁入工具或服务内部模块 |
| `renderer/graph.py` | 控制逻辑迁入 `orchestrator/services/report_rendering.py` |
| `renderer/templates/` | 保留为模板资源，路径由 rendering service 统一读取 |
| `auditor/graph.py` | 控制逻辑迁入 `orchestrator/services/report_auditing.py` 与 `report_publishing.py` |
| `harness/smoke_real_inputs.py` | 改为 orchestrator harness 的真实输入 smoke |

## 5. Orchestrator 职责

Orchestrator 是报告生命周期控制面。

| 职责 | 必须做 | 不做 |
|---|---|---|
| 意图识别 | 结构化识别生成、修改、问答、材料管理、图片、题库 | 不用自由文本路由直接进写作 |
| 会话管理 | 维护 active report/version、证据索引、操作记录 | 不用聊天历史充当状态 |
| 材料管理 | 调用工具解析附件、抽取结构化信息、建立 evidence | 不把材料全文注入 prompt |
| 报告生成 | 调度 planning/writing/render/audit/publish 服务 | 不继续调用旧报告入口模块 |
| 报告修改 | 预留定位章节、生成 edit plan、局部改写、重审、发布新版本的节点和契约；生产入口暂未开放 | 不直接编辑 docx 二进制文本 |
| 报告问答 | 预留基于 active version 检索章节和证据回答的节点和契约；生产入口暂未开放 | 不用通用知识补写报告事实 |
| 工具编排 | 通过 `ToolExecutor` 调用工具 | 不绕过工具系统拼路径或读 session |

## 6. report_generation 能力迁移映射

| 旧能力 | 当前位置 | 新落点 | 迁移要求 |
|---|---|---|---|
| 附件列表解析 | `preprocessor.get_files()` | `MaterialIngestionService` + `AttachmentInfoTool` | 返回 `EvidenceItem` |
| 文件内容拉取与向量化 | `preprocessor.vector_files()` | `MaterialIngestionService` + `DocumentEmbeddingTool` | 向量 URI 写入 evidence |
| 结构化信息抽取 | `preprocessor.parse_user_info()` | `MaterialIngestionService` + `StructuredInfoExtractTool` | 输出 `StructuredInfoSnapshot` |
| 核心信息章节映射 | `CoreInfoChapterMapTool` | 保持工具，orchestrator 调用 | 写入 session snapshot |
| 报告计划加载 | `planner.tools.get_report_plan()` | `ReportPlanningService` | 输出 `ReportPlan` |
| 章节依赖批次 | `DependencyContextTool` | 保持工具，writing service 调用 | 作为写作拓扑 |
| 章节写作 | `writer.node_write_batch()` | `ChapterWritingService` | 写入 `WriterArtifactStoreTool` |
| 分值汇总 | `ScoreSummaryTool` | 保持工具 | 作为确定性章节计算 |
| 图片上下文 | `ImageSessionReadTool` | 保持工具 | 图片 evidence 与章节绑定 |
| Word 渲染 | `renderer.node_render()` | `ReportRenderingService` | 输入为 `ReportArtifact` + writer artifact |
| 完整性/一致性审核 | `auditor.node_audit()` | `ReportAuditingService` | 输出 `AuditResult` |
| MinIO 上传发布 | `auditor.upload_local_file()` | `ReportPublishingService` | 发布 active version |

## 7. 生命周期对象

| 对象 | 说明 |
|---|---|
| `ReportSession` | 一个 thread 内的报告工作台，记录 active version、证据、报告索引、操作尾部 |
| `EvidenceItem` | 用户文本、附件、图片、结构化抽取、生成章节等证据引用 |
| `ReportArtifact` | 报告版本，包含 writer artifact、渲染文件、章节索引、审核结果 |
| `SectionState` | 单章节状态，是修改和问答的最小业务单元 |
| `ReportOperation` | 用户动作记录，连接 intent、证据、章节、结果和质量闸门 |
| `UserIntent` | 结构化意图，决定 orchestrator 路由 |

完整字段见 `05_Pydantic接口定义.py`。

## 7.1 生命周期存储协议

生命周期数据由 `ReportLifecycleStore` 管理，底层只通过 `ToolSessionStore` 读写。Phase 1 的默认存储后端是本地 session 文件系统；后续如果替换为数据库，必须保持同一 Pydantic 契约和原子发布语义。

路径与 key 规则：

| 数据 | key 形态 | 说明 |
|---|---|---|
| session | `report_lifecycle/{thread_key}/session.json` | `thread_key` 由 `validate_thread_id()` 与 `escape_key_component()` 生成 |
| artifact | `report_lifecycle/{thread_key}/artifacts/{report_id}/{version_id}.json` | artifact 内容不可原地改写 |
| operation | `report_lifecycle/{thread_key}/operations/{operation_id}.json` | operation 追加写入，session 只保留尾部索引 |
| evidence | `report_lifecycle/{thread_key}/evidence/{evidence_id}.json` | evidence 以 `content_hash` 去重 |

并发与发布规则：

1. `atomic_publish()` 是唯一可以同时更新 artifact、operation、session active version 的入口。
2. Phase 1 必须提供 `LifecycleLock` 协议，默认实现为 `ToolSessionStore` 同目录下的 POSIX advisory file lock；同一 `thread_key` 写操作必须持有 session 级写锁。
3. 锁内必须重新读取 session 并校验 `sequence_number`；锁外读取结果不得直接作为发布依据。
4. 本地文件后端只声明 Linux/POSIX 单主机多进程一致性；Windows、非 POSIX 文件系统或多实例部署前必须实现数据库型 `ReportLifecycleStore`，并通过同一并发契约测试。
5. artifact 先写临时对象，通过 hash 和 schema 校验后再发布为正式对象。
6. session 的 `active_report_id`、`active_version_id`、`sequence_number` 与 operation `session_sequence` 必须在同一临界区更新。
7. 若发现 `sequence_number` 不匹配，返回 `PUBLISH_CONFLICT`，调用方不得覆盖已有 active version。
8. artifact 发布后不可修改；报告修改必须生成新 `version_id` 并记录 `parent_version_id`。

版本链规则：

1. `version_id` 由 `report_id`、session `sequence_number`、内容 hash 前缀组成，不能由调用方自由传入。
2. `ReportLifecycleStore.validate_version_chain(report_id, candidate)` 必须在发布前执行。
3. `parent_version_id` 为 `None` 时只能发布该 `report_id` 的首个版本。
4. `parent_version_id` 非空时必须存在于同一 `report_id` 的 artifact 索引中。
5. 从 candidate 沿 `parent_version_id` 反向遍历不得出现重复 version。
6. 允许同一 parent 派生多个后续 version，但 active version 只能由 `atomic_publish()` 的 sequence 校验决定。

## 7.2 错误码处置

服务层不得吞掉错误后返回成功。所有失败必须进入 `ServiceResult.error_code` 和 `QualityGateResult`。

| 错误码 | 类型 | 处置 |
|---|---|---|
| `UNAUTHENTICATED` | 认证缺失 | 终止当前 operation，要求上游注入已认证 user_id |
| `INVALID_THREAD`、`PERMISSION_DENIED` | 请求/权限错误 | 终止当前 operation，记录失败 gate |
| `INTENT_SCHEMA_INVALID`、`LOW_CONFIDENCE_INTENT` | 意图错误 | 终止当前 operation，要求上层补足结构化意图证据 |
| `MISSING_ACTIVE_REPORT`、`MISSING_ACTIVE_VERSION` | 会话状态错误 | 终止问答/修改 operation，保持 session active 指针不变 |
| `EVIDENCE_NOT_FOUND`、`SECTION_NOT_FOUND` | 引用错误 | 终止当前 service，不生成新 artifact |
| `SECTION_SCHEMA_INVALID`、`SCHEMA_MISMATCH` | 契约错误 | 阻断发布，保留 draft artifact 供审查 |
| `VERSION_CHAIN_INVALID`、`PUBLISH_CONFLICT` | 发布一致性错误 | 阻断 active version 更新，记录 operation 失败 |
| `RETENTION_LIMIT_EXCEEDED` | 存储策略错误 | 阻断新写入，要求先执行明确的数据清理任务 |
| `TOOL_EXECUTION_FAILED`、`EXTERNAL_SERVICE_FAILED` | 工具/外部依赖错误 | 当前 service 失败，错误向 operation 透传 |

错误详情规则：

- `ServiceResult.error_details` 只记录结构化、可审计字段，例如 `tool_name`、`provider_error_code`、`resource_ref`、`gate`。
- 不记录密钥、token、原始文件全文或未脱敏异常栈。
- 外部依赖错误必须保留 provider 级错误码或 HTTP 状态，不能只写自然语言描述。
- Phase 1 必须实现 `sanitize_error_details(raw)`，服务层写入 `ServiceResult.error_details` 前必须经过该函数。

`sanitize_error_details(raw: Mapping[str, Any]) -> dict[str, str | int | float | bool | None]` 的输出只能包含白名单键：`tool_name`、`provider`、`provider_error_code`、`http_status`、`resource_ref`、`gate`、`error_class`。其他键必须拒绝写入。

## 7.3 权限规则

`ReportSession.owner_user_id` 是必填字段。没有可验证用户身份时，不得执行写 session、写 artifact、发布 version 等操作。

身份来源：

1. Orchestrator 从 `RunnableConfig.configurable["user_id"]` 读取用户身份。
2. `ToolExecutionContext.user_id` 作为工具层传递来源，必须与 lifecycle `owner_user_id` 对齐。
3. `load_session(thread_id, owner_user_id)` 首次创建 session 时写入 owner；后续读取时必须校验传入 `owner_user_id` 与 session owner 一致。
4. `user_id` 为空、空白、默认占位值或与 session owner 不一致时，返回 `PERMISSION_DENIED`。
5. 上游网关或应用入口负责完成身份认证；orchestrator 只接受已经注入到 `RunnableConfig.configurable["user_id"]` 的认证结果，不从用户自然语言中解析身份。

权限校验由 `ReportLifecycleStore.check_permission(owner_user_id, resource_ref, permission)` 统一执行：

| 场景 | 必须校验 |
|---|---|
| 读取 session | `READ_SESSION` |
| 写入 evidence | `INGEST_EVIDENCE`、`WRITE_SESSION` |
| 写入 artifact | `WRITE_ARTIFACT`、`WRITE_SESSION` |
| 发布 active version | `PUBLISH_VERSION`、`WRITE_SESSION` |
| 报告问答读取章节 | `READ_ARTIFACT` |

## 7.4 Retention 规则

`ReportSession.operation_log_tail` 只保存最近 N 条操作摘要，N 在 `lifecycle/constants.py` 中定义。完整 operation 必须以独立对象写入 operation key。超过 retention 上限时，session tail 截断旧摘要，不删除独立 operation 对象。

## 8. 顶层 `agent.py` 目标形态

目标节点：

```text
START -> router
router -> orchestrator
router -> qa_problem
router -> image
router -> END
```

路由规则：

| 用户意图 | 目标 workflow |
|---|---|
| 报告生成、材料管理、通用工具编排 | `orchestrator` |
| 报告修改、报告问答 | `orchestrator` 内部预留能力，当前顶层生产入口不开放 lifecycle 分支 |
| 密评题库、标准、规范、流程、题号解析 | `qa_problem` |
| 独立图片理解、视觉内容分析、图片抽取 | `image` |

`orchestrator` 内部必须继续区分生命周期意图：

| 用户意图 | 顶层路由工具 | `Command.update` |
|---|---|---|
| 生成报告 | `route_to_generate_report` | `{"orchestrator_lifecycle": true, "intent_kind": "generate_report"}` |
| 材料管理 | `route_to_manage_materials` | `{"orchestrator_lifecycle": true, "intent_kind": "manage_materials"}` |
| 通用工具编排 | `route_to_orchestrator` | 不注入 lifecycle update |

预留但未开放的生命周期意图：

| 用户意图 | 预留 intent | 预留节点 | 当前生产入口 |
|---|---|---|---|
| 修改报告 | `edit_report` | `build_edit_plan`、`apply_section_patch` | 不绑定 `route_to_edit_report` |
| 报告问答 | `ask_report` | `retrieve_report_context` | 不绑定 `route_to_ask_report` |

`intent_kind="manage_materials"` 只执行材料解析、证据入库、结构化快照和 session 更新；材料管理成功后必须停止，不进入规划、写作、渲染、审核或发布链路。

移除项：

- 移除 `route_to_report_agent()`。
- 移除 `report_subgraph` 导入和节点。
- `orchestrator` 承担报告生成入口。

## 9. 质量闸门

| 闸门 | 触发点 | 验收 |
|---|---|---|
| 路由闸门 | `report/agent.py` | 只有 `orchestrator`、`qa_problem`、`image` 三个业务节点 |
| 意图闸门 | orchestrator 入口 | `UserIntent` schema 合法 |
| 会话闸门 | 生命周期操作前 | `thread_id` 真实且通过 key 校验 |
| 证据闸门 | 材料入库后 | `EvidenceItem.content_hash`、summary、source_ref 完整 |
| 计划闸门 | 写作前 | `ReportPlan` 与章节 schema 可加载 |
| 写作闸门 | 每批章节后 | writer artifact 存在，章节 JSON schema 合法 |
| 渲染闸门 | 渲染前 | 模板存在，变量完整，图片引用可解析 |
| 审核闸门 | 发布前 | 完整性与一致性检查通过 |
| 发布闸门 | 返回用户前 | `ReportArtifact`、operation、active version 原子一致 |
| 删除闸门 | 清理旧入口前 | orchestrator smoke 覆盖旧 report_generation 关键路径 |

## 10. 不做事项

- 不在最终状态保留 `report_agent` 顶层入口。
- 不让 orchestrator 调用旧报告入口模块完成报告生成。
- 不把 `report_generation` 的 graph 文件复制到 orchestrator 后继续维持两套控制流。
- 不用聊天历史、文件名、章节号关键词猜测报告状态。
- 不对 docx 做自由文本替换式修改。
- 不绕过 `ToolExecutor`、`ToolSessionStore` 或上下文工程写工具结果。
- 不用默认 `thread_id` / `user_id` 占位值通过校验。

## 11. 成功判定

完成后必须满足：

1. `report/agent.py` 只有 `orchestrator`、`qa_problem`、`image` 三条 workflow。
2. 用户要求生成报告时进入 `orchestrator`，不是旧报告入口模块。
3. `orchestrator` 能完成材料入库、结构化抽取、章节计划、章节写作、渲染、审核、发布。
4. 生成后的报告有 active version、章节索引、证据索引和操作记录。
5. 用户可以对 active version 问答和发起结构化修改。
6. `report_generation` 不再是运行入口；可复用资源均已迁入服务/工具/配置。
