# 工具系统 Spec v1

> 本 Spec 面向 `report` 域工具系统重构。目标是形成可复用、可审查、可扩展的类式工具能力层，并与 orchestrator、上下文工程保持稳定边界。

---

## 1. 核心问题

| # | 问题 | 当前位置 | 影响 |
|---|------|----------|------|
| P1 | 工具实现仍以 `ToolDef + build_tool(...)` 函数装配为主 | `report/tools/base.py`、`file_read_tool.py`、`image_agent_tool.py` | 新增工具缺少统一类接口，不利于继承、审查和扩展 |
| P2 | Orchestrator 直接手写 LangChain `@tool` 包装和状态归一化 | `workflows/orchestrator/tools.py` | 工具协议、框架适配、业务参数解析耦合 |
| P3 | session/runtime 逻辑分散 | `tools/agent_tools/image_agent_tool/runtime.py`、image workflow 相关节点 | 图片会话、附件、writer 图片上下文存在多协议风险 |
| P4 | preprocessor/writer 中存在大量隐性工具 | `report_generation/preprocessor/*`、`report_generation/writer/*` | workflow 节点变厚，复用困难，单测边界不清 |
| P5 | 工具结果格式缺少统一执行信封 | 多处字符串返回 | 无法稳定做权限、审计、摘要、上下文落盘和错误分类 |

---

## 2. 目标

### 2.1 必须达成

1. 建立 `report/tools/core/` 类式工具基座。
2. 新增工具必须继承统一 `BaseTool`，使用 Pydantic input/output model；迁移期已有 dataclass 工具由 `BaseTool.coerce_input()` 兼容承接。
3. 所有工具调用统一经过 `ToolExecutor` 完成参数反序列化、校验、权限检查、执行和格式化。
4. 工具发现统一通过 `ToolRegistry`，对 LLM 暴露的工具必须显式标记为 public。
5. session 读写统一通过 `ToolSessionStore`，默认文件实现为 `FileSessionStore`。
6. `orchestrator/tools.py` 只保留 LangChain/LangGraph 适配逻辑，不再承载工具业务逻辑。
7. `ToolExecutionContext.context_snapshot["ctx_buffer"]` 与上下文工程 `build_ctx_buffer()` 对齐。

### 2.2 阶段性达成

第一阶段完成：

- `BaseTool`
- `ToolExecutionContext`
- `ContextProvider`
- `ToolSessionStore`
- `FileSessionStore`
- `ToolRegistry`
- `ToolExecutor`
- `FileReadTool` 类式迁移
- `ImageAgentTool` 类式迁移
- orchestrator 公共工具通过 adapter/executor 调用

第二阶段完成：

- `AttachmentInfoTool`
- `DocumentEmbeddingTool`
- `StructuredInfoExtractTool`
- `MeasuredInfoSyncTool`
- `CoreInfoChapterMapTool`

第三阶段完成：

- `WriterArtifactStoreTool`
- `DependencyContextTool`
- `ImageSessionReadTool`
- `ScoreSummaryTool`
- 图片 session 协议统一

---

## 3. 不做什么

| 不做项 | 原因 |
|--------|------|
| 不在工具类里写 `@tool` / `InjectedState` / `RunnableConfig` | 这些属于框架适配层 |
| 不让 Orchestrator 直接 import 具体工具类 | 新增工具不应修改调度核心 |
| 不把 workflow 私有函数继续复制到工具目录 | 必须抽象出稳定输入输出和测试 |
| 不把大结果直接返回给 LLM | 由上下文工程的 ctx_artifacts 负责摘要和引用 |
| 不用字符串约定替代模型 | 工具 I/O、执行上下文、session payload 必须有结构化契约 |

---

## 4. 目标目录结构

优先在 `packages/domain/report/src/crypto_agent_domain/report/tools/` 下演进：

```text
tools/
  core/
    __init__.py
    base.py
    context.py
    registry.py
    executor.py
    providers.py
    enums.py
  adapters/
    __init__.py
    langchain_adapter.py
    orchestrator_adapter.py
  sessions/
    __init__.py
    base.py
    file_session_store.py
  runtime/
    __init__.py
    clients/
      __init__.py
      base.py
  file_tools/
    file_read_tool/
      tool.py
      types.py
      utils.py
  agent_tools/
    image_agent_tool/
      tool.py
      types.py
      runtime.py
      utils.py
  report_tools/
    writer_artifact_store_tool/
    dependency_context_tool/
    image_session_read_tool/
    score_summary_tool/
```

迁移期允许保留旧文件名：

- `file_read_tool/file_read_tool.py`
- `image_agent_tool/image_agent_tool.py`

但这些文件只能作为兼容导出层，核心实现应逐步迁入 `tool.py` 类。

