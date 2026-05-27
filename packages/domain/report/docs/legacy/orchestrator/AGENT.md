# Orchestrator Coding Guide

本文档约束 `report/workflows/orchestrator` 及其协作目录的编码过程。当前系统工程目标是：逐步舍弃 `workflows/report_generation` 独立 workflow，把其中可复用能力重新设计并整合到 `orchestrator`，最终 `report/agent.py` 只保留 `orchestrator`、`qa_problem`、`image` 三条 workflow。

## 1. 工作边界

主要编码路径：

- `packages/domain/report/src/crypto_agent_domain/report/workflows/orchestrator/`
- `packages/domain/report/src/crypto_agent_domain/report/workflows/orchestrator/context/`
- `packages/domain/report/src/crypto_agent_domain/report/workflows/orchestrator/lifecycle/`
- `packages/domain/report/src/crypto_agent_domain/report/workflows/orchestrator/services/`
- `packages/domain/report/src/crypto_agent_domain/report/tools/`

工具系统相关能力优先落在 `report/tools/`，因为它是 report 域内可复用能力层；`orchestrator/` 只保留编排、上下文注入、工具适配和 agent/graph 接入逻辑。

`workflows/report_generation/` 是迁移来源目录，不是最终运行入口。迁移期间可以读取和抽取其中的 prompt、schema、纯函数、模板和工具调用方式；新增报告生命周期能力必须落在 `orchestrator` 或 `report/tools`，不得新增对旧报告入口模块的运行依赖。

## 2. 总体原则

- 禁止用非通用过渡逻辑或结果改写掩盖设计问题；必须实现能解释清楚的通用算法或明确接口。
- `Orchestrator` 不直接依赖具体工具类，最终只面向 `ToolRegistry`、`ToolExecutor`、`ToolAdapter` 或 `ToolSystemAssembler`。
- 工具实现必须是类式对象，函数式 `ToolDef + build_tool(...)` 只能作为迁移期兼容出口，不作为新增工具的实现范式。
- workflow 节点保持薄层，只负责路由、状态合并和阶段推进；可复用 I/O、解析、计算、session 读写必须进入工具类。
- 大字段状态使用显式 replace 语义，不把工具原始结果、章节产物、文件全文塞入 LangGraph 消息历史。
- 结构化数据必须通过 Pydantic 或明确 TypedDict 建模，不用脆弱字符串拼接传递跨模块契约。
- 顶层 `report/agent.py` 的最终业务节点只能是 `orchestrator`、`qa_problem`、`image`；当前生产入口只开放报告生成和材料管理两个 lifecycle 意图，报告修改和报告问答仅保留 orchestrator 内部契约与节点。
- `report_generation` 中可复用内容必须拆成 service、tool 或纯函数后再接入，不允许把旧 graph 控制流原样复制到 orchestrator。

## 3. 方案目录职责

`上下文工程方案/`：

- `01_上下文工程Spec.md` 定义上下文膨胀、状态覆写、目录快照一致性的目标和验收。
- `02_上下文工程Harness.md` 定义实现文件、执行流、阶段优先级和上下文构建测试。
- 后续改动必须同步维护 spec/harness 中的字段名、路径名和验收条件。

`工具系统方案/`：

- `01_工具系统Spec.md` 定义工具系统的目标、契约、边界、阶段验收和代码审查标准。
- `02_工具系统Harness.md` 定义目录落点、文件级实现顺序、测试矩阵、迁移检查清单。
- `工具系统开发方案.md`、`核心类图.md`、`核心时序图.md`、`工具系统Pydantic接口定义.py` 是设计依据；若实现偏离这些文件，必须先更新 spec/harness 再编码。

`系统工程方案/`：

- `01_系统工程Spec.md` 定义最终三 workflow 目标、`report_generation` 迁移边界和成功判定。
- `02_系统工程Harness.md` 定义从生命周期核心到顶层路由收敛的阶段计划和硬闸门。
- `03_核心类图.md`、`04_核心时序图.md` 是 orchestrator 接管报告生命周期的结构依据。
- `05_Pydantic接口定义.py` 是后续实现生命周期模型、服务结果、报告版本和操作记录的接口草案。
- `06_Pipeline执行报告.md` 记录任务发现、裁决、验证和剩余风险。

