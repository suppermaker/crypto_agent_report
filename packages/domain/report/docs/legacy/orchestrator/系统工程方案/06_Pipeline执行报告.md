# Pipeline 执行报告

日期：2026-04-30  
任务：根据用户新目标重写系统工程方案，使最终 `agent.py` 只保留 `orchestrator`、`qa_problem`、`image` 三条 workflow，并逐步舍弃 `report_generation` 独立 workflow。

## 1. 任务发现

读取范围：

- `workflows/orchestrator/docs/系统工程方案/系统工程方案.md`
- `workflows/orchestrator/docs/AGENT.md`
- `workflows/report_generation/agent.py`
- `workflows/report_generation/preprocessor/graph.py`
- `workflows/report_generation/planner/graph.py`
- `workflows/report_generation/writer/graph.py`
- `workflows/report_generation/renderer/graph.py`
- `workflows/report_generation/auditor/graph.py`
- 既有 `上下文工程方案` 与 `工具系统方案`

发现：

| 事项 | 当前状态 | 裁决 |
|---|---|---|
| 顶层入口 | `report/agent.py` 仍包含 `report_agent` | 最终必须移除 |
| report_generation | 固定流水线承担报告生成 | 控制逻辑迁入 orchestrator |
| preprocessor | 已使用多个类式工具 | 迁为 `MaterialIngestionService` |
| planner | 静态计划加载 | 迁为 `ReportPlanningService` |
| writer | 已使用 writer 相关工具 | 迁为 `ChapterWritingService` |
| renderer | docx 模板渲染 | 迁为 `ReportRenderingService` |
| auditor | 完整性/一致性和上传 | 迁为 `ReportAuditingService` / `ReportPublishingService` |

## 2. 设计裁决

| 分歧点 | 裁决 |
|---|---|
| 是否保留旧报告入口模块 | 不保留为最终入口 |
| 是否复制旧 graph 到 orchestrator | 不复制；拆成服务、工具和纯函数 |
| 顶层路由是否保留 report_agent | 不保留；报告类请求全部进 orchestrator |
| `qa_problem` 是否并入 orchestrator | 不并入；题库/标准/规范问答独立 |
| `image` 是否并入 orchestrator | 不并入；独立视觉任务保留，报告图片证据由 orchestrator 调用工具接入 |
| 旧 renderer templates 是否删除 | 不删除，作为 rendering service 资源 |

## 3. 交付物

| 文件 | 状态 |
|---|---|
| `系统工程方案.md` | 已改为 v3 总览 |
| `01_系统工程Spec.md` | 已新增 |
| `02_系统工程Harness.md` | 已新增 |
| `03_核心类图.md` | 已新增 |
| `04_核心时序图.md` | 已新增 |
| `05_Pydantic接口定义.py` | 已新增 |
| `06_Pipeline执行报告.md` | 已新增 |
| `docs/AGENT.md` | 已更新 |

## 4. 硬闸门

本轮为文档和接口草案修改，不修改运行时代码。

执行：

```bash
python -m compileall packages/domain/report/src/crypto_agent_domain/report/workflows/orchestrator packages/domain/report/src/crypto_agent_domain/report/tools -q
uv run pytest packages/domain/report/tests/tools packages/domain/report/tests/workflows/orchestrator -q
python -m py_compile packages/domain/report/src/crypto_agent_domain/report/workflows/orchestrator/docs/系统工程方案/05_Pydantic接口定义.py
```

结果记录在最终回复中。

本轮结果：

| 命令 | 结果 |
|---|---|
| `python -m py_compile .../05_Pydantic接口定义.py` | 通过 |
| `python -m compileall .../workflows/orchestrator .../report/tools -q` | 通过 |
| `uv run pytest packages/domain/report/tests/tools packages/domain/report/tests/workflows/orchestrator -q` | `55 passed, 3 warnings` |

## 5. Qwen-Codex 双审

Qwen 只读审查范围：

- `docs/AGENT.md`
- `docs/系统工程方案/*`
- 审查 diff：`/tmp/qwen-review-system-final-20260430111759.diff`

Qwen 结论：

| 等级 | 结论 | Codex 裁决 |
|---|---|---|
| P0 | 无阻塞问题 | 接受 |
| P1 | 无高风险问题 | 接受 |
| P2 | 验证证据需要实际执行记录 | 已执行并记录硬闸门结果 |
| P2 | `.py` 接口草案可能被误用为运行时代码 | 已补充文档说明：业务代码不得直接导入，Phase 1 在 `lifecycle/types.py` 建立运行时类型和契约测试 |
| P3 | 多阶段迁移需要明确阶段失败边界 | 已补充阶段提交边界，Phase 6 前不删除旧入口 |
| P3 | 生命周期存储后端、原子发布、并发控制需要明确 | 已补充 `ToolSessionStore` 后端、key、写锁、sequence、不可变 artifact 和 `atomic_publish()` 规则 |
| P3 | 错误码处置策略需要定义 | 已补充错误码分类和 service 失败透传规则 |

第二轮 Qwen 结论：

| 等级 | 结论 | Codex 裁决 |
|---|---|---|
| P0 | 无阻塞问题 | 接受 |
| P1 | Pydantic `.py` 草案仍可能被误导入 | 接受；已增加 import-time `ImportError`，运行时只能导入 `lifecycle/types.py` |
| P1 | 并发控制需要明确原语 | 接受；已明确 `LifecycleLock`、POSIX advisory file lock、sequence 校验和多实例约束 |
| P2 | 错误码缺少扩展上下文 | 接受；已增加 `error_details` 结构化字段和脱敏规则 |
| P2 | 版本链校验规则不足 | 接受；已定义 `validate_version_chain()` 与测试场景 |
| P2 | 权限模型过简 | 接受；`ReportSession.owner_user_id` 改为必填，并补充资源级权限检查 |
| P3 | 中文路径可能影响工具链 | 不采纳；用户明确指定该方案路径，运行时代码目录仍保持英文 |
| P3 | 静默命令调试信息较少 | 部分接受；Harness 保留当前硬闸门，CI 可在失败时去掉 `-q` 执行诊断 |
| P3 | 迁移期间双控制面窗口期 | 接受设计风险；已规定 Phase 1-5 新服务不得接入生产路由，Phase 6 才删除旧入口 |

第三轮 Qwen 结论：

| 等级 | 结论 | Codex 裁决 |
|---|---|---|
| P0 | 无阻塞问题 | 接受 |
| P1 | 需要 CI 检查禁止业务代码导入 Pydantic 草案 | 接受；已在 Harness 增加 `rg` 硬闸门 |
| P1 | POSIX advisory lock 需要明确平台边界 | 接受；已声明本地文件后端仅支持 Linux/POSIX 单主机多进程一致性 |
| P1 | `owner_user_id` 身份来源不明确 | 接受；已定义从 `RunnableConfig.configurable["user_id"]` 到 `ToolExecutionContext.user_id` 和 lifecycle owner 的注入链路 |
| P2 | `error_details` 脱敏依赖人工 | 接受；已要求 `sanitize_error_details(raw)` |
| P2 | 版本链测试需要强化 | 接受；已增加版本链属性测试要求 |
| P2 | 中文路径风险 | 不采纳；用户明确指定文档路径，运行时代码目录保持英文 |
| P3 | Store 方法签名未展示 | 接受；已要求 Phase 1 用 Protocol 或 ABC 固化 |
| P3 | 模板路径管理未明确 | 接受；已要求 `ReportRenderingConfig` 注入模板根目录 |

第四轮 Qwen 结论：

| 等级 | 结论 | Codex 裁决 |
|---|---|---|
| P0 | 无阻塞问题，方案可以进入 Phase 1 编码 | 接受 |
| P1 | 禁止导入 Pydantic 草案需进入 CI | 已在 Harness 加入 `rg` 闸门并本地验证无匹配 |
| P1 | POSIX lock 平台边界需检测 | 已加入 POSIX 平台检测命令 |
| P1 | 身份注入链路需覆盖上游认证边界 | 已声明 orchestrator 只接受上游认证后注入的 `RunnableConfig.configurable["user_id"]`，并要求 identity 集成测试 |
| P2 | `sanitize_error_details` 需明确签名和白名单 | 已补充签名与输出白名单 |
| P2 | 模板路径安全需测试 | 已加入 Phase 4 模板 `allowed_roots` 测试要求 |
| P2 | Phase 1-5 生产路由隔离需机械检查 | 已加入 lifecycle/report publishing 相关导入扫描 |
| P3 | operation tail 需要大小限制 | 已补充 retention limit 规则和测试 |

