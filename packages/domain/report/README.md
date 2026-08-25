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
- `assets/prompts/` 与 `assets/templates/` 是运行时 prompt 和 docx 模板的唯一包内资产来源。

## Runtime Layout

报告生命周期唯一入口是 `workflows/report_lifecycle`。领域实现、工具能力和外部集成分别从 `domain`、`capabilities` 和 `integrations` 导入，不再保留旧路径 re-export 包。

## Development

```bash
uv run pytest packages/domain/report/tests -q
uv build --package crypto-agent-report
```
