# Orchestrator Coding Guide

本文档约束 `report/workflows/orchestrator` 及其协作目录的编码过程，用于上下文工程方案与工具系统方案并行开发时保持边界清晰、审查可落地。

## 1. 工作边界

主要编码路径：

- `packages/domain/report/src/crypto_agent_domain/report/workflows/orchestrator/`
- `packages/domain/report/src/crypto_agent_domain/report/workflows/orchestrator/context/`
- `packages/domain/report/src/crypto_agent_domain/report/tools/`

工具系统相关能力优先落在 `report/tools/`，因为它是 report 域内可复用能力层；`orchestrator/` 只保留编排、上下文注入、工具适配和 agent/graph 接入逻辑。

## 2. 总体原则

- 禁止用非通用过渡逻辑或结果改写掩盖设计问题；必须实现能解释清楚的通用算法或明确接口。
- `Orchestrator` 不直接依赖具体工具类，最终只面向 `ToolRegistry`、`ToolExecutor`、`ToolAdapter` 或 `ToolSystemAssembler`。
- 工具实现必须是类式对象，函数式 `ToolDef + build_tool(...)` 只能作为迁移期兼容出口，不作为新增工具的实现范式。
- workflow 节点保持薄层，只负责路由、状态合并和阶段推进；可复用 I/O、解析、计算、session 读写必须进入工具类。
- 大字段状态使用显式 replace 语义，不把工具原始结果、章节产物、文件全文塞入 LangGraph 消息历史。
- 结构化数据必须通过 Pydantic 或明确 TypedDict 建模，不用脆弱字符串拼接传递跨模块契约。

## 3. 方案目录职责

`上下文工程方案/`：

- `01_上下文工程Spec.md` 定义上下文膨胀、状态覆写、目录快照一致性的目标和验收。
- `02_上下文工程Harness.md` 定义实现文件、执行流、阶段优先级和上下文构建测试。
- 后续改动必须同步维护 spec/harness 中的字段名、路径名和验收条件。

`工具系统方案/`：

- `01_工具系统Spec.md` 定义工具系统的目标、契约、边界、阶段验收和代码审查标准。
- `02_工具系统Harness.md` 定义目录落点、文件级实现顺序、测试矩阵、迁移检查清单。
- `工具系统开发方案.md`、`核心类图.md`、`核心时序图.md`、`工具系统Pydantic接口定义.py` 是设计依据；若实现偏离这些文件，必须先更新 spec/harness 再编码。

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

## 6. 审查闸门

每个阶段提交前必须检查：

- 新工具是否继承统一 `BaseTool`，并声明 `name`、`description`、`input_model`、`output_model`、安全语义。
- 工具调用是否经过 `ToolExecutor`，workflow 是否没有绕过 executor 直接调用工具实现。
- `ToolResult.data` 是否保持结构化；文本裁剪只发生在格式化输出层。
- session 是否只通过 `ToolSessionStore` 访问，禁止各模块自行拼 session 文件路径。
- 路径访问是否经过 `allowed_roots` 校验。
- 对 LLM 暴露的工具是否只来自 registry 的 public exposure。
- 是否新增了针对核心契约、已有工具迁移、orchestrator 适配和 session 协议的测试或 harness 验证记录。

## 7. 禁止事项

- 禁止在工具类中写入 `@tool`、`InjectedState`、`RunnableConfig` 等框架耦合逻辑；这些只属于 adapter。
- 禁止在工具内部编排完整 report 主流程。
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