---

## 5. 核心契约

### 5.1 `BaseTool`

```python
class BaseTool(Generic[InputT, OutputT], ABC):
    name: str
    description: str
    input_model: type[InputT]
    output_model: type[OutputT]
    exposure: ToolExposure
    is_read_only: bool
    is_concurrency_safe: bool
    is_destructive: bool

    def coerce_input(self, raw: dict[str, Any] | InputT) -> InputT: ...
    async def validate_input(self, args: InputT, context: ToolExecutionContext) -> ValidationResult: ...
    async def check_permissions(self, args: InputT, context: ToolExecutionContext) -> PermissionResult: ...
    async def execute(self, args: InputT, context: ToolExecutionContext) -> ToolResult[OutputT]: ...
    def format_result(self, args: InputT, result: ToolResult[OutputT], context: ToolExecutionContext) -> str: ...
```

要求：

- `coerce_input()` 只做模型构造，不做业务补全；已有 dataclass 类型和新增 Pydantic 类型均由该入口处理。
- `validate_input()` 处理输入合法性。
- `check_permissions()` 处理路径、命令、外部资源访问权限。
- `execute()` 返回结构化 `ToolResult.data`。
- `format_result()` 返回面向 adapter/LLM 的文本，允许裁剪文本，但不得改写 `ToolResult.data`。

### 5.2 `ToolExecutionContext`

字段至少包括：

```python
class ToolExecutionContext(BaseModel):
    thread_id: str | None = None
    user_id: str | None = None
    allowed_roots: list[str] = []
    message_content: Any = None
    file_list: list[FileDescriptor] = []
    file_content: list[ResolvedFileContent] = []
    state: dict[str, Any] = {}
    configurable: dict[str, Any] = {}
    context_snapshot: dict[str, Any] = {}
    session_store: ToolSessionStore | None = None
    runtime: ToolRuntime | None = None
```

要求：

- `thread_id` 必须来自真实运行配置或状态，不得使用 `default_user`、`default_thread` 通过校验。
- `allowed_roots` 由 ContextProvider 统一注入。
- `context_snapshot["ctx_buffer"]` 由上下文工程构造，工具只读取，不反向修改。

### 5.3 `ToolRegistry`

职责：

- 注册工具实例。
- 防止同名重复注册。
- 按名称查找工具。
- 列出 public/internal 工具。

硬约束：

- registry 存储的是 `BaseTool` 实例，不存 LangChain `StructuredTool`。
- public 暴露必须来自工具 `exposure` 或注册参数，不能靠命名推断。

### 5.4 `ToolExecutor`

执行顺序固定：

```text
get_tool -> coerce_input -> validate_input -> check_permissions -> execute -> format_result
```

要求：

- 任一阶段失败必须返回可分类错误，不能返回伪成功业务数据。
- 结构化结果和格式化文本同时保留，供 graph merge state 和 LLM response 使用。
- 对 destructive 工具默认拒绝，除非 context 中有明确授权。
- 并发调度只能对 `is_concurrency_safe=True` 的工具开启。

### 5.5 `ToolSessionStore`

职责：

- 按逻辑 key 读写 session JSON。
- 屏蔽物理路径、文件名、目录创建和 JSON 编码。

接口：

```python
class ToolSessionStore(ABC):
    async def load(self, key: str) -> dict[str, Any]: ...
    async def save(self, key: str, data: dict[str, Any]) -> None: ...
    async def exists(self, key: str) -> bool: ...
    def path_for(self, key: str) -> Path: ...
```

key 规范：

| 用途 | key |
|------|-----|
| 图片会话 | `{safe_thread_id}`（root 固定为 `workflows/image/nodes/sessions_data`，由 `tools/sessions/report_image_session.py` 统一清洗 thread_id） |
| 工具结果缓存 | `ctx_artifacts/{thread_id}/{tool_call_id}` |
| writer 中间产物索引 | `writer_artifacts/{thread_id}/index` |

`FileSessionStore` 必须校验 key 不能逃逸 root 目录。

---

## 6. 与 Orchestrator 的协作

目标调用链：

```text
orchestrator agent
  -> OrchestratorToolAdapter / LangChainToolAdapter
  -> DefaultOrchestratorContextProvider
  -> ToolExecutor
  -> ToolRegistry
  -> BaseTool.execute()
```

`workflows/orchestrator/tools.py` 的目标形态：

- 不再手写 `_normalize_file_items()`、`_extract_state_last_user_content()` 这类业务归一化。
- 只声明导出的 LangChain 工具，内部调用 adapter。
- `finish()` 可以保留为 orchestrator 控制工具，不进入通用工具系统。

---

## 7. 与上下文工程的协作

上下文工程输出：

