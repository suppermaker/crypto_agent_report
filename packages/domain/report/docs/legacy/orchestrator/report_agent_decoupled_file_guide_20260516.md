# Report 智能体解耦后文件职责说明

本文用通俗的话说明 report 智能体解耦后的目录结构、关键文件职责，以及以后改代码时应该优先看哪里。

核心原则：每个文件只负责一类事情；外部入口、状态字段、writer artifact JSON、docx 渲染结果和原有测试行为保持兼容。

## 1. 总体结构

```text
report/
├── agent.py                         # report 顶层入口，组装 image / orchestrator / qa_problem 三条 workflow
├── state.py                         # report 顶层状态定义
├── routing/                         # 顶层请求分流与报告状态判断
├── tools/                           # 工具系统、工具注册、报告工具、runtime、session
└── workflows/
    ├── image/                       # 图片分析 workflow
    ├── qa_problem/                  # 报告问答/问题处理 workflow
    └── orchestrator/                # 报告生成主 workflow
        ├── agent.py                 # orchestrator 子智能体入口
        ├── graph.py                 # LangGraph 兼容导出入口，不放业务实现
        ├── graph_builder.py         # StateGraph 节点、边和 compile 装配
        ├── runtime_config.py        # 运行配置、路径、下载链接、S3、writer 并发读取
        ├── routing.py               # orchestrator 内部路由判断
        ├── nodes/                   # LangGraph node 适配层
        ├── services/                # 报告生成各业务步骤
        ├── writer/                  # 章节写作专用实现
        ├── context/                 # 上下文工程
        ├── lifecycle/               # 报告生命周期状态、锁和存储
        └── docs/                    # 设计文档和说明文档
```

可以这样理解：

- `agent.py` 是 report 智能体的大门，只决定整体 workflow 怎么接入。
- `routing/` 是顶层分诊台，只判断请求去哪里。
- `tools/` 是工具箱，提供附件、评分、渲染、图片 session、artifact 等能力。
- `orchestrator/` 是报告生成流水线。
- `nodes/` 是 LangGraph 的节点适配层。
- `services/` 是具体业务步骤。
- `writer/` 是章节写作车间。

## 2. 顶层入口与顶层路由

### `report/agent.py`

report 智能体顶层入口。

负责：

- 组装顶层 graph。
- 保留 `image`、`orchestrator`、`qa_problem` 三条子 workflow。
- 对外保持 `REPORTAgent().build_graph()` 使用方式不变。

不应该负责：

- 章节怎么写。
- 材料怎么解析。
- 报告怎么渲染。
- orchestrator 内部怎么流转。

### `report/state.py`

report 顶层状态定义。

只放跨顶层 workflow 共享的状态。某个内部 service 的临时数据，不应该随便放进这里。

### `report/routing/top_router.py`

顶层请求分流。

负责判断用户请求进入哪条子 workflow，例如：

- 图片/附件相关请求进入图片或材料流程。
- 生成报告进入 orchestrator。
- 已有报告问答或编辑进入对应交互流程。

它只判断“去哪儿”，不执行具体业务。

### `report/routing/report_status.py`

集中判断报告状态。

负责判断：

- 报告是否已经生成。
- 材料快照是否完成。
- 是否存在待处理材料。
- 当前是否允许问答或编辑。

这样可以避免报告状态判断散落在多个文件中。

### `report/routing/__init__.py`

顶层 routing 包导出口。

让其他代码可以从统一入口使用顶层路由能力。

## 3. 工具系统与工具注册

### `report/tools/__init__.py`

工具系统对外入口。

继续保留原有导出方式，保证旧代码还能使用 `build_default_tool_registry()` 等入口。

### `report/tools/registries.py`

工具 registry 的集中管理文件。

负责按使用场景提供不同工具集合：

- 默认完整工具集合。
- 材料处理工具集合。
- writer 章节写作工具集合。
- orchestrator 对外公开工具集合。

这样不同流程不用共享一个过大的工具集合，减少误用。

## 4. Report Manifest：报告策略单一事实源

