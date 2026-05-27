# 工具系统 Harness v1

> 本 Harness 用于把工具系统 Spec 转成可执行的开发进度、测试矩阵和代码审查入口。所有阶段均以现有代码结构为基础，不要求一次性重写全量 workflow。

---

## 1. 当前基线

已存在文件：

```text
report/tools/
  base.py
  __init__.py
  file_tools/file_read_tool/
    file_read_tool.py
    types.py
    utils.py
  agent_tools/image_agent_tool/
    image_agent_tool.py
    runtime.py
    types.py
    utils.py

report/workflows/orchestrator/
  agent.py
  prompts.py
  tools.py
```

基线判断：

- `report/tools/base.py` 已有 `Tool` Protocol、`ToolDef`、`BuiltTool`、`ToolResult`、`ValidationResult`、`PermissionResult`。
- `FileReadTool` 和 `ImageAgentTool` 已具备元数据、校验、权限、安全语义，但仍由函数装配为 `BuiltTool`，输入输出类型当前是 dataclass。
- `orchestrator/tools.py` 直接使用 `@tool`，并手写 runtime config/state 参数归一化。

迁移策略：

- 不删除旧导出，先新增类式核心层。
- 旧 `FileReadTool` / `ImageAgentTool` 名称保持可 import。
- adapter 先服务 orchestrator，再逐步扩展 workflow 内部工具。

---

## 2. 目标新增目录

第一阶段最小目录：

```text
report/tools/
  core/
    __init__.py
    base.py
    context.py
    errors.py
    executor.py
    registry.py
    providers.py
  sessions/
    __init__.py
    base.py
    file_session_store.py
  adapters/
    __init__.py
    langchain_adapter.py
    orchestrator_adapter.py
```

第二、三阶段再新增：

```text
report/tools/report_tools/
  attachment_info_tool/
  document_embedding_tool/
  structured_info_extract_tool/
  measured_info_sync_tool/
  core_info_chapter_map_tool/
  writer_artifact_store_tool/
  dependency_context_tool/
  image_session_read_tool/
  score_summary_tool/
```

---

## 3. Phase 1：类式工具基座

### 3.1 `tools/core/context.py`

实现：

```python
class ToolExecutionContext(BaseModel):
    thread_id: str | None = None
    user_id: str | None = None
    allowed_roots: list[str] = Field(default_factory=list)
    message_content: Any = None
    file_list: list[FileDescriptor] = Field(default_factory=list)
    file_content: list[ResolvedFileContent] = Field(default_factory=list)
    state: dict[str, Any] = Field(default_factory=dict)
    configurable: dict[str, Any] = Field(default_factory=dict)
    context_snapshot: dict[str, Any] = Field(default_factory=dict)
    session_store: ToolSessionStore | None = None
    runtime: Any = None
```

验收：

- 空 `allowed_roots` 不导致路径工具默认放行。
- `thread_id` 保留 `None` 表示缺失，由具体工具校验是否必须。
- `file_list`、`file_content` 使用 Pydantic 模型，不直接保留任意 dict 列表作为公共契约。

### 3.2 `tools/core/base.py`

实现：

```python
class BaseTool(Generic[InputT, OutputT], ABC):
    name: ClassVar[str]
    description: ClassVar[str]
    input_model: ClassVar[type[InputT]]
    output_model: ClassVar[type[OutputT]]
    exposure: ClassVar[ToolExposure] = ToolExposure.INTERNAL_ONLY
    is_read_only: ClassVar[bool] = False
    is_concurrency_safe: ClassVar[bool] = False
    is_destructive: ClassVar[bool] = False

    def coerce_input(self, raw: dict[str, Any] | InputT) -> InputT: ...
    async def validate_input(self, args: InputT, context: ToolExecutionContext) -> ValidationResult: ...
    async def check_permissions(self, args: InputT, context: ToolExecutionContext) -> PermissionResult: ...
    @abstractmethod
    async def execute(self, args: InputT, context: ToolExecutionContext) -> ToolResult[OutputT]: ...
    def format_result(self, args: InputT, result: ToolResult[OutputT], context: ToolExecutionContext) -> str: ...
```

验收：

- 默认 `is_read_only=False`、`is_concurrency_safe=False`、`is_destructive=False`。
- `coerce_input()` 必须支持已有 dataclass 输入模型；新增工具仍按 Spec 使用 Pydantic 模型。
- 默认权限为允许仅适用于无外部访问工具；路径、shell、网络工具必须覆盖权限检查。
- `format_result()` 默认输出 Pydantic JSON 或 `str(data)`，但具体 public 工具必须覆盖成可读文本。

