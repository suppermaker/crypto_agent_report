# Report 智能体代码结构分析与阅读指南

本文面向第一次接触该项目的同学，说明当前 `report` 智能体在仓库中的位置、运行链路、目录结构是否合理，以及建议的阅读顺序。

## 1. 先看整体仓库

这是一个基于 `uv workspace` 的多包 monorepo：

```text
CryptoAgent_QingDao/
├── apps/backend/                 # OpenAI 兼容 HTTP 后端与下载接口
├── packages/core/                # 智能体抽象、注册、编排、对话服务
├── packages/infra/               # LLM、向量库、对象存储、沙箱等基础设施
├── packages/capabilities/        # 通用能力包，如代码检索、向量检索
├── packages/domain/              # 各领域智能体，report 就在这里
├── scripts/data_pipelines/       # 离线数据入库与知识库构建脚本
├── langsmith-studio/agent.py     # LangGraph Studio 入口
├── pyproject.toml                # workspace 成员定义
└── langgraph.json                # LangGraph dev 配置
```

`report` 智能体是一个领域包：

```text
packages/domain/report/
├── pyproject.toml
├── README.md
├── Dockerfile
├── skills/
├── src/crypto_agent_domain/report/
└── tests/
```

它通过 `packages/domain/report/pyproject.toml` 中的 entry point 注册：

```toml
[project.entry-points."crypto_agent.domain"]
report_agent = "crypto_agent_domain.report.agent:REPORTAgent"
```

核心注册逻辑在 `packages/core/src/crypto_agent_core/runtime/registry/registry.py`：扫描 `crypto_agent.domain` entry points，然后把每个领域智能体挂到总智能体里。

## 2. Report 智能体的主链路

从用户请求到 report 智能体，大致链路如下：

```text
Open WebUI / HTTP Client
  -> apps/backend/src/crypto_agent_backend/api/endpoints.py
  -> packages/core/src/crypto_agent_core/runtime/services/chat.py
  -> packages/core/src/crypto_agent_core/agent.py
  -> packages/core/src/crypto_agent_core/runtime/registry/registry.py
  -> packages/domain/report/src/crypto_agent_domain/report/agent.py
  -> report 内部 router
  -> image / qa_problem / orchestrator 子图
```

如果走 LangGraph Studio，则入口是：

```text
langgraph.json
  -> langsmith-studio/agent.py:graph
  -> core registry
  -> REPORTAgent.build_graph(...)
```

## 3. Report 智能体内部结构

当前 `src/crypto_agent_domain/report/` 的核心结构可以理解为四层：

```text
report/
├── agent.py                      # report 顶层图：路由到 image、qa_problem、orchestrator
├── state.py                      # report 顶层共享状态定义
├── tools/                        # 可复用工具系统
│   ├── core/                     # 工具基类、注册器、执行器、上下文
│   ├── adapters/                 # 把内部工具适配给 orchestrator 使用
│   ├── file_tools/               # 文件读取工具
│   ├── agent_tools/              # 调用子智能体的工具，如 image_agent_tool
│   ├── report_tools/             # 报告领域工具：信息抽取、评分汇总、产物存储等
│   ├── runtime/                  # 模型、HTTP、向量库等运行时客户端配置
│   └── sessions/                 # 工具会话存储
└── workflows/
    ├── orchestrator/             # 当前最重要：报告生命周期编排
    ├── report_generation/        # 旧/底层报告生成模块：预处理、规划、写作、渲染、审计
    ├── image/                    # 图片理解/处理子图
    └── qa_problem/               # 密码测评题库/规范问答子图
```

### 3.1 `agent.py` 做什么

`packages/domain/report/src/crypto_agent_domain/report/agent.py` 是 report 智能体的顶层入口。它主要做两件事：

1. 定义若干 `route_to_*` 工具，用于让模型或确定性规则选择子流程。
2. 在 `REPORTAgent.build_graph()` 中构建 LangGraph：

```text
START
  -> router
      -> image
      -> qa_problem
      -> orchestrator
  -> END
```

顶层 router 的意图分类包括：

- `route_to_manage_materials`：用户提供/补充密评报告材料。
- `route_to_generate_report`：用户确认生成或导出正式报告。
- `route_to_report_interaction`：用户查看、解释、编辑已生成报告。
- `route_to_image`：图片理解、图片生成、图片处理。
- `route_to_qa_problem`：题库、标准、规范、合规问答。
- `route_to_orchestrator`：其他通用工具编排。