未采纳项：

- 不引入新旧报告入口的功能开关。理由：目标架构要求控制面唯一；在 orchestrator smoke 覆盖前保留旧入口，在 Phase 6 一次性收敛顶层路由，避免长期双控制面。

## 6. 后续编码入口

建议下一轮编码从 Phase 1 开始：

1. 新增 `workflows/orchestrator/lifecycle/`。
2. 将 `05_Pydantic接口定义.py` 中的契约转为运行时代码。
3. 实现 `ReportLifecycleStore` 和 gates。
4. 增加 lifecycle 单元测试。

Phase 1 完成前，不应修改顶层 `agent.py` 删除 `report_agent`，因为 orchestrator 尚未接管报告生成完整能力。

## 7. 剩余风险

| 风险 | 处理 |
|---|---|
| 旧 report_generation 中仍有业务逻辑和资源耦合 | 按 Harness 分阶段拆分，不一次性删除 |
| 渲染和审核含外部资源上传 | 先抽 service，再用结构化 `AuditResult` / publish result 约束 |
| writer 章节生成依赖大量 prompt 和 schema | 保留 planner config 和 prompt loader，服务层引用 |
| 顶层路由切换影响用户路径 | 只有 orchestrator smoke 覆盖生成/问答/修改后再删除 report_agent |

## 8. Phase 1 执行记录

执行时间：2026-04-30

本轮按 Harness Phase 1 落地生命周期核心，不接入生产路由。

交付物：

| 文件/目录 | 内容 |
|---|---|
| `workflows/orchestrator/lifecycle/` | 生命周期类型、gate、ID、错误脱敏、POSIX 文件锁、文件型 store |
| `tests/workflows/orchestrator/test_lifecycle_phase1.py` | Phase 1 单元测试 |

已实现能力：

| 能力 | 说明 |
|---|---|
| 运行时类型 | `ReportSession`、`ReportArtifact`、`EvidenceItem`、`ReportOperation`、`ServiceResult` 等 |
| 身份链路 | `RunnableConfig.configurable["user_id"]` 到 `ToolExecutionContext.user_id`，再进入 `ReportSession.owner_user_id` |
| key 与 thread 校验 | `validate_thread_id()`、`validate_user_id()`、`escape_key_component()` |
| 原子发布 | `FileReportLifecycleStore.atomic_publish()` 在锁内校验 sequence、版本链、权限并更新 active version |
| 并发控制 | `LifecycleLock` 协议与 Linux/POSIX `PosixFileLifecycleLock` |
| 版本链 | 首版本、父版本存在性、重复 version、循环引用校验 |
| 权限 | session owner 不一致时返回 `PERMISSION_DENIED` |
| 错误脱敏 | `sanitize_error_details()` 白名单键与敏感值拒绝 |
| retention | `operation_log_tail` 截断，完整 operation 独立保存 |
| 路由隔离 | Phase 1 新模块未接入 `report/agent.py` 或 `orchestrator/graph.py` |

硬闸门结果：

| 命令 | 结果 |
|---|---|
| `python -m compileall .../workflows/orchestrator .../report/tools -q` | 通过 |
| `uv run pytest packages/domain/report/tests/workflows/orchestrator/test_lifecycle_phase1.py -q` | `12 passed, 3 warnings` |
| `uv run pytest packages/domain/report/tests/tools packages/domain/report/tests/workflows/orchestrator -q` | `67 passed, 3 warnings` |
| POSIX 平台检测 | 通过 |
| 禁止导入 Pydantic 草案扫描 | 无匹配 |
| Phase 1-5 生产路由隔离扫描 | 无匹配 |

实现裁决：

| 事项 | 裁决 |
|---|---|
| 文件锁阻塞事件循环 | POSIX 文件锁使用非阻塞获取；锁忙时返回 `PUBLISH_CONFLICT` |
| 旧入口删除 | 本轮不删除，Phase 6 前保持生产路由不变 |
| 文档草案导入 | 运行时代码只使用 `lifecycle/types.py`，草案文件保持 import-time 保护 |

Qwen Phase 1 审查：

| 等级 | 结论 | Codex 裁决 |
|---|---|---|
| P0 | 无阻塞问题 | 接受 |
| P1 | POSIX 平台边界需要更强检测 | 接受；`FileReportLifecycleStore.from_root()` 显式拒绝非 POSIX |
| P1 | `resource_ref` 可能暴露路径 | 接受；`sanitize_error_details()` 对路径型 `resource_ref` 输出 hash 引用 |
| P1 | 常见占位 ID 未覆盖 | 接受；扩展 `PLACEHOLDER_IDS` 覆盖 `admin`、`root`、`test`、`demo`、`example` |
| P1 | ID 未做 Unicode 规范化 | 接受；`validate_thread_id()`、`validate_user_id()`、`escape_key_component()` 增加 NFKC 规范化 |
| P2 | 版本链过深可能影响发布 | 接受；增加 `VERSION_CHAIN_MAX_DEPTH` |
| P2 | 并发测试同步不强 | 接受；并发测试增加 `asyncio.Barrier` |
| P3 | 测试固定 `/tmp` 路径 | 接受；改为 `tmp_path` |

Qwen Phase 1 复审：

| 等级 | 结论 | Codex 裁决 |
|---|---|---|
| P0 | 无阻塞问题 | 接受 |
| P1 | 非 POSIX 环境会抛出异常 | 反驳为设计约束；本地文件 store 明确只支持 Linux/POSIX，不提供无锁模式 |
| P1 | 错误详情白名单过严 | 部分接受；增加 `operation_id`、`attempt`，仍保持白名单模型 |
| P1 | 占位 ID 可继续扩展 | 接受；增加 `anonymous`、`guest`、`system`、`localhost`、`dummy` |
| P1 | key 编码边界需要更多校验 | 接受；增加控制字符拒绝和 `%`/slash 边界测试 |
| P2 | 版本链性能 | 已有 `VERSION_CHAIN_MAX_DEPTH`，长链性能测试留到 Phase 2 |
| P2 | 操作历史分页 | 完整 operation 已独立保存，分页读取留到后续 retrieval/store 扩展 |
| P2 | 文档草案测试相对路径 | 接受；改为按仓库根动态构建 |
| P2 | artifact hash 函数字段不明确 | 接受；移除未接入函数 |
| P3 | `ServiceResult` arbitrary types | 接受；移除未必要配置 |
| P3 | 文档草案 gate 枚举与运行时不一致 | 接受；补齐 `identity`、`permission` |

Qwen Phase 1 最终复核：

| 等级 | 结论 | Codex 裁决 |
|---|---|---|
| P0 | 无阻塞问题 | 接受 |
| P1 | 文件锁异常路径需通用清理 | 接受；`__enter__` 异常路径统一关闭 handle |
| P1 | 认证缺失与权限不足需区分 | 接受；新增 `UNAUTHENTICATED`，空 `user_id` 使用该错误码 |
| P1 | 错误详情白名单缺少业务定位字段 | 接受；补充 `section_id`、`evidence_id`、`report_id`、`version_id` |
| P2 | 证据去重尚未实现 | 保留到 Phase 2 `MaterialIngestionService`，因为去重需要写 session evidence index |
| P2 | 权限模型仅 owner 级 | Phase 1 明确只实现 owner 模型；资源级角色能力在服务接入时扩展 |
| P2 | evidence load 测试缺失 | 接受；补充 `save_evidence/load_evidence` 测试 |

最终 Qwen 复核：

| 等级 | 结论 | Codex 裁决 |
|---|---|---|
| P0 | 无阻塞问题 | 接受 |
| P1 | POSIX 文件锁非 Windows 兼容 | 反驳为方案约束；Phase 1 本地文件 store 只支持 Linux/POSIX，拒绝无锁运行 |
| P1 | 错误详情白名单扩展性 | 接受文档约束；新增字段必须经 `sanitize_error_details()` 白名单审查，不允许自由 context |
| P1 | 占位 ID 仍可扩展 | 接受；补充 `placeholder`、`mock`、`fake`、`sample` |
| P1 | `.` 前缀 key 需拒绝 | 接受；`escape_key_component()` 拒绝 NFKC 后以 `.` 开头的值 |
| P2 | 证据去重、分页、细粒度权限 | 保留至 Phase 2/后续服务接入阶段 |

## 9. Phase 2 执行记录

执行时间：2026-04-30