- `ReportState.snapshot`
- `ReportState.summaries`
- `ReportState.ctx_artifacts`
- `ReportState.ctx_buffer`

工具系统输入：

- `ToolExecutionContext.state`
- `ToolExecutionContext.context_snapshot`

集成要求：

- `DefaultOrchestratorContextProvider.build_context()` 调用 `build_ctx_buffer()` 后写入 `context_snapshot["ctx_buffer"]`。
- 工具如果需要当前章节上下文，只读取 `context.context_snapshot["ctx_buffer"]`。
- 工具执行产生的大结果由上下文工程的 `store_tool_result()` 处理，不由工具类自行塞入 prompt。

---

## 8. 迁移映射

| 当前能力 | 当前文件 | 目标工具 |
|----------|----------|----------|
| 本地文件读取、docx 提取、分页 | `tools/file_tools/file_read_tool/file_read_tool.py` | `FileReadTool` |
| 图片提取、图片理解、会话记忆 | `tools/agent_tools/image_agent_tool/*` | `ImageAgentTool` + `ToolSessionStore` |
| 附件列表解析和详情拉取 | `report_generation/preprocessor/*` | `AttachmentInfoTool` |
| 文档向量化 | `report_generation/preprocessor/*` | `DocumentEmbeddingTool` |
| 结构化信息抽取 | `report_generation/preprocessor/*` | `StructuredInfoExtractTool` |
| 在线系统信息同步 | `report_generation/preprocessor/*` | `MeasuredInfoSyncTool` |
| 字段到章节映射 | `report_generation/preprocessor/*` | `CoreInfoChapterMapTool` |
| writer 产物读写 | `report_generation/writer/tools.py` | `WriterArtifactStoreTool` |
| 章节依赖上下文 | `report_generation/writer/tools.py` | `DependencyContextTool` |
| 图片 session 读取 | `report_generation/writer/tools.py` | `ImageSessionReadTool` |
| 章节分值和汇总计算 | `report_generation/writer/tools.py` | `ScoreSummaryTool` |

---

## 9. 验收标准

### 9.1 硬闸门

- [x] `report/tools/core/` 中存在类式核心契约，并被至少两个工具实际使用。
- [x] `FileReadTool`、`ImageAgentTool` 是 `BaseTool` 子类或等价类式实现。
- [x] `ToolExecutor` 覆盖 `coerce_input -> validate_input -> check_permissions -> execute -> format_result` 全链路。
- [x] `ToolRegistry` 能区分 public/internal 工具，并拒绝同名重复注册。
- [x] `orchestrator/tools.py` 不直接调用具体工具业务函数，只通过 adapter/executor 触发工具。
- [x] 图片 session 读写经过 `ToolSessionStore`，不存在新增手写 session 路径。
- [x] `ToolResult.data` 为结构化对象，格式化文本与结构化数据分离。
- [x] 路径型工具必须校验 `allowed_roots`，并覆盖路径逃逸测试。

### 9.2 阶段验收

Phase 1：

- [x] 核心类单测覆盖注册、重复注册、输入模型错误、权限拒绝、格式化输出。
- [x] 旧导入 `from crypto_agent_domain.report.tools import FileReadTool, ImageAgentTool` 仍可用。

Phase 2：

- [x] preprocessor 至少 3 个核心能力迁入内部工具。
- [x] preprocessor graph 不直接调用附件 HTTP、向量化或结构化抽取底层实现。

Phase 3：

- [x] writer 产物读写、依赖上下文、图片 session 读取、分值汇总完成工具化。
- [x] writer graph 只合并工具返回的 state patch，不直接拼 session 路径。

### 9.3 软验收

- 新开发者能通过“新增一个工具类 + 注册”接入系统。
- 代码审查能从工具类 input/output model 判断工具边界。
- 工具异常能定位到校验、权限、执行、格式化中的具体阶段。
- public 工具列表能直接作为 orchestrator 暴露工具源。

---

## 10. 审查清单

每个工具 PR 必须回答：

- 这个工具的稳定输入输出模型是什么？
- 是否需要访问文件、网络、LLM、session 或外部系统？
- 权限边界在哪里检查？
- 是否只读？是否并发安全？是否破坏性？
- 输出中哪些进入 LLM 文本，哪些只保留在结构化 data？
- 是否有可单测的纯函数或核心算法？
- 是否新增了 adapter 逻辑，且没有写进工具类本体？

---

## 11. 成功判定

工具系统完成后，应满足一句话原则：

`Orchestrator 只面向 ToolRegistry；workflow 只面向 ToolExecutor；session 只通过 ToolSessionStore。`

这句话不成立时，说明仍有耦合或协议分叉，需要回到 spec/harness 修正设计后再继续编码。