其中图片路由有一层确定性判断：只有真实图片 payload 才会直接走 image，避免文本里出现“图片”两个字就误路由。

### 3.2 `orchestrator/graph.py` 是当前主流程

`packages/domain/report/src/crypto_agent_domain/report/workflows/orchestrator/graph.py` 是当前 report 智能体最核心的文件。它承担两类职责：

1. 普通 orchestrator：用 `create_agent` 加载 `read_local_file`、`run_image_agent_tool` 等工具，处理通用编排。
2. 报告生命周期 orchestrator：把报告生成拆成明确阶段。

报告生命周期的大致流程是：

```text
START
  -> load_session
  -> parse_intent
  -> ingest_materials              # 材料入库/抽取
  -> sync_collected_info            # 只管理材料时到这里结束
  -> prepare_generation_context     # 准备生成上下文
  -> plan_report                    # 规划章节
  -> write_chapters                 # 写各章节
  -> render_report                  # 渲染 docx
  -> audit_report                   # 审计/检查
  -> publish_report                 # 发布版本、生成下载链接
  -> END
```

已生成报告后的问答/编辑预留了这些节点：

```text
retrieve_report_context
build_edit_plan
apply_section_patch
```

目前阅读代码时要重点看 `graph.py` 底部的 `builder.add_node` 和 `builder.add_conditional_edges`，这是理解流程最直接的位置。

### 3.3 `orchestrator/services/` 是业务阶段实现

`workflows/orchestrator/services/` 把 `graph.py` 中每个阶段拆成服务类：

```text
services/
├── material_ingestion.py          # 从用户文本/文件抽取材料
├── data_collection.py             # 同步和整理已收集信息
├── planning.py                    # 生成报告章节计划
├── chapter_writing.py             # 章节写作
├── rendering.py                   # 调用模板渲染 docx
├── auditing.py                    # 审计报告产物
└── publishing.py                  # 发布版本、记录状态、下载信息
```

这层设计比把所有逻辑塞进图节点更好，原因是：图节点负责流程，service 负责业务，测试也更容易写。

### 3.4 `report_generation/` 是底层能力和历史链路

`workflows/report_generation/` 下还有一套更早的分阶段图：

```text
report_generation/
├── preprocessor/                  # 文件/文本预处理、信息抽取
├── planner/                       # 章节规划
├── writer/                        # 章节内容生成和评分计算
├── renderer/                      # docx 模板渲染
├── auditor/                       # 上传/审计/清理等
├── registry/                      # 旧工具注册
└── prompt_loader.py               # 从 skills/report-generation/prompts 加载 prompt
```

当前 `orchestrator/services/` 仍然会复用这里的工具、配置、模板和 prompt。因此它不是完全废弃代码，但它和新的 lifecycle orchestrator 有职责重叠。

### 3.5 `tools/` 是报告领域工具系统

`tools/` 目录有一套自定义工具框架：

- `tools/core/base.py`：工具基类和输入输出约定。
- `tools/core/registry.py`：工具注册。
- `tools/core/executor.py`：工具执行。
- `tools/adapters/orchestrator_adapter.py`：把工具执行器适配给 orchestrator。
- `tools/report_tools/*`：具体报告工具，例如结构化信息抽取、依赖上下文、写作产物存储、评分汇总。
- `tools/runtime/clients/report_clients.py`：报告生成相关模型、embedding、向量库客户端。

`tools/__init__.py` 暴露 `build_default_tool_registry()`，把默认工具统一注册进去。

## 4. 当前目录结构是否有问题

结论：总体分层方向是对的，已经具备 monorepo + domain agent + workflows + tools + tests 的基本结构；但当前 report 包内部存在一些明显的工程结构问题，会增加初学者理解成本，也可能影响长期维护。

### 4.1 主要优点

- `report` 被放在 `packages/domain/report`，符合领域智能体的边界。
- 顶层 `agent.py` 只负责路由和拼图，领域逻辑主要下沉到 `workflows/`，方向合理。
- 新的 `orchestrator/services/` 把生命周期阶段拆开，比单文件大流程更适合测试和维护。
- `orchestrator/context/`、`orchestrator/lifecycle/` 单独建模状态、会话、产物、权限和质量门，结构意识比较清晰。
- `tools/core/` 抽象了工具基类、注册器、执行器，后续扩展工具时有统一入口。

### 4.2 主要问题

#### 问题 1：新旧报告生成链路并存，职责边界不够清晰

现在同时存在：

```text
workflows/orchestrator/graph.py
workflows/orchestrator/services/*.py
workflows/report_generation/*/graph.py
```