### 3.3 `tools/core/registry.py`

实现：

```python
class ToolRegistry:
    def register(self, tool: BaseTool[Any, Any], *, exposure: ToolExposure | None = None) -> None: ...
    def get_tool(self, name: str) -> BaseTool[Any, Any]: ...
    def list_tools(self) -> list[BaseTool[Any, Any]]: ...
    def list_public_tools(self) -> list[BaseTool[Any, Any]]: ...
    def list_internal_tools(self) -> list[BaseTool[Any, Any]]: ...
```

验收：

- 重复 name 抛出 `ToolRegistrationError`。
- `get_tool()` 找不到工具抛出 `ToolNotFoundError`。
- public/internal 由 `ToolExposure` 判断，不靠目录名判断。

### 3.4 `tools/core/executor.py`

实现：

```python
class ToolExecutor:
    async def execute(
        self,
        tool_name: str,
        raw_args: dict[str, Any],
        context: ToolExecutionContext,
    ) -> ExecutedToolCall:
        ...
```

`ExecutedToolCall` 至少包含：

```python
class ExecutedToolCall(BaseModel):
    tool_name: str
    args: Any
    result: ToolResult[Any]
    formatted: str
    metadata: dict[str, Any] = Field(default_factory=dict)
```

固定执行链：

```text
registry.get_tool
tool.coerce_input
tool.validate_input
tool.check_permissions
tool.execute
tool.format_result
```

验收：

- Pydantic 参数错误归类为 validation。
- 权限拒绝不进入 `execute()`。
- `format_result()` 抛错不改写 `result.data`。
- executor 不知道任何具体工具类。

### 3.5 `tools/sessions/base.py` 与 `file_session_store.py`

实现：

```python
class ToolSessionStore(ABC):
    async def load(self, key: str) -> dict[str, Any]: ...
    async def save(self, key: str, data: dict[str, Any]) -> None: ...
    async def exists(self, key: str) -> bool: ...
    def path_for(self, key: str) -> Path: ...
```

`FileSessionStore` 要求：

- `root_dir` 初始化时显式传入。
- `path_for(key)` 生成 `root_dir / f"{key}.json"`。
- key 经过路径规范化后必须仍在 root 内。
- 保存 JSON 使用 `ensure_ascii=False`。

验收：

- `../escape`、绝对路径、空 key 均被拒绝。
- `save()` 后 `load()` 返回同构 dict。
- 并发写不作为第一阶段目标，但不得出现部分 JSON 文本写入成功的状态；可通过临时文件原子替换实现。

---

## 4. Phase 2：迁移已有公共工具

### 4.1 `FileReadTool`

目标文件：

```text
tools/file_tools/file_read_tool/tool.py
tools/file_tools/file_read_tool/file_read_tool.py  # 兼容导出
```

迁移步骤：

1. 新增 `class FileReadTool(BaseTool[FileReadInput, FileReadOutput])`。
2. 复用现有 `types.py`、`utils.py`。
3. 将当前 `_validate_input()`、`_check_permissions()`、`_call()` 迁入类方法。
4. 旧 `file_read_tool.py` 导出实例或类式适配对象，保持 `from ... import FileReadTool` 可用。
5. `format_result()` 输出当前 orchestrator 使用的文本格式：

```text
path=...
line_range=...
total_lines=...
truncated=...

{content}
```

测试矩阵：

| 场景 | 期望 |
|------|------|
| 读取 allowed root 内文本 | 返回带行号内容 |
| `limit <= 0` | validation error |
| `offset == 0` | validation error |
| root 外路径 | permission deny |
| 目录路径 | execute error |
| docx 文件 | 走 `read_docx_lines()` |

### 4.2 `ImageAgentTool`

目标文件：

```text
tools/agent_tools/image_agent_tool/tool.py
tools/agent_tools/image_agent_tool/image_agent_tool.py  # 兼容导出
```

迁移步骤：

1. 新增 `class ImageAgentTool(BaseTool[ImageAgentInput, ImageAgentOutput])`。
2. `validate_input()` 保留真实 `thread_id` 校验。
3. `execute()` 调用现有 `run_image_agent()`。
4. 将 session 读写逐步改为 `context.session_store`。
5. 若 runtime 暂未完全收口，必须在代码注释或 harness 执行报告中记录剩余调用点。

测试矩阵：