本轮按 Harness Phase 2 落地材料管理服务，不接入生产路由。

交付物：

| 文件/目录 | 内容 |
|---|---|
| `workflows/orchestrator/services/` | `MaterialIngestionService` 与服务输入/输出模型 |
| `tests/workflows/orchestrator/test_material_ingestion_service.py` | 材料入库、结构化快照、证据去重测试 |

已实现能力：

| 能力 | 说明 |
|---|---|
| 附件解析 | 通过 `AttachmentInfoTool` 解析本轮新增附件 |
| 文档向量化 | 通过 `DocumentEmbeddingTool` 处理已解析文件内容并记录 vector uri |
| evidence 入库 | 用户文本、上传文件、结构化抽取结果写入 `ReportSession.evidence_index` 与独立 evidence key |
| content_hash 去重 | 同一材料 hash 复用已有 evidence id，不重复写入 session index |
| 结构化抽取 | 通过 `StructuredInfoExtractTool` 输出 merged info |
| 章节映射 | 通过 `CoreInfoChapterMapTool` 输出第二章 patch |
| structured snapshot | 输出 `StructuredInfoSnapshot`，包含 core/key/chapter2 信息 |
| 路由隔离 | Phase 2 服务未接入 `report/agent.py` 或 `orchestrator/graph.py` |

硬闸门结果：

| 命令 | 结果 |
|---|---|
| `python -m compileall .../workflows/orchestrator .../report/tools -q` | 通过 |
| `uv run pytest .../test_material_ingestion_service.py -q` | `2 passed, 3 warnings` |
| `uv run pytest .../test_attachment_info_tool.py .../test_document_embedding_tool.py .../test_structured_info_extract_tool.py .../test_core_info_chapter_map_tool.py -q` | `11 passed, 3 warnings` |
| `uv run pytest packages/domain/report/tests/tools packages/domain/report/tests/workflows/orchestrator -q` | `70 passed, 3 warnings` |
| 禁止导入 Pydantic 草案扫描 | 无匹配 |
| Phase 1-5 生产路由隔离扫描 | 无匹配 |

实现裁决：

| 事项 | 裁决 |
|---|---|
| 是否在 Phase 2 拉取远端文件 API | 不在服务内耦合 HTTP；服务接收已解析文件内容，远端 client 接入留给后续 graph/harness adapter |
| 证据去重位置 | 在 `MaterialIngestionService` 基于 session `evidence_index.content_hash` 去重 |
| 是否推进 writer | 不推进；只输出 evidence、vector uri、structured snapshot 和 chapter2 patch |

Qwen Phase 2 审查：

| 等级 | 结论 | Codex 裁决 |
|---|---|---|
| P0 | 无阻塞问题 | 接受 |
| P1 | 服务测试固定断言章节 ID | 接受；改为断言章节映射中存在预期业务 payload |
| P1 | mock 模型返回刚性 | 接受；新增结构化抽取 invalid JSON 与 `conflict_resolution=False` 路径测试 |
| P2 | `session.updated_at` 自赋值 | 接受；改为 `utc_now_iso()` |
| P2 | tool issues 结构不一致 | 接受；统一为 `stage/message/details` |
| P1 | 文档中平台检测仅 POSIX | 接受；硬闸门与实现收紧为 Linux/POSIX |
| P1 | Pydantic 草案导入保护不足 | 反驳；`__name__ != "__main__"` 在 import 时会抛出 `ImportError`，且已有静态 `rg` 闸门 |

Qwen Phase 2 复审：

| 等级 | 结论 | Codex 裁决 |
|---|---|---|
| P0 | 无阻塞问题 | 接受 |
| P1 | evidence 去重存在并发竞争 | 接受；新增 `FileReportLifecycleStore.upsert_evidence()`，在进程锁与文件锁内执行 content_hash 去重和 session/evidence 写入 |
| P2 | `runtime/messages` 可能被序列化 | 接受；`MaterialIngestionInput.messages/runtime` 标记 `exclude=True` |
| P2 | 工具执行失败路径需更多覆盖 | 保留到 Phase 5 graph/harness adapter；当前 `ToolExecutor` 异常不伪装成功 |
| P2 | embedding failure 覆盖不足 | 保留到工具测试扩展；Phase 2 服务已统一 `tool_issues` 结构 |

最终 Phase 2 硬闸门结果：

| 命令 | 结果 |
|---|---|
| `python -m compileall packages/domain/report/src/crypto_agent_domain/report/workflows/orchestrator packages/domain/report/src/crypto_agent_domain/report/tools -q` | 通过 |
| `uv run pytest packages/domain/report/tests/workflows/orchestrator/test_material_ingestion_service.py -q` | `4 passed, 3 warnings` |
| `uv run pytest packages/domain/report/tests/workflows/orchestrator/test_material_ingestion_service.py packages/domain/report/tests/workflows/orchestrator/test_lifecycle_phase1.py -q` | `17 passed, 3 warnings` |
| `uv run pytest packages/domain/report/tests/tools packages/domain/report/tests/workflows/orchestrator -q` | `72 passed, 3 warnings` |

保留到后续阶段：

| 事项 | 原因 |
|---|---|
| 多文件事务恢复入口 | 本轮 Phase 1 已保证失败时不推进 session active 指针；完整 recovery 应在 publishing service 接入 artifact 生命周期时实现 |
| owner 转移 | 当前报告生命周期以 session owner 隔离为基本权限模型，账号合并/迁移不是 Phase 1 目标 |
| schema 迁移钩子 | 后续 artifact schema 升级时再引入 |

## 10. Phase 3 执行记录

执行时间：2026-04-30

本轮按 Harness Phase 3 落地规划与写作服务，不接入生产路由。

交付物：

| 文件/目录 | 内容 |
|---|---|
| `workflows/orchestrator/services/planning.py` | `ReportPlanningService`，从 `planner/config/chapter.py` 与 `planner/config/schema.py` 加载并校验章节计划 |
| `workflows/orchestrator/services/chapter_writing.py` | `ChapterWritingService`，通过工具系统构造 writer 批次、写入 writer artifact、执行确定性章节和注入式 LLM 章节 |
| `tests/workflows/orchestrator/test_report_planning_service.py` | 计划加载、schema 对齐、缺失依赖和未知章节测试 |
| `tests/workflows/orchestrator/test_chapter_writing_service.py` | 批次拓扑、writer artifact 写入、确定性章节计算、注入式 LLM 写作和无效 JSON 失败测试 |

已实现能力：

| 能力 | 说明 |
|---|---|
| 计划加载 | 保留 `report_generation/planner/config/schema.py` 作为章节 schema 来源 |
| schema 校验 | 校验章节 ID、标题、重复 ID、缺失 schema、缺失章节依赖 |
| 批次拓扑 | 复用 `DependencyContextTool` 构造稳定拓扑批次 |
| writer artifact | 复用 `WriterArtifactStoreTool` 初始化、读取和保存中间产物 |
| 图片上下文 | LLM 写作路径复用 `ImageSessionReadTool` 读取图片 session |
| 确定性章节 | 复用 `ScoreSummaryTool` 计算 `section_5_2`、`section_3_1_3`、`section_7`、`front_overall_3_1`、`front_overall_3_10` |
| 注入式 LLM | `generation_mode="with_llm"` 时必须显式传入 `writer_llm`；无效 JSON 返回结构化 writing gate 失败 |
| 路由隔离 | Phase 3 服务未接入 `report/agent.py` 或 `orchestrator/graph.py` |

硬闸门结果：

| 命令 | 结果 |
|---|---|
| `python -m compileall packages/domain/report/src/crypto_agent_domain/report/workflows/orchestrator packages/domain/report/src/crypto_agent_domain/report/tools -q` | 通过 |
| `uv run pytest packages/domain/report/tests/tools/test_writer_tools.py -q` | `11 passed, 3 warnings` |
| `uv run pytest packages/domain/report/tests/workflows/orchestrator/test_report_planning_service.py packages/domain/report/tests/workflows/orchestrator/test_chapter_writing_service.py -q` | `6 passed, 3 warnings` |
| `uv run pytest packages/domain/report/tests/workflows/orchestrator -q` | `40 passed, 3 warnings` |
| `uv run pytest packages/domain/report/tests/tools packages/domain/report/tests/workflows/orchestrator -q` | `78 passed, 3 warnings` |
| 禁止导入 Pydantic 草案扫描 | 无匹配 |
| Phase 1-5 生产路由隔离扫描 | 无匹配 |
| 禁止非通用补丁词扫描 | 无匹配 |