### `report/tools/report_tools/report_manifest/manifest.py`

报告生成策略的单一事实源。

负责集中保存：

- 哪些章节是确定性章节。
- 前端进度里程碑配置。
- writer 默认并发数。

如果要改 writer 默认并发数、确定性章节范围、前端里程碑，优先看这里。

### `report/tools/report_tools/report_manifest/types.py`

manifest 相关数据结构。

用于描述章节策略、里程碑、writer 默认策略等配置长什么样。

### `report/tools/report_tools/report_manifest/__init__.py`

manifest 模块导出口。

## 5. 评分汇总工具与纯算法

### `report/tools/report_tools/score_summary_tool/tool.py`

评分汇总工具入口。

负责接收工具输入、调用计算能力、返回工具输出。

它不应该承载复杂算法细节。

### `report/tools/report_tools/score_summary_tool/algorithms.py`

纯计算算法文件。

只负责根据输入数据算结果，不负责：

- 文件读写。
- 读取环境变量。
- 访问 session。
- 管理并发。
- 调用 runtime 或模型。

### `report/tools/report_tools/score_summary_tool/writer_algorithms.py`

旧路径兼容文件。

过去有代码从这里 import writer 相关算法，因此保留兼容。新核心计算应放在 `algorithms.py`，不要继续往这里堆新业务。

### `report/tools/report_tools/score_summary_tool/chapter_3_calculator.py`

第 3 章专用计算逻辑。

第 3 章计算规则相对独立，所以单独放置，避免污染通用算法。

### `report/tools/report_tools/score_summary_tool/scoring.py`

评分基础逻辑。

用于分数归一化、评分数据组织等基础能力。

### `report/tools/report_tools/score_summary_tool/types.py`

评分工具相关数据结构。

## 6. 附件、图片 session 与 writer artifact 工具

### `report/tools/report_tools/attachment_info_tool/tool.py`

解析用户消息中的附件信息。

负责识别当前消息中的文件、图片、附件字段，并整理成后续材料流程能理解的格式。

### `report/tools/report_tools/attachment_info_tool/types.py`

附件解析结果的数据结构。

### `report/tools/report_tools/image_session_read_tool/tool.py`

读取图片分析 session，并生成 writer 可使用的图片说明文本。

writer 写报告时如果需要引用图片分析结果，会通过这里读取统一图片 session 数据。

### `report/tools/report_tools/writer_artifact_store_tool/tool.py`

writer 中间产物 JSON 的读写工具。

负责初始化、读取、保存章节写作 artifact。默认目录已收敛到 orchestrator 输出目录，不再指向旧 `workflows/report_generation/`。

## 7. Orchestrator 的 LangGraph 结构

### `report/workflows/orchestrator/agent.py`

orchestrator 子智能体入口。

顶层 report agent 会把报告生成相关请求交给这里暴露的 orchestrator。

### `report/workflows/orchestrator/graph.py`

LangGraph 的稳定兼容导出入口。

现在它应该只做这些事：

- 导出 `orchestrator`。
- 导出 `agent`。
- 导出 `build_orchestrator_graph()`。
- 兼容转发少量旧测试或旧调用方还在 import 的辅助入口。

它不应该再放：

- 大量 node 函数。
- service 调用细节。
- 路由判断。
- runtime/env/path 配置。
- 下载链接或 S3 逻辑。
- 章节写作、材料处理、渲染发布业务。

当前目标状态是：`graph.py` 是很薄的入口文件，而不是 1000 多行的大业务文件。

### `report/workflows/orchestrator/graph_builder.py`

真正装配 LangGraph 的文件。

负责：

- 创建 `StateGraph`。
- 注册节点。
- 注册普通边。
- 注册条件边。
- compile 成 `report_orchestrator`。

如果要调整流程顺序、增加节点、删除节点、修改节点之间的跳转关系，优先看这里。

### `report/workflows/orchestrator/runtime_config.py`

orchestrator 运行时配置中心。

负责：

