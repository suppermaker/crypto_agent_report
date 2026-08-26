# REPORT Agent

密评报告生成专家。

## Production Entry

当前生产入口为：

```text
REPORTAgent -> orchestration -> workflows/report_lifecycle | workflows/image | workflows/qa_problem
```

- `agent.py` 只负责装配顶层 `StateGraph`，对外 Agent 名称和顶层节点名保持不变。
- `orchestration/` 负责顶层调度、route tools、路由 prompt 和报告状态门禁。
- `workflows/report_lifecycle/` 负责报告材料提取、生成、渲染、审核和发布生命周期。
- `domain/` 放报告领域模型、规则、纯算法和 prompt/template 资产加载。
- `capabilities/` 放可注册工具能力的工具壳和 Pydantic I/O。
- `integrations/` 放外部 client、runtime provider 和 LLM retry。
- 报告材料在摄取阶段建立向量索引；事实型章节在每个 Writer 批次开始前检索当前材料快照，并将证据来源写入报告版本。
- `assets/prompts/` 与 `assets/templates/` 是运行时 prompt 和 docx 模板的唯一包内资产来源。

`REPORTAgent.capability_manifest` 以结构化形式声明 manifest/Agent 版本、输入类型、
支持操作、运行权限和输出类型；核心 `AgentRegistry.capability_manifests()` 可直接读取，
主路由和管理界面无需解析自然语言 `description`。

题库检索通过 `REPORT_QA_RETRIEVAL_BACKEND` 显式选择后端：仓库默认配置为
`vector`；仅在明确需要读取仓库内题库文档时设置为 `files`。向量库、
embedding 或 reranker 失败时会返回明确错误，不会静默切换检索算法。

测评对象必须来自结构化字段 `dSystemAssetPhysicalEnvironment`、
`dSystemAssetCriticalBusinessApplications`、`dSystemAssetNetworkChannels`、
`dSystemAssetApplicationUsers`、`dSystemAssetSystemImportantData` 等，或直接提供
`assessment_object_registry`。系统不会再从“主要功能”“服务器部署”等自由文本中
用关键词猜测测评对象。历史快照若只有 `bSystemName`/`系统名称`，会迁移出应用对象；
缺少的新增对象集合保持为空，并在后续重新摄取材料时由结构化抽取补齐。

## Runtime Layout

报告生命周期唯一入口是 `workflows/report_lifecycle`。领域实现、工具能力和外部集成分别从 `domain`、`capabilities` 和 `integrations` 导入，不再保留旧路径 re-export 包。

## Development

```bash
uv run pytest packages/domain/report/tests -q
uv build --package crypto-agent-report
```