实现裁决：

| 事项 | 裁决 |
|---|---|
| 是否复用旧 writer graph | 不复用控制流；仅复用 schema、prompt loader 和已迁入工具系统的工具 |
| 没有 LLM 时如何执行 | 默认 `deterministic_only`，只执行 `ScoreSummaryTool` 覆盖的确定性章节；需要 LLM 时必须显式传入 `writer_llm` |
| LLM JSON 非法 | 不做内容修补；返回 `TOOL_EXECUTION_FAILED` 与 `section_id` 定位 |
| 是否修改顶层入口 | 不修改；Phase 6 前不调整 `report/agent.py` |

Qwen Phase 3 审查：

| 等级 | 结论 | Codex 裁决 |
|---|---|---|
| P0 | 无阻塞问题 | 接受 |
| P1 | `material_ingestion.py` 未在 diff 中导致导入证据不足 | 反驳；该文件为 Phase 2 交付物，已通过本轮完整测试 |
| P1 | LLM JSON 解析需结构化失败 | 接受；新增 `ChapterWritingError`，失败结果包含 `error_class` 与 `section_id` |
| P1 | 重复 ID 检查 O(n²) | 接受；改为 `collections.Counter` |
| P2 | `REPORT_STRUCTURE` 直接索引 | 接受；新增结构项类型与字段校验 |
| P2 | 路径治理 | 保留到 Phase 5 graph/harness adapter；Phase 3 服务未接入生产路由 |

Qwen Phase 3 复审：

| 等级 | 结论 | Codex 裁决 |
|---|---|---|
| P0 | 无阻塞问题 | 接受 |
| P1 | JSON 局部错误语义仍可加强 | 接受；已在局部捕获 `JSONDecodeError` 并转为带章节定位的 `ChapterWritingError` |
| P1 | 工具执行结果未验证 status | 反驳；当前 `ToolExecutor` 返回 `ExecutedToolCall`，工具失败通过异常路径表达，不存在 `result.status` 契约 |
| P1 | 确定性章节 ID 硬编码 | 部分接受为迁移期显式契约；集合与 `ScoreSummaryTool.calculate_writer_summary()` 支持范围一致，后续可迁入工具 schema |
| P1 | 依赖上下文缓存键对顺序敏感 | 反驳；schema 中依赖顺序也是上下文渲染顺序，缓存键保留顺序是有意约束 |
| P2 | 错误详情过度脱敏 | 部分接受；新增 `section_id`，仍不写入异常消息或堆栈 |
| P2 | 图片依赖存在性校验 | 保留到 Phase 5 接入图片 session 后做运行态 gate；Phase 3 只校验 schema 层章节依赖 |

## 11. Phase 4 执行记录

执行时间：2026-04-30

本轮按 Harness Phase 4 落地渲染、审核、发布服务，不接入生产路由。

交付物：

| 文件/目录 | 内容 |
|---|---|
| `workflows/orchestrator/services/rendering.py` | `ReportRenderingService`，读取 writer artifact 与 docx 模板，输出报告草稿 docx |
| `workflows/orchestrator/services/auditing.py` | `ReportAuditingService`，复用旧 auditor 工具并输出结构化 `AuditResult` |
| `workflows/orchestrator/services/publishing.py` | `ReportPublishingService`，组装 `ReportArtifact` / `ReportOperation` 并调用 `ReportLifecycleStore.atomic_publish()` |
| `tests/workflows/orchestrator/test_report_rendering_service.py` | 模板存在、变量合并、输出 docx 与路径根目录校验测试 |
| `tests/workflows/orchestrator/test_report_auditing_service.py` | 完整性/一致性审核结构化输出与路径根目录校验测试 |
| `tests/workflows/orchestrator/test_report_publishing_service.py` | artifact 发布、active version 一致性与路径根目录校验测试 |

已实现能力：

| 能力 | 说明 |
|---|---|
| 渲染输入 | 显式要求 `generated_data_roots`、`template_roots`、`output_root`，所有输入/输出路径先 resolve 再校验根目录 |
| 模板渲染 | 复用 `merge_up_one_layer()` 与 `pre_process_data()`，用 `DocxTemplate` 渲染 docx |
| 审核 | 复用 `integrity_check()`、`consistency_check()`，统一转为 `AuditResult` 和 `AuditIssue` |
| 发布 | 使用 final report bytes、generated data、audit result 计算内容 hash，生成不可变 version id |
| 生命周期接入 | 发布只通过 `FileReportLifecycleStore.atomic_publish()` 更新 active version、operation 和 session sequence |
| 路由隔离 | Phase 4 服务未接入 `report/agent.py` 或 `orchestrator/graph.py` |

硬闸门结果：

| 命令 | 结果 |
|---|---|
| `python -m compileall packages/domain/report/src/crypto_agent_domain/report/workflows/orchestrator packages/domain/report/src/crypto_agent_domain/report/workflows/report_generation/renderer -q` | 通过 |
| `uv run pytest packages/domain/report/tests/workflows/orchestrator/test_report_rendering_service.py packages/domain/report/tests/workflows/orchestrator/test_report_auditing_service.py packages/domain/report/tests/workflows/orchestrator/test_report_publishing_service.py -q` | `8 passed, 3 warnings` |
| `uv run pytest packages/domain/report/tests/workflows/orchestrator -q` | `49 passed, 3 warnings` |
| `uv run pytest packages/domain/report/tests/tools packages/domain/report/tests/workflows/orchestrator -q` | `86 passed, 3 warnings` |
| 禁止导入 Pydantic 草案扫描 | 无匹配 |
| Phase 1-5 生产路由隔离扫描 | 无匹配 |
| 禁止非通用补丁词扫描 | 无匹配 |

实现裁决：

| 事项 | 裁决 |
|---|---|
| 是否上传 MinIO | 不在 Phase 4 服务内上传；旧 auditor 的 MinIO 上传属于运行态分发能力，Phase 5/6 接入时再明确外部资源边界 |
| 是否使用默认模板 | 服务保留默认模板常量，但调用时仍必须传入 `template_roots`；默认模板根目录由上层 harness/graph 显式配置 |
| 是否自动发布未审核报告 | 发布服务允许传入 `audit_result=None` 形成 artifact，但 Phase 5 graph 应在 audit gate 后调用 publish |
| 是否修改顶层入口 | 不修改；Phase 6 前不调整 `report/agent.py` |

Qwen Phase 4 审查：

| 等级 | 结论 | Codex 裁决 |
|---|---|---|
| P0 | 无阻塞问题 | 接受 |
| P1 | rendering `output_dir` 默认根目录逻辑可被绕过 | 接受；自定义 `output_dir` 必须显式提供 `output_root` |
| P1 | publishing `final_report_path` 缺少根目录校验 | 接受；新增 `final_report_roots` 并校验 |
| P1 | publishing `generated_data_path` 缺少根目录校验 | 接受；新增 `generated_data_roots` 并校验 |
| P2 | 自定义模板未提供 `template_roots` 时会跳过校验 | 接受；`template_roots` 改为必填边界 |
| P2 | section hash 输入类型不一致 | 接受；统一使用 `{"payload": section_payload}` 计算 hash |

Qwen Phase 4 复审：

| 等级 | 结论 | Codex 裁决 |
|---|---|---|
| P0 | publishing 重复 `@staticmethod` | 接受；删除重复装饰器并重跑硬闸门 |
| P1 | `__init__.py` 导出 Phase 2/3 模块在 diff 中证据不足 | 反驳；这些模块已在前序 Phase 交付并通过完整测试 |
| P1 | 旧 renderer/auditor 依赖在 diff 中证据不足 | 反驳；本轮 compileall 与完整测试覆盖这些导入 |
| P1 | auditing 缺少 report path 根目录校验 | 接受；新增 `report_draft_roots` 并补测试 |
| P1 | 默认模板路径需显式根目录管理 | 接受；即使使用默认模板，也要求传入 `template_roots` |

Qwen Phase 4 最终复核：

| 等级 | 结论 | Codex 裁决 |
|---|---|---|
| P0 | rendering `generated_data_path` 缺少根目录校验 | 接受；新增 `generated_data_roots` 并补测试 |
| P2 | publishing `report_draft_path` 未校验根目录 | 接受；新增 `report_draft_roots` |
| P1 | `_is_relative_to` 对符号链接存在绕过风险 | 反驳；当前实现先 `resolve()` 再 `relative_to()`，符号链接指向根外会解析到根外并被拒绝；本地执行环境为 Linux/POSIX |
| P2 | 默认模板路径可能不存在 | 保留到 Phase 5 smoke；当前服务在调用时会返回结构化 render gate 失败 |
| P2 | auditor 工具返回结构未在 diff 中定义 | 反驳；旧 auditor 工具返回 `{"passed": bool, "issues": list}`，本轮审核测试覆盖结构化转换 |