- 读取 `configurable`。
- 读取环境变量。
- 解析 runtime root、writer output、render output、lifecycle root。
- 管理模板根目录。
- 构造下载链接。
- 构造 S3 下载引用。
- 读取 writer 最大并发数。
- 做路径安全校验。

凡是和运行目录、下载链接、S3、配置优先级有关的问题，优先看这里。

### `report/workflows/orchestrator/routing.py`

orchestrator 内部路由判断。

负责判断流程下一步去哪里，例如：

- 是否进入 lifecycle 分支。
- 是否进入材料处理。
- 是否进入报告生成。
- 是否进入已有报告上下文读取。
- 是否进入编辑计划。
- lifecycle 失败后是否结束。

它只返回路由结果，不调用具体 service。

### `report/workflows/orchestrator/tools.py`

orchestrator 内部工具装配。

用于给 orchestrator 准备自己需要的工具，而不是直接依赖全量工具集合。

### `report/workflows/orchestrator/prompts.py`

orchestrator 相关提示词入口。

用于集中管理流程中需要的系统提示词。

## 8. Orchestrator Nodes：LangGraph 节点适配层

节点层的职责是：把 `state/config` 转换成 service 输入，再把 service 输出转换成 LangGraph state patch。

节点不应该重新承载大量底层业务；具体业务仍放在 `services/`、`writer/`、`tools/` 中。

### `report/workflows/orchestrator/nodes/base.py`

节点共用能力。

负责：

- 发送进度消息。
- 格式化失败消息。
- 调用上下文感知 agent。
- 准备上下文 buffer。
- 读取当前 session 和用户意图。
- 提供旧测试需要的上下文工程入口。

### `report/workflows/orchestrator/nodes/session_nodes.py`

session 和用户意图前置节点。

负责加载报告会话、确认 thread/user 信息，并把明确的生命周期意图整理进 state。

### `report/workflows/orchestrator/nodes/material_nodes.py`

材料处理节点。

负责：

- 解析上传文件和附件正文。
- 准备结构化抽取输入。
- 调用材料接入服务。
- 把抽取结果同步到数据收集系统。

### `report/workflows/orchestrator/nodes/generation_nodes.py`

报告生成链路节点。

负责：

- 读取已确认的报告数据。
- 生成章节计划。
- 调用 writer 写章节。
- 调用渲染服务生成 docx。
- 调用审核服务检查报告。

### `report/workflows/orchestrator/nodes/publish_nodes.py`

报告发布节点。

负责把最终报告路径、下载链接、版本信息、前端消息整理成发布结果。

### `report/workflows/orchestrator/nodes/interaction_nodes.py`

已有报告交互节点。

负责读取已有报告上下文、生成编辑计划、记录章节 patch 计划等。

## 9. Orchestrator Services：业务步骤层

service 层可以理解成报告生成流水线中的每个工位。它们负责具体业务，不关心 LangGraph 怎么连边。

### `report/workflows/orchestrator/services/chapter_writing.py`

章节写作服务兼容门面。

外部仍从这里调用章节写作能力，但真实实现已经拆到 `writer/` 目录。

### `report/workflows/orchestrator/services/material_ingestion.py`

材料接入服务。

负责把用户材料整理成报告生成可用的材料状态和结构化信息。

### `report/workflows/orchestrator/services/material_source_resolution.py`

材料来源识别服务。

负责判断材料来自附件、历史上下文、显式配置还是其他来源。

### `report/workflows/orchestrator/services/file_resolution.py`

文件解析服务。

负责把文件引用、附件字段或 OpenWebUI 文件信息解析成可用正文和元信息。

### `report/workflows/orchestrator/services/data_collection.py`

数据收集服务。

负责保存和读取已抽取、已确认的报告数据。

### `report/workflows/orchestrator/services/planning.py`

报告规划服务。

负责生成报告章节计划、章节规格和依赖关系。

### `report/workflows/orchestrator/services/rendering.py`

报告渲染服务。

负责把 writer artifact、模板变量、图片引用等内容渲染成最终 docx。

### `report/workflows/orchestrator/services/auditing.py`

