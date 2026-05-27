# Report Generation Real Input Smoke

## 范围

本轮实现并运行真实输入 smoke harness：

```bash
uv run python -m crypto_agent_domain.report.workflows.report_generation.harness.smoke_real_inputs \
  --input-path word/1689639379401088.pdf \
  --thread-id smoke_real \
  --output-json /tmp/report_smoke_real.json
```

## 2026-04-24 结果

总体状态：`blocked`

阻塞点：

- `document_embedding`
- DashScope/Model Studio 返回 `Arrearage / overdue-payment`
- 错误语义：账户状态异常或欠费，服务端拒绝 embedding 请求

已通过步骤：

- 真实输入文件读取：`word/1689639379401088.pdf`
- `AttachmentInfoTool` 附件解析
- `ImageSessionReadTool` 图片 session 读取
- `DependencyContextTool` writer 批次构造
- `WriterArtifactStoreTool` writer 产物初始化、保存、读取
- `ScoreSummaryTool` 确定性章节汇总
- 上下文工程 snapshot / summaries / ctx_buffer 预算链路
- 默认报告计划加载

## 本地链路验证

跳过外部向量化时运行：

```bash
uv run python -m crypto_agent_domain.report.workflows.report_generation.harness.smoke_real_inputs \
  --input-path word/1689639379401088.pdf \
  --thread-id smoke_local \
  --skip-external \
  --output-json /tmp/report_smoke_local.json
```

该模式除 `document_embedding` 被显式标记为 blocked 外，其余步骤均通过。

## 结论

工具系统与上下文工程代码侧 smoke harness 已落地。Phase 5 的最终“真实环境端到端通过”当前被外部账户状态阻塞，不是本地代码链路错误。

---

## 2026-04-25 真实外部复验

DashScope/Model Studio 账户恢复后，重新运行真实外部模式：

```bash
uv run python -m crypto_agent_domain.report.workflows.report_generation.harness.smoke_real_inputs \
  --input-path word/1689639379401088.pdf \
  --thread-id smoke_real_20260425 \
  --output-json /tmp/report_smoke_real_20260425.json
```

总体状态：`passed`

通过步骤：

- 真实输入文件读取：`word/1689639379401088.pdf`
- `AttachmentInfoTool` 附件解析
- `DocumentEmbeddingTool` DashScope 文档向量化
- Milvus 本地向量库写入：`packages/domain/report/src/crypto_agent_domain/report/workflows/report_generation/preprocessor/data/168963937940.db`
- `ImageSessionReadTool` 图片 session 读取
- `DependencyContextTool` writer 批次构造
- `WriterArtifactStoreTool` writer 产物初始化、保存、读取
- `ScoreSummaryTool` 确定性章节汇总
- 上下文工程 snapshot / summaries / ctx_buffer 预算链路
- 默认报告计划加载

关键结果：

```json
{
  "status": "passed",
  "thread_id": "smoke_real_20260425",
  "document_embedding": {
    "status": "passed",
    "embedded_files": [
      {
        "file_id": "1689639379401088",
        "uri": "packages/domain/report/src/crypto_agent_domain/report/workflows/report_generation/preprocessor/data/168963937940.db"
      }
    ],
    "failures": []
  }
}
```

运行期间 Milvus 打印 `AsyncMilvusClient` 无运行事件循环 warning；本 harness 使用同步向量库链路，`document_embedding` 最终状态为 `passed`，该 warning 不影响本次 Phase 5 验收。

## 2026-04-25 结论

Phase 5 的真实环境端到端 smoke 已通过。此前 `Arrearage / overdue-payment` 阻塞项已解除，工具系统 session/runtime/client 统一任务可以按 Harness 标记为 `已通过`。