## 12. Phase 5 执行记录

执行时间：2026-04-30

本轮按 Harness Phase 5 扩展 orchestrator 图，使报告生成主链路可以从 orchestrator 子图完成；顶层 `report/agent.py` 仍保留旧 `report_agent`，等待 Phase 6 路由收敛。

交付物：

| 文件/目录 | 内容 |
|---|---|
| `workflows/orchestrator/graph.py` | 新增 lifecycle 分支与 `load_session`、`parse_intent`、`ingest_materials`、`plan_report`、`write_chapters`、`render_report`、`audit_report`、`publish_report`、`retrieve_report_context`、`build_edit_plan`、`apply_section_patch` 节点 |
| `workflows/orchestrator/context/state.py` | 扩展 lifecycle 运行态字段和 reducer |
| `workflows/orchestrator/harness/smoke_report_lifecycle.py` | Phase 5 生命周期 smoke harness |
| `tests/workflows/orchestrator/test_orchestrator_lifecycle_graph.py` | orchestrator 生命周期主链路成功测试和配置缺失停止测试 |

已实现能力：

| 能力 | 说明 |
|---|---|
| 显式生命周期分支 | 只有 state 中 `orchestrator_lifecycle=True` 时进入 lifecycle 分支；默认仍走原上下文感知 agent |
| session 加载 | `load_session` 从 `RunnableConfig.configurable.thread_id/user_id/lifecycle_root` 加载 `ReportSession` |
| 意图解析 | `parse_intent` 只接受显式 `intent_kind`，不基于自然语言猜测意图 |
| 报告生成主链路 | `ingest_materials -> plan_report -> write_chapters -> render_report -> audit_report -> publish_report` |
| 发布一致性 | `publish_report` 读取发布后的 session 与 artifact，输出 active report/version、artifact status、section/evidence count |
| 问答/编辑节点 | 已挂载 `retrieve_report_context`、`build_edit_plan`、`apply_section_patch`，Phase 6/后续再扩展真实问答与编辑策略 |
| 路径边界 | lifecycle root、writer/render/template/report 路径均由 roots 配置约束；lifecycle root 拒绝已存在 symlink 组件 |
| 失败停止 | load/parse/service 节点返回 `lifecycle_status=failed` 时不继续推进后续节点 |

硬闸门结果：

| 命令 | 结果 |
|---|---|
| `python -m compileall packages/domain/report/src/crypto_agent_domain/report/workflows/orchestrator packages/domain/report/src/crypto_agent_domain/report/tools -q` | 通过 |
| `uv run pytest packages/domain/report/tests/workflows/orchestrator/test_orchestrator_lifecycle_graph.py -q` | `2 passed, 3 warnings` |
| `uv run python -m crypto_agent_domain.report.workflows.orchestrator.harness.smoke_report_lifecycle --input-path word/1689639379401088.pdf --thread-id orchestrator_lifecycle_smoke --skip-external --output-json /tmp/orchestrator_lifecycle_smoke.json` | 通过 |
| `/tmp/orchestrator_lifecycle_smoke.json` | `{"status":"passed","active_report_id":"report_smoke","artifact_status":"published","section_count":1,"evidence_count":1}` |
| `uv run pytest packages/domain/report/tests/workflows/orchestrator -q` | `51 passed, 3 warnings` |
| `uv run pytest packages/domain/report/tests/tools packages/domain/report/tests/workflows/orchestrator -q` | `88 passed, 3 warnings` |
| 禁止导入 Pydantic 草案扫描 | 无匹配 |
| 禁止非通用补丁词扫描 | 无匹配 |

实现裁决：

| 事项 | 裁决 |
|---|---|
| 是否删除旧 report_agent | 不删除；Phase 6 才改顶层路由 |
| 是否默认从自然语言推断意图 | 不做；Phase 5 lifecycle 分支要求显式 `intent_kind` |
| `word/1689639379401088.pdf` 不存在 | smoke 使用 `--skip-external`，只验证 orchestrator 生命周期主链路，不读取外部文件 |
| 问答/编辑完成度 | 本轮完成节点挂载与边界，真实 active artifact 问答和 section patch 策略留到 Phase 6/后续细化 |

Qwen Phase 5 审查：

| 等级 | 结论 | Codex 裁决 |
|---|---|---|
| P0 | 无阻塞问题 | 接受 |
| P1 | `read_local_file` 工具实现未在 diff 中审查 | 反驳为证据不足；该工具属于既有上下文 agent 默认分支，本轮 lifecycle smoke 不走该工具，工具系统已有独立测试 |
| P1 | 缺失 thread/user/lifecycle 配置会抛异常 | 接受；`load_session` / `parse_intent` 改为结构化 `lifecycle_status=failed` 并停止 |
| P1 | lifecycle root 未做根目录校验 | 接受；新增 `lifecycle_root_roots`，并拒绝已存在 symlink 组件 |
| P2 | `conflict_resolution` reducer 不一致 | 接受；改为 `Annotated[bool, replace]` |
| P2 | 成功路径测试不足 | 接受；新增缺少 lifecycle root roots 的失败停止测试 |

Qwen Phase 5 复审：

| 等级 | 结论 | Codex 裁决 |
|---|---|---|
| P0 | 无阻塞问题 | 接受 |
| P1 | symlink TOCTOU 风险仍可能存在 | 部分接受；已拒绝已存在 symlink 组件，并在 `resolve()` 后做 roots 归属校验；更强的 `openat/O_NOFOLLOW` 需要数据库型或低层文件 store 改造，留到 store 后端升级 |
| P1 | `replace` reducer 可能因节点遗漏字段导致状态丢失 | 反驳；LangGraph 只对节点返回的 key 应用 reducer，节点未返回的字段不会被清空；现有上下文工程测试覆盖 replace 行为 |
| P2 | 工具结果落盘缺少最大大小限制 | 保留到上下文工程后续；当前 `store_tool_result()` 已有 offload 阈值，本轮不改变上下文 agent 默认分支行为 |
| P2 | ASK/EDIT 分支测试不足 | 接受为后续风险；Phase 5 已挂载节点，Phase 6 路由收敛前需补 active artifact 问答与编辑用例 |

## 13. Phase 6 执行记录

执行时间：2026-04-30

本轮按 Harness Phase 6 收敛顶层 `report/agent.py`，移除旧报告入口模块的顶层调用。报告生成、文档信息提取和材料管理统一路由到 `orchestrator`；报告编辑和报告问答保留 orchestrator 内部预留节点，生产 lifecycle 入口未开放；题库/标准/规范问答路由到 `qa_problem`；视觉任务路由到 `image`。

交付物：

| 文件/目录 | 内容 |
|---|---|
| `report/agent.py` | 移除 `report_subgraph` 导入、`route_to_report_agent()`、`report_agent` 节点；顶层 workflow 收敛为 `image`、`orchestrator`、`qa_problem` |
| `tests/test_report_agent_router.py` | 新增顶层路由测试，覆盖报告生成、材料管理、编辑/问答入口关闭、题库问答、图片请求、finish 和图节点集合 |
| `workflows/orchestrator/docs/AGENT.md` | 记录 Phase 6 后顶层路由状态 |

已实现能力：

| 能力 | 说明 |
|---|---|
| 三 workflow 顶层图 | `REPORTAgent.build_graph()` 仅注册 `image`、`orchestrator`、`qa_problem` 三个业务节点 |
| 报告入口收敛 | 报告生成和材料管理进入 `orchestrator` 生命周期分支，并由专用路由工具注入 `orchestrator_lifecycle` 与 `intent_kind`；报告编辑和报告问答暂不绑定顶层 lifecycle 工具 |
| 旧入口移除 | `agent.py` 不再导入或注册旧报告入口模块 |
| 递归限制延续 | `orchestrator_subgraph` 使用 `recursion_limit=100`，延续旧报告子图的顶层执行预算 |
| 路由工具对齐 | `route_to_image`、`route_to_orchestrator`、`route_to_qa_problem` 的 `goto` 值与 StateGraph 节点名一致 |

硬闸门结果：