报告审核服务。

负责检查报告产物是否完整、关键字段是否满足要求。

### `report/workflows/orchestrator/services/publishing.py`

报告发布服务。

负责生成报告版本、保存 artifact 索引、提供最终下载信息。

### `report/workflows/orchestrator/services/report_editing.py`

报告编辑服务。

用于已有报告的编辑计划和章节 patch 相关能力。

## 10. Writer：章节写作车间

`writer/` 是章节写作的真实实现目录。它把过去集中在一个大 service 里的能力拆成多个职责明确的小模块。

### `report/workflows/orchestrator/writer/service_facade.py`

writer 内部总入口。

负责串联调度、上下文准备、确定性章节、大模型章节、artifact 保存和进度上报。

### `report/workflows/orchestrator/writer/scheduler.py`

章节调度器。

负责批次、并发、依赖阻塞和失败传播。

### `report/workflows/orchestrator/writer/context_builder.py`

章节上下文构建器。

负责准备章节写作所需的关键材料、依赖章节内容、图片 session 文本等。

### `report/workflows/orchestrator/writer/deterministic.py`

确定性章节生成。

负责不依赖大模型、根据固定算法和结构化数据生成的章节。

### `report/workflows/orchestrator/writer/llm_generator.py`

大模型章节生成。

负责组织提示词、调用模型、解析模型返回 JSON、处理模型生成错误。

### `report/workflows/orchestrator/writer/artifact_repository.py`

writer artifact 仓储。

负责章节 JSON 的初始化、读取、更新和保存。

### `report/workflows/orchestrator/writer/progress.py`

writer 进度上报。

负责把章节完成情况转换成前端能理解的进度消息和里程碑。

### `report/workflows/orchestrator/writer/errors.py`

writer 错误定义。

负责统一表达章节写作失败原因和失败详情。

### `report/workflows/orchestrator/writer/__init__.py`

writer 模块导出口。

## 11. 上下文工程模块

### `report/workflows/orchestrator/context/state.py`

上下文工程状态定义。

### `report/workflows/orchestrator/context/snapshot.py`

上下文快照能力。

用于记录某一时刻整理好的材料和上下文摘要。

### `report/workflows/orchestrator/context/ctx_builder.py`

上下文构建能力。

把材料、历史信息、结构化结果整理成模型或节点可使用的上下文文本。

### `report/workflows/orchestrator/context/artifact_store.py`

上下文产物存储。

用于保存较大的工具结果或上下文产物。

### `report/workflows/orchestrator/context/__init__.py`

上下文模块导出口。

## 12. 生命周期模块

生命周期模块负责控制一份报告从开始到结束的状态变化。

### `report/workflows/orchestrator/lifecycle/types.py`

生命周期相关数据结构，例如 session、intent、service result、artifact 状态等。

### `report/workflows/orchestrator/lifecycle/store.py`

生命周期状态和 artifact 索引的存储。

### `report/workflows/orchestrator/lifecycle/locks.py`

生命周期锁，避免同一个报告任务被多个流程同时写。

### `report/workflows/orchestrator/lifecycle/gates.py`

生命周期关卡判断。

用于判断当前阶段是否允许继续。

### `report/workflows/orchestrator/lifecycle/ids.py`

生命周期 id 生成和处理。

### `report/workflows/orchestrator/lifecycle/constants.py`

生命周期常量。

### `report/workflows/orchestrator/lifecycle/errors.py`

生命周期错误定义。

### `report/workflows/orchestrator/lifecycle/__init__.py`

生命周期模块导出口。

## 13. 其他报告工具目录

### `report/tools/report_tools/report_schema/`

报告章节、字段和最终 JSON 结构定义。

### `report/tools/report_tools/report_prompt_loader/`

报告提示词加载。

### `report/tools/report_tools/report_rendering/`

报告渲染工具和 docx 模板。

### `report/tools/report_tools/report_audit/`

报告结构或内容审计能力。

### `report/tools/report_tools/report_preprocessor/`

报告生成前的数据预处理能力。

