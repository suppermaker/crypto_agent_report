# Tool System Phase 5 Vector Runtime Review

日期：2026-04-24

## 结论

本轮继续工具系统 Phase 5，将 `DocumentEmbeddingTool` 底层 DashScope Embeddings 与 Milvus client 收口到统一 runtime/provider：

- `ReportClientProvider.build_document_vector_store_runtime()` 负责创建文档向量化 runtime。
- `ReportVectorStoreRuntime` 封装文本切分、Milvus 写入和查询。
- `DocumentEmbeddingTool` 默认从 `ToolExecutionContext.runtime` 获取 provider；未注入时使用默认 provider。
- `preprocessor/RAG/embedding.py` 保留 `embedding()` / `query()` 兼容入口，但内部只委托 runtime，不再在 import 阶段创建 DashScope/Milvus client。

Codex 本地验证通过；Qwen-Code 已完成只读审查与复核，确认无待修复项。

## 修改范围

- `packages/domain/report/src/crypto_agent_domain/report/tools/runtime/clients/report_clients.py`
  - 新增 `EmbeddingModelSpec`、`MilvusVectorStoreSpec`。
  - 新增 `ReportVectorStoreRuntime`。
  - 新增 `build_dashscope_embedding_model()`、`build_vector_store_runtime()`、`build_document_vector_store_runtime()`。
  - 缺失 `DASHSCOPE_API_KEY` 时显式抛出 `ValueError`。

- `packages/domain/report/src/crypto_agent_domain/report/tools/report_tools/document_embedding_tool/tool.py`
  - 不再 import 旧 `embedding()` 作为默认实现。
  - 默认通过 `context.runtime` 或 `build_default_report_client_provider()` 获取向量化 runtime。
  - 保留 `embedding_func` 注入能力，便于单测和替换实现。

- `packages/domain/report/src/crypto_agent_domain/report/workflows/report_generation/preprocessor/RAG/embedding.py`
  - 改为兼容层。
  - 保留 `embedding()` / `query()` 旧入口。
  - 新代码应直接使用 `ReportClientProvider.build_document_vector_store_runtime()`。

- `packages/domain/report/tests/tools/test_runtime_client_provider.py`
  - 覆盖 embedding spec、vector runtime embed/query、provider 到 vector runtime 的整合链路、缺失 `DASHSCOPE_API_KEY` 的显式失败。

- `packages/domain/report/tests/tools/test_document_embedding_tool.py`
  - 覆盖 `DocumentEmbeddingTool` 在未注入 `embedding_func` 时通过 `context.runtime` 获取 provider。

- `packages/domain/report/src/crypto_agent_domain/report/workflows/orchestrator/docs/工具系统方案/02_工具系统Harness.md`
  - 更新 Phase 5 执行记录与验证结果。

## Codex 验证

执行结果：

```bash
python -m compileall packages/domain/report/src/crypto_agent_domain/report/tools \
  packages/domain/report/src/crypto_agent_domain/report/workflows/orchestrator \
  packages/domain/report/src/crypto_agent_domain/report/workflows/report_generation/preprocessor/RAG/embedding.py \
  packages/domain/report/src/crypto_agent_domain/report/workflows/report_generation/preprocessor/graph.py \
  packages/domain/report/src/crypto_agent_domain/report/workflows/report_generation/writer/graph.py
```

结果：通过。

```bash
uv run pytest packages/domain/report/tests/tools/test_runtime_client_provider.py \
  packages/domain/report/tests/tools/test_document_embedding_tool.py -q
```

结果：`10 passed`。

```bash
uv run pytest packages/domain/report/tests/tools packages/domain/report/tests/workflows/orchestrator -q
```

结果：`37 passed`，存在 3 个既有 Starlette deprecation warnings。

## Qwen-Code Review

Qwen-Code 首轮只读审查认可总体架构，同时提出 3 个关注点：

| Qwen-Code 关注点 | Codex 处理 |
|---|---|
| runtime 导出完整性需要确认 | 已确认并由测试导入覆盖 |
| 默认 provider 在缺失环境变量时应显式失败 | 已在 `_build_embedding_model()` 增加 `ValueError`，并新增测试 |
| 缺少 provider 到 vector runtime 的整合测试 | 已新增 `test_report_client_provider_builds_vector_store_runtime_from_factories` |

Qwen-Code 复核结论：

- runtime 导出完整。
- 缺失 `DASHSCOPE_API_KEY` 时显式抛出 `ValueError`，测试已覆盖。
- provider -> vector runtime 整合链路有单测验证。
- `DocumentEmbeddingTool` 可通过 `context.runtime` 注入 provider。
- 无待修复项。

## 剩余风险

- Phase 5 代码侧已完成；2026-04-25 已补跑真实环境带文件输入的端到端 preprocessor/writer smoke，整体状态 `passed`。
- 复验命令：`uv run python -m crypto_agent_domain.report.workflows.report_generation.harness.smoke_real_inputs --input-path word/1689639379401088.pdf --thread-id smoke_real_20260425 --output-json /tmp/report_smoke_real_20260425.json`。
- 复验结果：`DocumentEmbeddingTool` 通过 DashScope embedding 与 Milvus 本地向量库写入，`failures=[]`；图片 session、writer 批次、writer artifact、分值汇总、上下文工程预算链路均通过。
- 默认 provider 真实创建 DashScope/Milvus runtime 依赖运行环境中的 `DASHSCOPE_API_KEY`、Milvus 相关依赖和本地文件权限；这些属于端到端环境验证范围，不应在单元测试里伪造通过。