| 场景 | 期望 |
|------|------|
| 空 thread_id | validation error |
| `default_user` / `default_thread` | validation error |
| 无图片输入 | 返回结构化空结果或明确业务结果 |
| 有 file_list/file_content | 传入 runtime 后生成 `ImageAgentOutput` |
| session_store 注入 | 读写同一个逻辑 key |

### 4.3 Orchestrator adapter

目标文件：

```text
tools/adapters/langchain_adapter.py
tools/adapters/orchestrator_adapter.py
workflows/orchestrator/tools.py
```

目标：

- adapter 负责把 `BaseTool` 转换成 LangChain tool。
- adapter 负责调用 `ContextProvider` 构造 `ToolExecutionContext`。
- `orchestrator/tools.py` 只暴露 `read_local_file`、`run_image_agent_tool`、`finish` 等框架入口。

验收：

- `orchestrator/tools.py` 中不再直接调用 `FileReadTool.call()` 或 `ImageAgentTool.call()`。
- `RunnableConfig`、`InjectedState` 只在 adapter/orchestrator 边界处理。
- public 工具列表来自 `ToolRegistry.list_public_tools()`。

---

## 5. Phase 3：抽取 preprocessor 内部工具

### 5.1 工具清单

| 工具 | 输入 | 输出 | 来源能力 |
|------|------|------|----------|
| `AttachmentInfoTool` | messages/file descriptors | file_list/file_content | 附件解析、文件详情拉取 |
| `DocumentEmbeddingTool` | resolved files/texts | vector uri 列表 | 文档向量化 |
| `StructuredInfoExtractTool` | text chunks/schema/prompt | structured json/issues | 结构化抽取 |
| `MeasuredInfoSyncTool` | key_info/core_info/report metadata | sync result/route decision | 在线系统信息同步 |
| `CoreInfoChapterMapTool` | merged info | chapter2 mapping patch | 字段到章节映射 |

### 5.2 审查点

- preprocessor graph 不直接调用底层 HTTP、LLM、向量化 client。
- 每个工具输出可直接合并成 state patch。
- LLM 抽取工具保留原始模型输出引用和规范化后的结构化结果。
- JSON 规范化必须是确定性解析与 schema 校验，不写样例特化逻辑。

### 5.3 验收

- 至少 3 个 preprocessor 核心能力完成工具化。
- 对应 graph 节点减少为“准备参数 -> executor.execute -> 合并输出”。
- 单测覆盖附件为空、多文件、抽取字段缺失、schema 校验失败。

---

## 6. Phase 4：抽取 writer 内部工具

### 6.1 工具清单

| 工具 | 输入 | 输出 | 来源能力 |
|------|------|------|----------|
| `WriterArtifactStoreTool` | action/chapter_id/content/path | saved/loaded artifact | 中间产物读写 |
| `DependencyContextTool` | report_plan/generated_content/current chapter | dependency context/batches | 章节依赖上下文 |
| `ImageSessionReadTool` | thread_id/chapter_id | picture context | 图片 session 读取 |
| `ScoreSummaryTool` | chapter data/scores | deterministic summary | 5.2、3.1.3、7 章等汇总 |

### 6.2 `WriterArtifactStoreTool` 与 `ctx_artifacts` 边界

`WriterArtifactStoreTool`：

- 管理 writer 章节中间产物。
- key 使用章节 ID、批次 ID、报告 ID。
- 输出供后续章节依赖读取。

`ctx_artifacts`：

- 管理工具调用原始结果缓存。
- key 使用 tool_call_id。
- 输出供上下文摘要表引用。

两者不得共享字段名，不得共享同一路径前缀。

### 6.3 验收

- writer graph 不直接拼接图片 session 文件路径。
- 章节依赖上下文由 `DependencyContextTool` 生成。
- 分值汇总工具为纯确定性计算，不依赖 LLM。
- writer 产物读写统一经过工具，不在 graph 中散写文件。

---

## 7. Phase 5：统一 session/runtime/client

目标：

- 图片工具、图片 workflow、writer 图片上下文统一使用 `ToolSessionStore`。
- 外部 client 通过 runtime/client provider 注入。

检查命令：

```bash
rg "sessions_data|session_file|Path\\(.*session|open\\(.*session" packages/domain/report/src/crypto_agent_domain/report
rg "requests\\.|httpx\\.|ChatOpenAI|Milvus|vector" packages/domain/report/src/crypto_agent_domain/report/workflows/report_generation
```

验收：