`05_Pydantic接口定义.py` 位于 docs 下，仅作为方案契约草案；业务代码不得直接导入该文件。Phase 1 实现时，运行时类型应落在 `workflows/orchestrator/lifecycle/types.py`，并用契约测试保证字段和语义与方案一致。

系统工程 Phase 1-5 期间，新增 lifecycle/services 只能由测试、harness smoke 和人工验证命令调用，不能接入生产路由。顶层 `report/agent.py` 的报告入口收敛只能在 Phase 6 执行，并且必须先证明 orchestrator 已覆盖报告生成、问答和修改关键路径。

截至系统工程 Phase 6，顶层 `report/agent.py` 已收敛为 `image`、`orchestrator`、`qa_problem` 三条 workflow；报告生成和材料管理通过 `Command.update` 注入 `orchestrator_lifecycle=True` 和明确 `intent_kind` 后进入生命周期分支，通用工具编排进入无 lifecycle update 的上下文感知分支。报告编辑和报告问答的 `build_edit_plan`、`apply_section_patch`、`retrieve_report_context` 节点为后续能力预留，生产入口暂未绑定 `route_to_edit_report` 或 `route_to_ask_report`。

材料管理意图只允许执行材料解析、证据入库、结构化快照和 session 更新；`intent_kind="manage_materials"` 不得继续推进规划、写作、渲染、审核或发布链路。

截至系统工程 Phase 7，`workflows/report_generation/agent.py` 已删除；`workflows/report_generation/` 仅保留被 services/tools 复用的配置、模板、prompt、工具函数和纯函数资源。

Phase 1 身份链路必须从 `RunnableConfig.configurable["user_id"]` 进入 `ToolExecutionContext.user_id`，再进入 `ReportSession.owner_user_id`。没有真实 `user_id` 时不得执行 lifecycle 写操作或发布操作。

生产入口的 lifecycle 调用只要求后端提供真实 `thread_id` 和 `user_id`；`orchestrator/graph.py` 负责从运行根目录组装 `lifecycle_root`、writer 输出目录、render 输出目录、模板 roots 和报告 roots。生成链路完成后必须通过 `content::custom` 输出报告版本和文件路径，不能只写内部 state。

## 4. 上下文工程与工具系统的接口边界

上下文工程负责：

- `ReportState` 的 replace 字段定义。
- `build_snapshot()`、`refresh_snapshot()`、`build_ctx_buffer()`。
- `ctx_artifacts` 的工具调用结果缓存摘要。

工具系统负责：

- `ToolExecutionContext`、`ContextProvider`、`ToolSessionStore`。
- `BaseTool`、`ToolRegistry`、`ToolExecutor`。
- `FileReadTool`、`ImageAgentTool` 以及 preprocessor/writer 可复用工具。

集成约定：

- `DefaultOrchestratorContextProvider.build_context()` 调用上下文工程的 `build_ctx_buffer()`。
- 构建结果写入 `ToolExecutionContext.context_snapshot["ctx_buffer"]`。
- `ctx_artifacts` 是工具调用结果缓存；`WriterArtifactStoreTool` 管理 writer 章节中间产物。两者字段名、路径前缀、生命周期不得混用。

## 5. 编码顺序

1. 先实现核心契约：`ToolExecutionContext`、`BaseTool`、`ToolRegistry`、`ToolExecutor`、`ContextProvider`、`ToolSessionStore`。
2. 再迁移已有显式工具：`FileReadTool`、`ImageAgentTool`，保持旧导出可用。
3. 接入 orchestrator adapter，让 `orchestrator/tools.py` 只做框架适配，不再手写工具业务逻辑。
4. 抽取 preprocessor 工具：附件解析、文档向量化、结构化抽取、在线信息同步、章节映射。
5. 抽取 writer 工具：章节产物读写、依赖上下文、图片 session 读取、分值汇总。
6. 最后统一图片 session/runtime/client，使图片链路只通过 `ToolSessionStore` 读写。

系统工程迁移顺序：