`orchestrator` 是新的生命周期总控，但 `report_generation` 里仍有 preprocessor/planner/writer/renderer/auditor 的旧图和工具。初学者很难判断“真正运行的是哪套流程”。

建议：

- 明确文档标注：`orchestrator` 是当前主入口，`report_generation` 是底层能力/兼容层。
- 如果旧图不再直接运行，可以放入 `legacy/` 或在 README 中写清楚“仅被 services 复用”。
- 避免两个目录同时叫“规划、写作、渲染、审计”的主流程，否则概念重复。

#### 问题 2：运行时产物进入了源码目录

当前源码树下能看到类似：

```text
workflows/report_generation/writer/output/render/*.docx
workflows/report_generation/writer/output/writer/*.json
tools/agent_tools/image_agent_tool/sessions_data/*.json
workflows/image/nodes/sessions_data/
```

这些更像运行时数据，不应该长期放在 `src/` 里。源码目录应该尽量只放代码、模板、静态资源和必要测试 fixture。

建议：

- 统一写到环境变量控制的 runtime root，例如 `CRYPTO_AGENT_REPORT_RUNTIME_ROOT`。
- 将历史输出移到仓库外、`workspace/`、`var/` 或测试 fixture 目录。
- `.gitignore` 应明确忽略 `writer/output/`、`sessions_data/`、生成的 `.docx`、临时 `.json`。

#### 问题 3：缓存文件污染源码树

当前 report 包内存在大量：

```text
__pycache__/
.pytest_cache/
*.pyc
```

这些不应出现在代码目录中。它们不会改变逻辑，但会严重干扰目录阅读和搜索结果。

建议：

- 清理这些缓存目录。
- 在根 `.gitignore` 和包内 `.gitignore` 中确认已经忽略。
- 初学者用 `rg --files -g '!**/__pycache__/**' -g '!**/.pytest_cache/**'` 看文件。

#### 问题 4：状态模型有两套，名字都叫 `ReportState`

目前至少有：

```text
report/state.py
workflows/orchestrator/context/state.py
```

两者都定义 `ReportState`，但字段和 reducer 语义不同：

- `report/state.py` 是顶层 report 图共享状态。
- `orchestrator/context/state.py` 是 orchestrator 上下文工程状态，很多字段使用 `replace` reducer 避免大对象累加。

这在 Python import 中不会冲突，但阅读时非常容易混淆。

建议：

- 可以考虑把顶层命名为 `ReportAgentState`，orchestrator 命名为 `ReportOrchestratorState`。
- 如果暂时不改名，至少在文档和注释里明确两者边界。

#### 问题 5：`orchestrator/graph.py` 单文件过大

`graph.py` 同时包含配置解析、下载链接构造、S3 上传、消息裁剪、生命周期节点、路由函数和 StateGraph 构建。它是主入口没问题，但职责过多。

建议按职责继续拆分：

```text
orchestrator/
├── graph.py              # 只保留节点注册和边
├── nodes.py              # LangGraph node 函数
├── routing.py            # _route_* 函数
├── runtime_config.py     # runtime root、download、S3 配置
└── messages.py           # 消息窗口、tool message 瘦身
```

这样初学者可以先读 `graph.py`，再跳到节点实现。

#### 问题 6：`skills/report-generation/prompts` 与源码中的 prompt/config 分散

报告生成 prompt 主要在：

```text
packages/domain/report/skills/report-generation/prompts/
```

但代码里也有：

```text
workflows/orchestrator/prompts.py
workflows/report_generation/preprocessor/prompts.py
workflows/report_generation/planner/config/
```

这会让读者不确定 prompt 和章节 schema 的权威来源。

建议：

- 保持 `skills/report-generation/prompts` 作为章节 prompt 唯一来源。
- 将 runtime system prompt、router prompt、章节 prompt 的用途分开写在 README。
- 章节结构配置与 prompt 文件命名最好有一张映射表。

#### 问题 7：README 仍是模板说明，已经落后于当前实现

`packages/domain/report/README.md` 仍写着“领域 Agent 项目模板”“deepagents 沙箱技能”等较泛化内容，但当前实际代码已经是复杂的 LangGraph 生命周期报告生成系统。

建议：

- 更新 report README，至少写清楚：入口、主流程、如何跑测试、如何生成报告、运行时目录、常见环境变量。
- 把本文中的“阅读顺序”和“主链路”提炼进去。

#### 问题 8：依赖声明可能不够干净

`packages/domain/report/pyproject.toml` 里有一些值得复核的依赖：