- 新增代码中不再出现手写图片 session 路径。
- runtime/client 访问集中在工具 runtime 或 provider。
- writer/preprocessor graph 不直接访问 HTTP、LLM、向量化底层 client。

---

## 8. 测试与验证矩阵

### 8.1 单元测试建议路径

```text
packages/domain/report/tests/tools/core/
packages/domain/report/tests/tools/file_tools/
packages/domain/report/tests/tools/agent_tools/
packages/domain/report/tests/tools/report_tools/
packages/domain/report/tests/workflows/orchestrator/
```

### 8.2 必测用例

核心层：

- registry 注册、重复注册、查找缺失。
- executor 参数模型错误、校验失败、权限拒绝、执行成功、格式化失败。
- session store key 逃逸拒绝、保存读取一致。

公共工具：

- `FileReadTool` allowed_roots、分页、docx、错误路径。
- `ImageAgentTool` thread_id、file_list/file_content、session key。

adapter：

- LangChain tool schema 来自 Pydantic input model。
- adapter 调用 executor，而不是具体工具。
- InjectedState/RunnableConfig 能转换为 `ToolExecutionContext`。

内部工具：

- 每个工具至少一个正常样例、一个 schema 错误样例、一个边界空输入样例。

### 8.3 推荐命令

```bash
uv run pytest packages/domain/report/tests -q -k "tool or orchestrator"
uv run pytest packages/domain/report/tests/tools -q
python -m compileall packages/domain/report/src/crypto_agent_domain/report/tools packages/domain/report/src/crypto_agent_domain/report/workflows/orchestrator
```

---

## 9. 进度看板

| 阶段 | 交付 | 状态 | 审查入口 |
|------|------|------|----------|
| Phase 1 | core/context/registry/executor/session | 已通过 | `tools/core/*`、`tools/sessions/*`；`test_tool_system_core.py` |
| Phase 2 | FileReadTool/ImageAgentTool 类式迁移 | 已通过 | `file_read_tool/file_read_tool.py`、`image_agent_tool/image_agent_tool.py` |
| Phase 2 | Orchestrator adapter 接入 | 已通过 | `tools/adapters/*`、`orchestrator/tools.py` |
| Phase 3 | preprocessor 内部工具 | 已通过 | `AttachmentInfoTool`、`DocumentEmbeddingTool`、`StructuredInfoExtractTool`、`CoreInfoChapterMapTool` |
| Phase 4 | writer 内部工具 | 已通过 | `WriterArtifactStoreTool`、`DependencyContextTool`、`ImageSessionReadTool`、`ScoreSummaryTool` |
| Phase 5 | session/runtime/client 统一 | 已通过 | 真实输入 smoke 已复验通过；DashScope 文档向量化、Milvus 写入、图片 session、writer 工具链路均通过 |

状态只能使用：

- `待开发`
- `开发中`
- `待审查`
- `已通过`
- `阻塞`

状态变化必须有对应代码提交、测试结果或明确阻塞原因。

Phase 5 当前执行记录：