1. 新增 `orchestrator/lifecycle/`，实现 `ReportSession`、`ReportArtifact`、`EvidenceItem`、`ReportOperation`、`UserIntent` 和 `ReportLifecycleStore`。
2. 新增 `orchestrator/services/material_ingestion.py`，接管 `preprocessor` 中的材料解析、文件向量化、结构化抽取和章节映射。
3. 新增 `orchestrator/services/report_planning.py`，接管 `planner` 中的计划加载和章节 schema 校验。
4. 新增 `orchestrator/services/chapter_writing.py`，接管 `writer` 的章节批次、章节生成、确定性章节计算和 writer artifact 写入。
5. 新增 `orchestrator/services/report_rendering.py`、`report_auditing.py`、`report_publishing.py`，接管渲染、审核和发布。
6. 扩展 `orchestrator/graph.py`，使生成报告、材料管理从 orchestrator 生命周期入口完成；报告修改和报告问答先保留结构化 intent、计划/检索节点与测试边界，待局部改写、回答生成、重审和发布能力完成后再开放生产入口。
7. 在 orchestrator smoke 覆盖旧报告生成关键路径后，修改 `report/agent.py`，移除 `report_agent` 节点和 `route_to_report_agent()`。
8. 清理 `report_generation` 的运行入口依赖；保留仍被 services 使用的配置、模板、prompt 或纯函数，直到它们迁入稳定目录。

## 6. 审查闸门

每个阶段提交前必须检查：

- 新工具是否继承统一 `BaseTool`，并声明 `name`、`description`、`input_model`、`output_model`、安全语义。
- 工具调用是否经过 `ToolExecutor`，workflow 是否没有绕过 executor 直接调用工具实现。
- `ToolResult.data` 是否保持结构化；文本裁剪只发生在格式化输出层。
- session 是否只通过 `ToolSessionStore` 访问，禁止各模块自行拼 session 文件路径。
- 路径访问是否经过 `allowed_roots` 校验。
- 对 LLM 暴露的工具是否只来自 registry 的 public exposure。
- 是否新增了针对核心契约、已有工具迁移、orchestrator 适配和 session 协议的测试或 harness 验证记录。
- 是否新增了对旧报告入口模块的运行依赖；新增则不通过。
- 是否仍让 `report/agent.py` 同时暴露 `report_agent` 和 `orchestrator` 两条报告入口；最终路由收敛阶段必须清除。
- 是否为报告生成产出 `ReportArtifact`、章节索引、证据索引、操作记录和 active version。
- 是否仍未把未完成的报告问答或报告修改工具绑定到顶层 router。
- 后续开放报告问答前，是否强制使用 active version 的章节和证据并生成 assistant response。
- 后续开放报告修改前，是否生成新 version，而不是覆盖旧版本。

## 7. 禁止事项

- 禁止在工具类中写入 `@tool`、`InjectedState`、`RunnableConfig` 等框架耦合逻辑；这些只属于 adapter。
- 禁止在工具内部编排完整 report 主流程。
- 禁止在最终状态保留 `report_agent` 顶层入口。
- 禁止让 `orchestrator` 通过调用旧报告入口模块完成报告生成。
- 禁止把 `report_generation` 的 graph 控制流复制到 orchestrator 后维持两套控制面。
- 禁止使用默认 thread/user 占位值通过校验。
- 禁止把工具异常吞掉后返回看似成功的业务结果。
- 禁止为了通过单个样例写文件名、章节号、字段名的特殊规则；必须抽象成配置或稳定算法。
- 禁止把大 JSON、docx 全文、图片 session 全量内容注入 prompt；只能注入摘要和可追溯引用。

## 8. 推荐验证命令

按改动范围选择运行：

```bash
uv run pytest packages/domain/report/tests -q
uv run pytest packages/domain/report/tests -q -k tool
uv run pytest packages/domain/report/tests -q -k orchestrator
python -m compileall packages/domain/report/src/crypto_agent_domain/report/tools packages/domain/report/src/crypto_agent_domain/report/workflows/orchestrator
```

若当前仓库尚未覆盖对应测试，必须在 harness 文档中记录人工验证项、缺失测试和后续补齐位置。

触及系统工程迁移时增加：

```bash
python -m py_compile packages/domain/report/src/crypto_agent_domain/report/workflows/orchestrator/docs/系统工程方案/05_Pydantic接口定义.py
rg -n "report_agent|route_to_report_agent|report_subgraph|workflows[.]report_generation[.]agent" packages/domain/report/src/crypto_agent_domain/report/agent.py
```

在最终路由收敛阶段，第二条命令必须无匹配。