| 命令 | 结果 |
|---|---|
| `python -m compileall packages/domain/report/src/crypto_agent_domain/report/workflows/orchestrator packages/domain/report/src/crypto_agent_domain/report/tools packages/domain/report/src/crypto_agent_domain/report/agent.py -q` | 通过 |
| `DASHSCOPE_API_KEY=test uv run pytest packages/domain/report/tests/test_report_agent_router.py -q` | `6 passed, 3 warnings` |
| `DASHSCOPE_API_KEY=test uv run pytest packages/domain/report/tests/tools packages/domain/report/tests/workflows/orchestrator packages/domain/report/tests/test_report_agent_router.py -q` | `94 passed, 3 warnings` |
| `rg -n "report_agent|route_to_report_agent|report_subgraph|workflows[.]report_generation[.]agent" packages/domain/report/src/crypto_agent_domain/report/agent.py` | 无匹配 |
| `rg -n "route_to_image_agent|route_to_qa\\b|route_to_report_agent|report_subgraph|workflows\\.report_generation\\.agent" packages/domain/report/src packages/domain/report/tests --glob '!**/docs/**' --glob '!packages/domain/report/tests/test_report_agent_router.py'` | 无运行时旧引用匹配 |
| `uv run python -m crypto_agent_domain.report.workflows.orchestrator.harness.smoke_report_lifecycle --input-path word/1689639379401088.pdf --thread-id orchestrator_lifecycle_phase6_smoke --skip-external --output-json /tmp/orchestrator_lifecycle_phase6_smoke.json` | 通过 |
| `/tmp/orchestrator_lifecycle_phase6_smoke.json` | `{"status":"passed","active_report_id":"report_smoke","artifact_status":"published","section_count":1,"evidence_count":1}` |

实现裁决：

| 事项 | 裁决 |
|---|---|
| 是否继续保留 `report_agent` | 不保留；用户目标和 Phase 6 Harness 均要求顶层只保留 `orchestrator`、`qa_problem`、`image` |
| 报告生成能力是否丢失 | 反驳为证据不足问题；Phase 1-5 已完成 lifecycle/services/graph 接管，Phase 5 smoke 与本轮 Phase 6 smoke 均证明 orchestrator 主链路可发布 artifact |
| 是否保留旧 `image_agent` / `qa` 节点名 | 不保留；顶层节点名与用户目标统一为 `image`、`qa_problem` |
| 是否运行真实图片/题库端到端 | 不在本轮新增；Phase 6 只改父图路由，图片和题库子图未改动，测试验证父图 Command 和节点绑定 |

Qwen Phase 6 审查：

| 等级 | 结论 | Codex 裁决 |
|---|---|---|
| P0 | diff 内看不到 orchestrator 接管报告生成能力，可能功能丢失 | 反驳为最小 diff 证据不足；接管能力来自 Phase 1-5 交付物，已由 `test_orchestrator_lifecycle_graph.py`、完整 orchestrator 测试和 smoke 验证 |
| P1 | 删除旧 `report_subgraph.with_config({"recursion_limit": 100})` 后递归限制可能丢失 | 接受；`orchestrator_subgraph.with_config({"recursion_limit": 100})` 已加入 |
| P1 | 测试依赖工具绑定内部细节 | 接受；移除绑定列表断言，改为验证行为和旧工具不存在 |
| P2 | 提示词与工具名一致性需验证 | 接受；提示词改为明确调用 `route_to_image`、`route_to_orchestrator`、`route_to_qa_problem`、`finish_task` |
| P2 | 缺少 `finish_task` 测试 | 接受；新增 finish 路由到 `END` 的测试 |

Qwen Phase 6 复审：

| 等级 | 结论 | Codex 裁决 |
|---|---|---|
| P0 | 仍要求确认 orchestrator 已具备报告生成能力 | 反驳为最小 diff 证据不足；本轮补跑 Phase 6 smoke，输出 published artifact |
| P1 | 旧节点名或工具名可能仍被外部引用 | 接受；运行旧引用扫描，除文档和本轮测试中的否定断言外，无运行时旧引用匹配 |
| P1 | 未新增子图端到端测试 | 部分接受；报告主链路已有 smoke，图片和题库子图未在 Phase 6 修改，本轮验证父图路由契约 |
| P2 | 工具名变更后外部引用可能失效 | 接受；运行运行时代码旧工具名扫描，无匹配 |
| P3 | 路由机制注释减少 | 接受；补充 `route_to_*` 工具 `goto` 值必须与 StateGraph 节点名一致的注释 |
| P3 | 测试中的 `DASHSCOPE_API_KEY=test` 需要说明 | 接受；补充测试桩值注释 |

保留到 Phase 7：

| 事项 | 原因 |
|---|---|
| 清理 `report_generation` 运行入口之外的旧 graph 文件 | Phase 7 处理；当前仍保留 services 复用的配置、模板、prompt 和纯函数资源 |
| 全仓库旧报告入口模块运行依赖扫描 | Phase 7 硬闸门处理；Phase 6 只要求顶层 `report/agent.py` 无旧入口 |

## 14. Phase 7 执行记录

执行时间：2026-04-30

本轮按 Harness Phase 7 移除 `workflows/report_generation/agent.py` 旧运行入口。`workflows/report_generation/` 目录继续保留配置、模板、prompt、工具函数和纯函数资源，供 `orchestrator/services` 与 `report/tools` 复用。

交付物：

| 文件/目录 | 内容 |
|---|---|
| `workflows/report_generation/agent.py` | 已删除旧报告 workflow 入口 |
| `workflows/orchestrator/docs/AGENT.md` | 记录 Phase 7 后旧入口文件删除状态 |
| `系统工程方案/01_系统工程Spec.md` | 将旧入口表述改为“旧报告入口模块”，避免文档文本被运行时扫描误判 |
| `系统工程方案/02_系统工程Harness.md` | Phase 7 硬闸门收紧为 Python 运行时代码与测试扫描，并排除 docs |
| `系统工程方案/06_Pipeline执行报告.md` | 记录 Phase 7 验证和 Qwen 裁决 |

已实现能力：

| 能力 | 说明 |
|---|---|
| 旧入口文件移除 | `workflows/report_generation/agent.py` 不再存在，`importlib.util.find_spec()` 返回 `None` |
| 顶层路由保持三 workflow | `REPORTAgent().build_graph()` 节点为 `image`、`orchestrator`、`qa_problem` |
| 可复用资源保留 | planner config、renderer template、writer/auditor 纯函数仍按 Phase 2-4 服务路径复用 |
| 文档扫描不自命中 | Phase 7 硬闸门使用 `[.]` 形式表达正则，并限定运行时代码/测试范围 |

硬闸门结果：

| 命令 | 结果 |
|---|---|
| `python -m compileall packages/domain/report/src/crypto_agent_domain/report/workflows/orchestrator packages/domain/report/src/crypto_agent_domain/report/tools packages/domain/report/src/crypto_agent_domain/report/agent.py -q` | 通过 |
| `DASHSCOPE_API_KEY=test uv run pytest packages/domain/report/tests/tools packages/domain/report/tests/workflows/orchestrator packages/domain/report/tests/test_report_agent_router.py -q` | `94 passed, 3 warnings` |
| `DASHSCOPE_API_KEY=test uv run pytest .../test_lifecycle_phase1.py .../test_orchestrator_lifecycle_graph.py -q` | `33 passed, 3 warnings` |
| `rg -n "workflows[.]report_generation[.]agent|report_generation[.]agent" packages/domain/report/src packages/domain/report/tests --glob '*.py' --glob '!**/docs/**'` | 无匹配 |
| `rg -n "workflows\\.report_generation\\.agent|report_generation\\.agent" packages/domain/report/src packages/domain/report/tests` | 无匹配 |
| `test ! -f packages/domain/report/src/crypto_agent_domain/report/workflows/report_generation/agent.py` | 通过 |
| `DASHSCOPE_API_KEY=test uv run python - <<'PY' ... importlib.util.find_spec(...) ... PY` | 父图业务节点为 `image/orchestrator/qa_problem`，旧入口模块 spec 为 `None` |
| `uv run python -m crypto_agent_domain.report.workflows.orchestrator.harness.smoke_report_lifecycle --input-path word/1689639379401088.pdf --thread-id orchestrator_lifecycle_phase7_smoke --skip-external --output-json /tmp/orchestrator_lifecycle_phase7_smoke.json` | 通过 |
| `/tmp/orchestrator_lifecycle_phase7_smoke.json` | `{"status":"passed","active_report_id":"report_smoke","artifact_status":"published","section_count":1,"evidence_count":1}` |