```toml
"fitz>=0.0.1.dev2"
"frontend>=0.0.3"
"tools>=1.0.21"
```

这些包名比较泛，容易引入非预期第三方包；例如很多 PDF 解析场景实际需要的是 `PyMuPDF` 提供的 `fitz` 模块，而不是单独名为 `fitz` 的包。

建议：

- 逐个确认 import 来源和锁文件实际解析结果。
- 避免使用过于泛化的包名，除非确实需要。

#### 问题 9：后端接口对 report 有直接耦合

`apps/backend/src/crypto_agent_backend/api/endpoints.py` 直接导入了 report 包的：

```python
from crypto_agent_domain.report.tools.report_tools.writer_artifact_store_tool import default_writer_output_dir
```

这让通用 backend 和 report domain 有了反向耦合。短期能用，但如果后续有多个 domain 或想单独部署 backend，会增加复杂度。

建议：

- 把下载根目录配置提升为 backend 配置，不直接依赖 report 工具。
- 或在 core/infra 提供统一 artifact download registry。

## 5. 初学者应该怎么读代码

不要从所有文件开始扫。建议按“入口 -> 图 -> 状态 -> 服务 -> 工具 -> 模板/测试”的顺序读。

### 第 0 步：先建立项目地图

先看这些文件：

1. `pyproject.toml`：理解 workspace。
2. `langgraph.json`：理解 LangGraph Studio 入口。
3. `packages/domain/report/pyproject.toml`：理解 report 包如何注册。
4. `packages/core/src/crypto_agent_core/runtime/registry/registry.py`：理解领域智能体如何被发现。
5. `packages/core/src/crypto_agent_core/runtime/services/chat.py`：理解前端消息如何进入 agent。

读完这一步，你只需要知道：report 是一个 domain agent，会被 core registry 加载。

### 第 1 步：读 report 顶层入口

读：

```text
packages/domain/report/src/crypto_agent_domain/report/agent.py
```

重点看：

- `REPORTAgent.name` 和 `description`。
- `router_node()` 怎么判断用户意图。
- `route_to_*` 工具各自代表什么。
- `build_graph()` 里有哪些节点和边。

建议你在纸上画出：

```text
router -> image
router -> qa_problem
router -> orchestrator
```

先不要深入每个子图。

### 第 2 步：读主流程 orchestrator

读：

```text
packages/domain/report/src/crypto_agent_domain/report/workflows/orchestrator/graph.py
```

不要从文件顶部一行行读到文件底部。推荐先跳到最下面看：

- `builder = StateGraph(ReportState)`
- `builder.add_node(...)`
- `builder.add_conditional_edges(...)`
- `orchestrator = builder.compile(...)`

先理解“有哪些阶段”，再回头看每个 node 函数。

重点节点阅读顺序：

1. `_route_start()`：普通编排还是报告生命周期。
2. `load_session_node()`：加载当前会话。
3. `parse_intent_node()`：把用户请求变成生命周期意图。
4. `ingest_materials_node()`：材料入库和抽取。
5. `sync_collected_info_node()`：材料管理结束点。
6. `prepare_generation_context_node()`：生成前准备。
7. `plan_report_node()`：章节规划。
8. `write_chapters_node()`：写章节。
9. `render_report_node()`：渲染 docx。
10. `audit_report_node()`：审计。
11. `publish_report_node()`：发布和下载链接。

### 第 3 步：读状态定义

读：

```text
packages/domain/report/src/crypto_agent_domain/report/state.py
packages/domain/report/src/crypto_agent_domain/report/workflows/orchestrator/context/state.py
packages/domain/report/src/crypto_agent_domain/report/workflows/orchestrator/lifecycle/types.py
```

你要搞清楚三类对象：

- 顶层 `ReportState`：跨 image、qa、orchestrator 的共享状态。
- orchestrator `ReportState`：生命周期和上下文工程状态，很多字段是 replace reducer。
- lifecycle Pydantic model：`ReportSession`、`ReportArtifact`、`ReportOperation`、`UserIntent`、`ServiceResult` 等稳定业务模型。

初学者常见误区是直接看工具实现，却不看 state。对于 LangGraph 项目，state 就是“数据在节点之间怎么流动”的核心。

### 第 4 步：读 service，而不是先读所有工具

读：

```text
packages/domain/report/src/crypto_agent_domain/report/workflows/orchestrator/services/
```

推荐顺序：