- 新增 `tools/sessions/report_image_session.py`，统一报告图片 session 的目录、key、读写、清理策略。
- `ImageAgentTool`、`workflows/image/nodes/vision_node.py`、`ImageSessionReadTool`、renderer `get_session_img_path()` 已改为共享同一 `FileSessionStore` 协议。
- 新增 `tools/runtime/clients/report_clients.py`，将 report workflow 的 ChatModel 与 HTTP client 创建收口到 `ReportClientProvider` / `ReportHttpClient`。
- `preprocessor/graph.py` 不再直接 import `requests` 或 `ChatOpenAI`；HTTP 调用经 `ReportHttpClient`，LLM 经 `ReportClientProvider.build_preprocessor_llm()`。
- `writer/graph.py` 不再直接创建 `ChatOpenAI`；写作 LLM 经 `ReportClientProvider.build_writer_llm()`。
- `ImageAgentTool` 的附件详情查询和文件内容下载不再直接调用 `requests`，统一经 `ReportHttpClient` 注入 runtime。
- `workflows/image/nodes/vision_node.py` 的图片 API 内存下载不再直接调用 `requests.get`，统一经 `ReportHttpClient.request_sync()`，并保留同步函数兼容。
- `ImageAgentTool` 的 Qwen/OpenAI 兼容客户端不再在工具实现中直接构造，统一经 `ReportClientProvider.build_dashscope_openai_client()` 创建。
- `DocumentEmbeddingTool` 的底层 DashScope Embeddings 与 Milvus client 不再由工具或 `RAG/embedding.py` 在 import 阶段直接创建，统一经 `ReportClientProvider.build_document_vector_store_runtime()` 创建。
- `RAG/embedding.py` 保留 `embedding()` / `query()` 兼容入口，但内部只委托 `ReportVectorStoreRuntime`。
- 新增 `StructuredInfoExtractTool`，将 preprocessor 的 chunk 抽取、JSON 对象解析、跨 chunk 冲突消解收口到内部工具；`parse_user_info` 只负责准备参数、调用 `ToolExecutor` 和合并结构化输出。
- `writer/tools.py` 的 legacy `build_pictures_context()` 不再手写 `image/nodes/sessions_data/{thread_id}.json` 路径和 `open(session_path)`，改为通过统一 `ToolSessionStore` / `image_session_key()` 读取，并保留同步调用兼容。
- 新增单测覆盖图片 session key/path/read/write/cleanup。
- 新增单测覆盖 runtime client provider 的模型配置、HTTP 异步执行边界、向量化 runtime embed/query 调用链、provider 到 vector runtime 的整合链路、缺失 `DASHSCOPE_API_KEY` 的显式失败。
- 新增单测覆盖 `StructuredInfoExtractTool` 的代码围栏 JSON 解析、结构化抽取/冲突消解、非法 JSON issues 记录。
- 新增单测覆盖 legacy writer 图片上下文函数经注入的 `FileSessionStore` 读取图片说明。
- 新增单测覆盖 `vision_node.get_file_bytes()` 经注入的 `ReportHttpClient` 下载文件内容。
- 当前验证：`python -m compileall ...` 通过；`uv run pytest packages/domain/report/tests -q` 通过，48 passed。
- 新增真实输入 smoke harness：`python -m crypto_agent_domain.report.workflows.report_generation.harness.smoke_real_inputs`。
- 本地 smoke 输入：`word/1689639379401088.pdf`。
- smoke 覆盖：真实文件读取、附件解析、文档向量化、图片 session、writer 批次、writer 产物读写、确定性分值汇总、上下文 snapshot/summaries/ctx_buffer、默认报告计划加载。
- 本地非外部模式：`--skip-external` 下除 `document_embedding` 显式 blocked 外，其余步骤通过。
- 历史真实外部模式：`document_embedding` 曾因 DashScope embedding 返回 `Arrearage / overdue-payment` 被外部账户状态阻塞。
- 2026-04-25 真实外部复验：`uv run python -m crypto_agent_domain.report.workflows.report_generation.harness.smoke_real_inputs --input-path word/1689639379401088.pdf --thread-id smoke_real_20260425 --output-json /tmp/report_smoke_real_20260425.json` 通过，整体状态 `passed`。
- 2026-04-25 复验覆盖并通过：真实文件读取、附件解析、DashScope 文档向量化、Milvus 本地向量库写入、图片 session 读取、writer 批次、writer 产物读写、确定性分值汇总、上下文 snapshot/summaries/ctx_buffer、默认报告计划加载。
- 2026-04-25 复验输出：`/tmp/report_smoke_real_20260425.json`；`document_embedding.embedded_files[0].uri=packages/domain/report/src/crypto_agent_domain/report/workflows/report_generation/preprocessor/data/168963937940.db`，`failures=[]`。
- 复验期间 Milvus 初始化打印 `AsyncMilvusClient` 无运行事件循环 warning；本 smoke 使用同步 Milvus 写入/查询链路，最终 `document_embedding` 状态为 `passed`，该 warning 不阻塞 Phase 5 验收。

---

## 10. 代码审查模板

提交工具系统改动时，在 PR 或执行报告中填写：

```text
变更范围：
- 

涉及工具：
- 

接口变化：
- input_model:
- output_model:
- context:
- session:

执行链路：
- registry:
- executor:
- adapter:

安全边界：
- allowed_roots:
- permissions:
- destructive:
- concurrency:

验证：
- unit:
- integration:
- manual:

未完成项：
- 
```

---

## 11. 完成定义

某一阶段只能在满足以下条件后标记为 `已通过`：

1. 对应代码落在 spec 指定路径。
2. 工具执行链路经过 `ToolExecutor`。
3. public/internal 暴露关系可由 `ToolRegistry` 查询。
4. 结构化输出和格式化文本分离。
5. session 读写符合 `ToolSessionStore` 协议。
6. 测试或人工 harness 记录覆盖本阶段硬闸门。
7. 没有新增非通用过渡逻辑、样例特化或结果改写型逻辑。