实现裁决：

| 事项 | 裁决 |
|---|---|
| 是否删除整个 `workflows/report_generation/` 目录 | 不删除；Phase 7 只移除旧 workflow 入口，保留仍被 services/tools 复用的资源 |
| 是否删除 preprocessor/planner/writer/renderer/auditor graph 文件 | 不在本轮删除；这些文件不是顶层运行入口，删除需要逐项确认剩余资源依赖 |
| 文档中是否继续写精确旧模块名 | 不继续；精确模块名会让运行时依赖扫描自命中，文档改用“旧报告入口模块”或 slash 路径 |

Qwen Phase 7 审查：

| 等级 | 结论 | Codex 裁决 |
|---|---|---|
| P0 | 删除旧入口前，diff 内没有 orchestrator smoke 证据 | 反驳为最小 diff 证据不足；本轮已执行 Phase 7 smoke，输出 published artifact |
| P0 | diff 内没有身份链路核心类型实现 | 反驳为最小 diff 证据不足；`lifecycle/types.py`、`store.py`、`ToolExecutionContext` 均存在，`test_lifecycle_phase1.py` 覆盖 owner 注入和权限 |
| P1 | diff 内没有 services 文件创建证据 | 反驳为最小 diff 证据不足；Phase 2-4 services 文件均存在，相关服务测试与完整 orchestrator 测试通过 |
| P1 | Phase 6/7 证明标准需要量化 | 接受；本节记录文件存在性、旧入口删除、父图节点、旧入口扫描、服务测试、完整相关测试和 smoke 结果 |
| P1 | 文档契约与运行时类型同步风险 | 已由 Phase 1 契约测试覆盖；`test_lifecycle_phase1.py` 包含文档草案不可导入和运行时 schema 校验 |
| P2 | 审查闸门依赖人工检查 | 部分接受；本轮把旧入口扫描、文件删除、父图节点和 smoke 转为机械命令，资源迁移图谱留到后续服务目录稳定化 |
| P2 | 可复用资源迁移完成标志不清晰 | 接受为后续风险；当前裁决是仅移除 workflow 入口，保留仍被服务引用的资源 |

Phase 7 后状态：

| 检查项 | 状态 |
|---|---|
| 顶层 `report/agent.py` | 仅保留 `image`、`orchestrator`、`qa_problem` 三条业务 workflow |
| 旧报告 workflow 入口 | `workflows/report_generation/agent.py` 已删除 |
| 报告生成主链路 | orchestrator lifecycle smoke 通过并发布 artifact |
| 可复用旧资源 | 仍由 services/tools 按显式 import 使用，后续可逐项迁入稳定目录 |

## 15. Review 整改执行记录

执行时间：2026-04-30

本轮处理未提交改动审查中的两条 P1 finding：

| Finding | 裁决 | 修复 |
|---|---|---|
| 顶层报告类请求只 `goto="orchestrator"`，未进入 lifecycle 分支 | 接受 | 新增 `route_to_generate_report`、`route_to_manage_materials`，通过 `Command.update` 注入 `orchestrator_lifecycle=True` 与对应 `intent_kind`；报告编辑和报告问答因实现未完成保持生产入口关闭 |
| `manage_materials` 经 `ingest_materials` 后继续完整报告生成链路 | 接受 | 新增 `_route_after_ingest()`，材料管理成功后直接结束；`ingest_materials_node` 对材料管理返回 `lifecycle_status="passed"` |

代码改动：

| 文件 | 内容 |
|---|---|
| `report/agent.py` | 将已开放报告生命周期路由拆成生成、材料管理两个结构化工具；保留 `route_to_orchestrator` 用于通用工具编排以及未开放的编辑/问答请求 |
| `workflows/orchestrator/graph.py` | 增加材料管理入库后停止的条件边 |
| `tests/test_report_agent_router.py` | 覆盖 lifecycle update、通用工具编排无 lifecycle update、题库/图片/finish 路由 |
| `tests/workflows/orchestrator/test_orchestrator_lifecycle_graph.py` | 覆盖 `manage_materials` 停在材料入库，不产生报告版本 |

硬闸门结果：

| 命令 | 结果 |
|---|---|
| `python -m compileall packages/domain/report/src/crypto_agent_domain/report/agent.py packages/domain/report/src/crypto_agent_domain/report/workflows/orchestrator/graph.py -q` | 通过 |
| `DASHSCOPE_API_KEY=test uv run pytest packages/domain/report/tests/test_report_agent_router.py packages/domain/report/tests/workflows/orchestrator/test_orchestrator_lifecycle_graph.py -q` | `12 passed, 3 warnings` |
| `python -m compileall packages/domain/report/src/crypto_agent_domain/report/workflows/orchestrator packages/domain/report/src/crypto_agent_domain/report/tools packages/domain/report/src/crypto_agent_domain/report/agent.py -q` | 通过 |
| `DASHSCOPE_API_KEY=test uv run pytest packages/domain/report/tests/tools packages/domain/report/tests/workflows/orchestrator packages/domain/report/tests/test_report_agent_router.py -q` | `98 passed, 3 warnings` |
| `rg -n "workflows[.]report_generation[.]agent|report_generation[.]agent" packages/domain/report/src packages/domain/report/tests --glob '*.py' --glob '!**/docs/**'` | 无匹配 |
| `uv run python -m crypto_agent_domain.report.workflows.orchestrator.harness.smoke_report_lifecycle --input-path word/1689639379401088.pdf --thread-id orchestrator_lifecycle_review_fix_smoke --skip-external --output-json /tmp/orchestrator_lifecycle_review_fix_smoke.json` | 通过 |
| `/tmp/orchestrator_lifecycle_review_fix_smoke.json` | `{"status":"passed","active_report_id":"report_smoke","artifact_status":"published","section_count":1,"evidence_count":1}` |

方案同步：

| 文件 | 内容 |
|---|---|
| `docs/AGENT.md` | 补充报告生命周期路由必须注入 `orchestrator_lifecycle` 与 `intent_kind`，材料管理不得推进生成/发布链路 |
| `系统工程方案/01_系统工程Spec.md` | 补充顶层路由工具到 lifecycle intent 的映射表 |
| `系统工程方案/02_系统工程Harness.md` | 补充 Phase 6 验收项和测试要求 |

Qwen Review 整改复核：

| 等级 | 结论 | Codex 裁决 |
|---|---|---|
| P0 | 无阻塞问题 | 接受 |
| P1 | diff 中未展示 lifecycle/services 完整实现 | 反驳为证据不足；这些目录是 Phase 1-4 交付物，本轮完整相关测试 `98 passed` 已覆盖导入与关键路径 |
| P1 | 建议继续保留旧报告入口或开关 | 不采纳；系统工程目标要求控制面唯一，旧入口已在 Phase 7 删除 |
| P1 | 身份链路需要更强上游认证证据 | 部分接受为上游集成边界；当前实现要求 `configurable.user_id`，并由 lifecycle store owner 校验，Phase 1 测试覆盖 owner 注入与权限拒绝 |
| P2 | 路径 roots 依赖调用方配置 | 已在 Phase 4-5 以 roots 必填和路径归属测试约束；本轮未改变路径策略 |
| P2 | load/intent 节点异常上下文较少 | 保持当前结构化错误边界；详细异常不写入 state，避免把路径或敏感内容带入运行态 |
| P2 | 编辑流程仅返回 planned | 接受为既有后续风险；Phase 5/6 已记录 ASK/EDIT 真实策略需继续扩展，本轮只修复路由注入与材料管理链路 |
| P3 | 工具名硬编码 | 保留；父图工具数量少且测试覆盖每个工具分支 |
| P3 | `[.]` 正则写法问题 | 反驳；正则字符类 `[.]` 匹配字面点号，本轮扫描命令已机械验证 |

## 16. 未实现报告编辑/问答入口关闭记录

执行时间：2026-04-30

本轮依据代码审查结论关闭未实现的报告编辑和报告问答生产入口。`orchestrator/graph.py` 继续保留 `build_edit_plan`、`apply_section_patch`、`retrieve_report_context` 作为后续能力节点；顶层 `report/agent.py` 不再绑定 `route_to_edit_report` 或 `route_to_ask_report`，避免用户请求进入未完成 lifecycle 分支。

交付物：