### `report/tools/report_tools/document_embedding_tool/`

文档嵌入和向量化能力。

### `report/tools/report_tools/dependency_context_tool/`

章节依赖上下文读取和格式化能力。

### `report/tools/report_tools/core_info_chapter_map_tool/`

核心信息到章节的映射能力。

## 14. 常见修改入口

如果要改 writer 默认并发数：

- 优先看 `report/tools/report_tools/report_manifest/manifest.py`。
- 配置读取逻辑看 `report/workflows/orchestrator/runtime_config.py`。

如果要改哪些章节是确定性生成：

- 优先看 `report/tools/report_tools/report_manifest/manifest.py`。
- 具体生成看 `report/workflows/orchestrator/writer/deterministic.py`。

如果要改章节并发调度、依赖阻塞、失败传播：

- 看 `report/workflows/orchestrator/writer/scheduler.py`。

如果要改大模型章节生成：

- 看 `report/workflows/orchestrator/writer/llm_generator.py`。

如果要改章节 artifact 保存：

- 看 `report/workflows/orchestrator/writer/artifact_repository.py`。
- 同时确认 writer artifact JSON 结构不变。

如果要改章节写作进度：

- 看 `report/workflows/orchestrator/writer/progress.py`。
- 里程碑配置看 `report/tools/report_tools/report_manifest/manifest.py`。

如果要改顶层请求分流：

- 看 `report/routing/top_router.py`。
- 报告状态判断看 `report/routing/report_status.py`。

如果要改 orchestrator 内部流程跳转：

- 路由判断看 `report/workflows/orchestrator/routing.py`。
- 节点连线看 `report/workflows/orchestrator/graph_builder.py`。

如果要改某个 LangGraph 节点做什么：

- 看 `report/workflows/orchestrator/nodes/` 下对应文件。
- 不要把 service 业务逻辑重新堆进 `graph.py`。

如果要改运行目录、模板目录、下载链接或 S3：

- 看 `report/workflows/orchestrator/runtime_config.py`。

如果要改工具集合：

- 看 `report/tools/registries.py`。

如果要改评分或确定性计算算法：

- 看 `report/tools/report_tools/score_summary_tool/algorithms.py`。
- 章节专用计算看对应专门文件。

如果要改最终 docx 渲染：

- 业务入口看 `report/workflows/orchestrator/services/rendering.py`。
- 模板和渲染细节看 `report/tools/report_tools/report_rendering/`。

## 15. 维护原则

1. `graph.py` 只做 LangGraph 稳定入口和兼容导出，不放节点实现和业务逻辑。
2. `graph_builder.py` 只负责 StateGraph 装配，不写具体业务。
3. `routing.py` 只判断流向，不调用具体 service。
4. `nodes/` 只做 state/config/service 适配，不重新变成业务大文件。
5. `services/` 承担业务步骤，保持输入输出模型稳定。
6. `writer/` 内部每个文件只负责一个明确职责，不把实现重新堆回 `chapter_writing.py`。
7. `manifest.py` 是报告策略单一事实源，不要在多个文件重复写同一份策略。
8. `algorithms.py` 只放纯计算，不加入文件读写、环境变量、session、runtime 或并发控制。
9. 不要恢复 `workflows/report_generation/` 旧目录。
10. 任何改动都必须保持原有外部入口、artifact JSON 结构、模板渲染结果和测试行为兼容。
11. 不引入降级处理、fallback、hack、heuristic、本地稳定化 patch 或不忠实的后处理。

## 16. 当前架构保护

当前已有架构保护测试覆盖这些边界：

- `graph.py` 不应再定义大量函数或类。
- `graph_builder.py`、`runtime_config.py`、`routing.py`、`nodes/` 必须存在。
- `score_summary_tool/algorithms.py` 不能依赖 runtime/env/path IO/threading。
- `workflows/report_generation/` 不能被恢复，也不能在 Python 代码里重新引用。

对应测试文件：

```text
packages/domain/report/tests/workflows/orchestrator/test_architecture_boundaries.py
```