1. `material_ingestion.py`
2. `data_collection.py`
3. `planning.py`
4. `chapter_writing.py`
5. `rendering.py`
6. `auditing.py`
7. `publishing.py`

每个 service 只关注一个问题：输入是什么、输出是什么、失败时返回什么 `ServiceResult`。不要一开始纠结 prompt 内容。

### 第 5 步：读底层 report_generation

当你已经知道 lifecycle 的主流程后，再读：

```text
packages/domain/report/src/crypto_agent_domain/report/workflows/report_generation/
```

重点看它为 services 提供了什么：

- `preprocessor/`：怎么抽取关键信息。
- `planner/config/`：报告章节结构和 schema。
- `writer/tools.py`：章节写作工具和 prompt 调用。
- `renderer/tools.py`：docx 模板渲染。
- `prompt_loader.py`：prompt 如何从 skills 目录加载。

这一步不要把它当成当前唯一主流程，而要把它看成“报告生成底层能力库”。

### 第 6 步：读工具系统

读：

```text
packages/domain/report/src/crypto_agent_domain/report/tools/core/
packages/domain/report/src/crypto_agent_domain/report/tools/report_tools/
packages/domain/report/src/crypto_agent_domain/report/tools/__init__.py
```

推荐先看 `tools/__init__.py` 的 `build_default_tool_registry()`，它告诉你默认有哪些工具。再进入某个具体工具目录看：

```text
某工具/
├── tool.py       # 工具实现
├── types.py      # 输入输出模型
└── __init__.py   # 对外导出
```

### 第 7 步：最后看 prompt 和模板

读：

```text
packages/domain/report/skills/report-generation/prompts/
packages/domain/report/src/crypto_agent_domain/report/workflows/report_generation/renderer/templates/
```

这里是报告内容质量的关键，但不是理解代码结构的第一入口。

### 第 8 步：结合测试验证理解

看：

```text
packages/domain/report/tests/
```

特别是：

```text
packages/domain/report/tests/tools/
packages/domain/report/tests/workflows/orchestrator/
```

建议边读边运行相关测试，例如：

```bash
uv run pytest packages/domain/report/tests
```

如果只想看 orchestrator 生命周期相关测试，可以先运行：

```bash
uv run pytest packages/domain/report/tests/workflows/orchestrator
```

## 6. 一条推荐的最短阅读路线

如果你只有半天时间，按这个顺序：

```text
1. packages/domain/report/pyproject.toml
2. packages/core/src/crypto_agent_core/runtime/registry/registry.py
3. packages/domain/report/src/crypto_agent_domain/report/agent.py
4. packages/domain/report/src/crypto_agent_domain/report/workflows/orchestrator/graph.py 底部 builder 部分
5. packages/domain/report/src/crypto_agent_domain/report/workflows/orchestrator/context/state.py
6. packages/domain/report/src/crypto_agent_domain/report/workflows/orchestrator/lifecycle/types.py
7. packages/domain/report/src/crypto_agent_domain/report/workflows/orchestrator/services/material_ingestion.py
8. packages/domain/report/src/crypto_agent_domain/report/workflows/orchestrator/services/chapter_writing.py
9. packages/domain/report/src/crypto_agent_domain/report/workflows/orchestrator/services/rendering.py
10. packages/domain/report/src/crypto_agent_domain/report/tools/__init__.py
```

读完这 10 个点，就能回答：“用户发一段材料后，系统如何抽取、规划、写作、渲染、发布报告”。

## 7. 建议的后续整理优先级

如果要改善目录结构，建议优先级如下：

1. 清理 `__pycache__`、`.pytest_cache`、运行时 `output/`、`sessions_data/`，并加强 `.gitignore`。
2. 更新 `packages/domain/report/README.md`，写清楚当前 orchestrator 生命周期主流程。
3. 给 `workflows/report_generation/` 标注定位：底层能力/兼容层/legacy 三选一。
4. 拆分 `workflows/orchestrator/graph.py`，把配置、路由、节点、消息处理拆到独立文件。
5. 重命名或文档区分两套 `ReportState`。
6. 将 backend 下载逻辑从 report domain 中解耦出来。
7. 复核 `packages/domain/report/pyproject.toml` 里的泛化依赖名。

## 8. 一句话总结

当前 report 智能体的“大方向没错”：顶层 router 分发，orchestrator 管生命周期，services 承载阶段业务，tools 提供可复用能力。但目录里混有新旧链路、运行时产物、缓存文件和重名状态模型，初学者容易迷路。读代码时应先抓入口和图结构，再看状态和 service，最后再深入工具、prompt 与模板。