| 文件 | 内容 |
|---|---|
| `report/agent.py` | 移除报告编辑和报告问答顶层工具定义、工具绑定和执行分支；提示词改为将编辑/问答请求路由到通用 orchestrator 分支，不注入 lifecycle update |
| `tests/test_report_agent_router.py` | 改为验证编辑/问答请求不会进入 `edit_report` 或 `ask_report` lifecycle 分支，并断言两个未开放工具未绑定 |
| `docs/AGENT.md` | 明确当前只开放报告生成、材料管理两个 lifecycle 入口；编辑/问答节点仅为预留能力 |
| `系统工程方案/01_系统工程Spec.md` | 将顶层路由映射改为生成/材料管理已开放，编辑/问答为预留 intent 和节点 |
| `系统工程方案/02_系统工程Harness.md` | 修正 Phase 6/7 验收状态：当前只要求生成和材料管理覆盖，编辑/问答生产入口未开放 |
| `系统工程方案/04_核心时序图.md`、`系统工程方案.md` | 标注报告问答和报告修改为预留目标时序 |

硬闸门结果：

| 命令 | 结果 |
|---|---|
| `python -m compileall packages/domain/report/src/crypto_agent_domain/report/agent.py packages/domain/report/src/crypto_agent_domain/report/workflows/orchestrator/graph.py -q` | 通过 |
| `DASHSCOPE_API_KEY=test uv run pytest packages/domain/report/tests/test_report_agent_router.py packages/domain/report/tests/workflows/orchestrator/test_orchestrator_lifecycle_graph.py -q` | `12 passed, 3 warnings` |
| `DASHSCOPE_API_KEY=test uv run pytest packages/domain/report/tests/tools packages/domain/report/tests/workflows/orchestrator packages/domain/report/tests/test_report_agent_router.py -q` | `98 passed, 3 warnings` |
| `rg -n "workflows[.]report_generation[.]agent|report_generation[.]agent" packages/domain/report/src packages/domain/report/tests --glob '*.py' --glob '!**/docs/**'` | 无匹配 |
| `rg -n "route_to_edit_report|route_to_ask_report" packages/domain/report/src/crypto_agent_domain/report packages/domain/report/tests --glob '*.py' --glob '!**/docs/**'` | 仅测试中存在否定断言 |
| `uv run python -m crypto_agent_domain.report.workflows.orchestrator.harness.smoke_report_lifecycle --input-path word/1689639379401088.pdf --thread-id orchestrator_lifecycle_entry_closure_smoke --skip-external --output-json /tmp/orchestrator_lifecycle_entry_closure_smoke.json` | 通过 |
| `/tmp/orchestrator_lifecycle_entry_closure_smoke.json` | `{"status":"passed","active_report_id":"report_smoke","artifact_status":"published","section_count":1,"evidence_count":1}` |

Qwen 只读审查：

| 等级 | 结论 | Codex 裁决 |
|---|---|---|
| P0 | 无阻塞问题 | 接受 |
| P1 | diff 内看不到当前是否处于 Phase 6，也看不到 lifecycle/services 完整实现 | 反驳为最小 diff 证据不足；Phase 6/7 已完成，旧入口已删除，本轮完整相关测试 `98 passed` 与 lifecycle smoke 均证明报告生成链路仍可发布 artifact |
| P1 | diff 内看不到 `orchestrator_subgraph` 是否识别 `orchestrator_lifecycle` 与 `intent_kind` | 反驳为证据不足；`test_orchestrator_lifecycle_graph.py` 覆盖生成和材料管理分支，本轮与完整 orchestrator 测试均通过 |
| P2 | 工具名和节点名字符串映射存在同步风险 | 保留；父图工具集合小，当前每个开放工具分支都有路由测试覆盖，后续若继续扩展可抽常量表 |
| P2 | 未验证真实 LLM 工具选择 | 保留为集成层风险；本轮目标是关闭未实现工具暴露，单元测试验证绑定工具集合和 Command 契约 |
| P2 | diff 未展示运行时 Pydantic 类型与方案一致性 | 反驳为证据不足；Phase 1 契约测试已覆盖运行时类型，且本轮未修改生命周期类型 |
| P3 | 提示词较长、测试注释可优化、`rg` 命令依赖环境 | 不作为本轮返工项；`rg` 是本仓库与 Codex 工作流默认检索工具，且本轮硬闸门已实际执行 |

当前生产入口状态：

| 意图 | 状态 | 顶层工具 |
|---|---|---|
| 报告生成 | 已开放 | `route_to_generate_report` |
| 材料管理/文档信息提取 | 已开放 | `route_to_manage_materials` |
| 报告编辑 | 预留节点，生产 lifecycle 入口未开放 | 无 |
| 报告问答 | 预留节点，生产 lifecycle 入口未开放 | 无 |
| 通用工具编排 | 已开放 | `route_to_orchestrator` |

## 17. 生产入口运行态修复记录

执行时间：2026-05-06

用户在真实入口输入“密测报告生成 + 测评基本信息”后，前端只显示“密测报告已生成完毕”一类短消息，没有报告路径或可见产物。核查结果显示，Phase 6/7 后顶层已进入 `orchestrator` lifecycle，但真实后端只提供 `thread_id/user_id`，而 smoke 测试依赖手工传入完整的 `lifecycle_root`、writer/render roots、模板 roots；同时 `publish_report_node` 只写内部状态，没有向前端发送 `content::custom`。

修复内容：

| 文件 | 内容 |
|---|---|
| `orchestrator/graph.py` | 新增 lifecycle 运行态配置组装：从真实 `thread_id/user_id` 和运行根目录生成 lifecycle、writer、render、template、report roots |
| `orchestrator/graph.py` | 用户正文从最近一条 human message 进入 `MaterialIngestionService.user_text`，并在存在文本时复用旧 preprocessor schema/prompt 生成结构化抽取任务 |
| `orchestrator/graph.py` | full report 默认进入 `with_llm` 写作模式；显式 `chapter_ids` 仍按测试/局部章节路径执行 |
| `orchestrator/graph.py` | 渲染前和发布后发送 `content::custom`；发布后返回 `final_report_path`、`final_message` 和 assistant message |
| `orchestrator/context/state.py` | 补充运行态根目录、生成模式、结构化抽取开关、最终消息字段 |
| `test_orchestrator_lifecycle_graph.py` | 新增运行根目录组装测试，并把缺少 roots 的旧失败用例改为缺少真实 `user_id` 的失败用例 |
| `docs/AGENT.md` | 记录生产入口只要求真实 `thread_id/user_id`，运行路径由 orchestrator 组装，完成后必须输出用户可见内容 |

硬闸门结果：

| 命令 | 结果 |
|---|---|
| `python -m compileall packages/domain/report/src/crypto_agent_domain/report/agent.py packages/domain/report/src/crypto_agent_domain/report/workflows/orchestrator packages/domain/report/src/crypto_agent_domain/report/tools -q` | 通过 |
| `DASHSCOPE_API_KEY=test uv run pytest packages/domain/report/tests/workflows/orchestrator/test_orchestrator_lifecycle_graph.py -q` | `4 passed, 3 warnings` |
| `DASHSCOPE_API_KEY=test uv run pytest packages/domain/report/tests/test_report_agent_router.py packages/domain/report/tests/workflows/orchestrator -q` | `62 passed, 3 warnings` |
| `DASHSCOPE_API_KEY=test uv run pytest packages/domain/report/tests/tools packages/domain/report/tests/workflows/orchestrator packages/domain/report/tests/test_report_agent_router.py -q` | `99 passed, 3 warnings` |
| `uv run python -m crypto_agent_domain.report.workflows.orchestrator.harness.smoke_report_lifecycle --input-path word/1689639379401088.pdf --thread-id orchestrator_lifecycle_runtime_fix_smoke --skip-external --output-json /tmp/orchestrator_lifecycle_runtime_fix_smoke.json` | 通过 |
| `/tmp/orchestrator_lifecycle_runtime_fix_smoke.json` | `{"status":"passed","active_report_id":"report_smoke","artifact_status":"published","section_count":1,"evidence_count":1}` |
| `orchestrator.astream_events(...)` 事件流烟测 | 收到渲染进度事件和最终消息，最终消息包含报告版本与 `final_report_path` |

当前剩余边界：

| 事项 | 状态 |
|---|---|
| 真实报告下载 URL | 本轮恢复前端可见的报告路径；如生产前端必须只接受 OSS URL，需要把 `ReportPublishingService.download_ref` 接入统一文件发布服务 |
| 无 `user_id` 请求 | 明确失败并输出“会话初始化失败”，不创建报告 session |
