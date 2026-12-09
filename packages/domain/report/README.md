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
- 材料字段提取使用 `text-extraction/v2`：保留 OpenWebUI `data.content` 与用户消息的来源边界，按 24 个 schema 字段组执行 Dense+BM25+RRF 候选召回，再由 `qwen3-max` 每组一次抽取。每个接受字段必须携带可在原文中精确复验的字符级 quote；未知字段、伪造证据和无效类型按字段拒绝并记录问题，检索、模型或组输出失败阻断本次版本，不执行 JSON 修复或旧算法回退。
- 相同材料集合的抽取 corpus 由来源内容、分段、embedding、sparse tokenizer 和 schema 版本共同标识。冲突值只按显式材料版本关系裁决；等权冲突保留为 `conflicted`，不进入正式报告字段。
- corpus、活动证据、结构化 snapshot、附件集合和材料派生字段由同一个 `MaterialRevision` 原子激活；空附件版本可显式撤销旧材料，Writer 只读取当前活动 revision。
- `assets/prompts/` 与 `assets/templates/` 是运行时 prompt 和 docx 模板的唯一包内资产来源。
- 章节 Skill 放在 `assets/skills/<name>/SKILL.md`。Writer 先读取目录中 Skill 的 `name` 与 `description`，再按 `ChapterSchema.skill_name` 匹配并加载正文。第六章风险分析使用 `report-risk-analysis`，量化评分仍由既有计算逻辑完成。

`REPORTAgent.capability_manifest` 以结构化形式声明 manifest/Agent 版本、输入类型、
支持操作、运行权限和输出类型；核心 `AgentRegistry.capability_manifests()` 可直接读取，
主路由和管理界面无需解析自然语言 `description`。

题库检索通过 `REPORT_QA_RETRIEVAL_BACKEND` 显式选择后端：仓库默认配置为
`vector`；仅在明确需要读取仓库内题库文档时设置为 `files`。向量库、
embedding 或 reranker 失败时会返回明确错误，不会静默切换检索算法。

在线数据收集写入使用单次原子批量接口。默认路径为
`/collection/saveAtomic`，可通过运行时配置 `data_collection_atomic_save_path`
修改；服务端必须在一个事务中提交请求体的 `report` 与 `measured`，并以
`transactionKey` 保证重试幂等。旧的两个独立保存接口不再用于写入。

测评对象必须来自结构化字段 `dSystemAssetPhysicalEnvironment`、
`dSystemAssetCriticalBusinessApplications`、`dSystemAssetNetworkChannels`、
`dSystemAssetApplicationUsers`、`dSystemAssetSystemImportantData` 等，或直接提供
`assessment_object_registry`。系统不会再从“主要功能”“服务器部署”等自由文本中
用关键词猜测测评对象。历史快照若只有 `bSystemName`/`系统名称`，会迁移出应用对象；
缺少的新增对象集合保持为空，并在后续重新摄取材料时由结构化抽取补齐。

## Runtime Layout

报告生命周期唯一入口是 `workflows/report_lifecycle`。领域实现、工具能力和外部集成分别从 `domain`、`capabilities` 和 `integrations` 导入，不再保留旧路径 re-export 包。

## MCP Server

The report domain exposes its existing lifecycle through an MCP stdio server. MCP is only a protocol adapter: material ingestion and report generation still run through `workflows/report_lifecycle`, including identity checks, evidence gates, audit, and publication controls.

Available tools and resources:

- `get_report_status(thread_id)`: read the active material and report version status.
- `submit_report_materials(thread_id, material_text)`: extract and index user-supplied material.
- `generate_report(thread_id, instruction)`: generate, audit, render, and publish from the active material revision.
- `report://{thread_id}/status`: read-only JSON status resource.

The stdio process is scoped to one authenticated tenant and user. The model cannot select identity through tool arguments.

```bash
export CRYPTO_AGENT_MCP_TENANT_ID=tenant-a
export CRYPTO_AGENT_MCP_USER_ID=user-a
export CRYPTO_AGENT_REPORT_RUNTIME_ROOT=/persistent/report-runtime
uv run --frozen crypto-agent-report-mcp
```

Example MCP host configuration:

```json
{
  "mcpServers": {
    "crypto-agent-report": {
      "command": "/path/to/CryptoAgent_QingDao/.venv/bin/crypto-agent-report-mcp",
      "env": {
        "CRYPTO_AGENT_MCP_TENANT_ID": "tenant-a",
        "CRYPTO_AGENT_MCP_USER_ID": "user-a",
        "CRYPTO_AGENT_REPORT_RUNTIME_ROOT": "/persistent/report-runtime"
      }
    }
  }
}
```

## Jev Decision Shadow

The top-level report router can call the official TypeSafe AI Jev System One API in shadow mode. Jev evaluates a minimized state and returns a typed `choice`, confirmation `noul`, and risk `score`; the existing Qwen router and deterministic business gates remain authoritative until routing evaluation is complete.

The integration uses the official HTTP protocol directly (`POST /v1/systemone`) because the current `typesafe-sdk` release requires Pydantic 2.12 or newer while this project is pinned below 2.12. The API key remains server-side and is never accepted from chat or MCP tool arguments.

```bash
export TYPESAFE_API_KEY=tsf_xxx
export TYPESAFE_DEFAULT_MODEL=jev-latest
export REPORT_JEV_SHADOW_MODE=true
export REPORT_JEV_TIMEOUT_SECONDS=3
export REPORT_JEV_MAX_RETRIES=2
export REPORT_JEV_BACKOFF_SECONDS=0.25
```

Shadow observations are stored in `jev_shadow_observation` and include status, typed decision, confidence, risk, latency, and request ID. Requests with uploaded files, real image payloads, long text, or material markers such as system names, IP addresses, password products, and assessment objects are handled locally and are not sent to Jev.

## Runtime Controls

### Production Writer storage

Configure `CRYPTO_AGENT_REPORT_WRITER_STORAGE=postgres` and `CRYPTO_AGENT_REPORT_LIFECYCLE_STORAGE=postgres`. Supply `CRYPTO_AGENT_REPORT_DATABASE_URL` through the deployment secret store and apply the schema once with the migration role before starting workers.

```text
uv run python -m crypto_agent_domain.report.integrations.postgres_writer_store
```

The deployment must provide PostgreSQL's client library for Psycopg. Use the same database and shared Linux/POSIX `CRYPTO_AGENT_REPORT_RUNTIME_ROOT` across workers. PostgreSQL stores lifecycle sessions, material snapshots, facts and report version metadata, along with Writer runs. The Writer commits each chapter's progress, payload and evidence to the database and seals the full structured manuscript there. Rendering, audit and publishing load that snapshot by the trusted session identity and writer run ID. The database stores ordered JSON for the manuscript because DOCX rendering merges chapter fields in order.

A new generate request with equivalent material, chapter plan, writer configuration and parent report version reuses the same run. It skips completed chapters and retries failed or interrupted ones. A concurrent worker receives an explicit busy error. The MCP report status returns the latest run, chapter progress and retry counts. Increment `CRYPTO_AGENT_REPORT_WRITER_REVISION` when deployed prompts, Skill instructions, or model configuration become incompatible with partially generated reports.

For an existing tenant-scoped deployment, stop the Report workers, back up the database and runtime volume, and import existing state before changing the lifecycle storage mode. The importer retains the file copy and rejects a database row with different content. Run it from the repository root.

```text
uv run python scripts/data_pipelines/report_memory/migrate_postgres.py --runtime-root /persistent/report-runtime
```

Back up PostgreSQL, the shared runtime volume, and configured object storage together. DOCX artifacts use the Report's versioned shared-volume snapshots and optional S3 delivery. The runtime volume also holds derived indexes, download registrations and the POSIX lifecycle locks. Historical file-mode report snapshots can be read as a base for incremental generation. Retain the database secret while PostgreSQL versions or writer runs are live so namespace deletion can purge them.

- Publication requires a passed integrity, consistency, and evidence-coverage audit. Missing required chapter evidence blocks publication.
- Chapter evidence retrieval defaults to `hybrid` and requires v2 indexes whose manifest contains immutable segment text. `vector` is an explicit compatibility/test mode; no automatic fallback is performed.
- `ToolExecutionContext` supports `tool_timeout_seconds`, `max_tool_calls`, and optional `idempotency_key`. Read-only calls are deduplicated per executor and identity/version scope; side effects are deduplicated only when a caller supplies an idempotency key.
- Context budgeting uses the documented `utf8-bytes-ceil-div-3/v1` conservative estimator when provider tokenization is unavailable. Configure `report_context_window_tokens` and `report_output_reserve_tokens`; memory facts are selected as complete records and are never partially truncated; omitted records are declared in the prompt.
- Writer usage events record model, status, latency, provider usage when present, and explicit estimates otherwise. Configure `report_max_model_calls`, `report_max_total_tokens`, and optional `writer_llm_routes`; budget excess fails explicitly and never triggers silent model switching.

## Development

```bash
uv run pytest packages/domain/report/tests -q
uv build --package crypto-agent-report
```

材料抽取的确定性合成评测与单组真实外部 smoke：

```bash
PYTHONPATH=packages/domain/report/src uv run python packages/domain/report/evals/material_extraction_synthetic.py
uv run python -m crypto_agent_domain.report.workflows.report_lifecycle.harness.smoke_real_inputs \
  --input-path packages/domain/report/README.md --thread-id smoke_v2
```

可通过 `RunnableConfig.configurable.material_extraction_config` 覆盖 Top-K、RRF 和上下文预算；
pipeline、schema、prompt、模型、embedding、tokenizer、index 和 segmentation 版本均绑定当前实际实现，
不接受调用方伪造版本。显式跨轮更正通过 `user_message_id` 和
`material_source_supersedes={"新来源ref": "旧来源ref"}` 表达，不根据自然语言关键词猜测。

## Evidence-grounded pilot

当前实现还提供一条与生产输入隔离的真实材料评测链：

- `domain/document_elements/` 保留 DOCX 正文/表格交错顺序、物理单元格坐标、合并关系、图片/OLE relationship 和稳定元素 ID；
- `domain/material_extraction/quality.py` 输出字段级 `supported/missing/conflicted/ambiguous/rejected` 质量报告，材料缺失不会被误报为系统失败；
- `domain/pipeline_snapshot/` 为材料 revision 保存来源 hash、schema/prompt/model/embedding/分段/检索配置，并支持 snapshot 校验与 diff；
- `evals/real_material_benchmark.py` 固定 25 个 pilot 字段，强制最终报告只能作为 `gold_reference`，禁止进入 extraction input；
- `evals/run_real_material_pilot.py` 可在外部模型配置有效时运行真实 Embedding + structured extraction，并生成待人工复核的 prediction/review queue。

真实材料路径、标注文件和模型输出应放在仓库外或 gitignored 目录。最终报告不能加入向量库、Prompt 或 few-shot 输入；它只能用于人工回查和离线 gold 标注。

示例命令：

```bash
PYTHONPATH=packages/domain/report/src:packages/domain/report \
uv run python -m evals.real_material_benchmark inventory \
  --config /private/report-benchmark.json --output /private/inventory.json

PYTHONPATH=packages/domain/report/src:packages/domain/report \
uv run python -m evals.real_material_benchmark review-queue \
  --config /private/report-benchmark.json \
  --predictions /private/predictions.json \
  --output /private/review-queue.json

PYTHONPATH=packages/domain/report/src:packages/domain/report \
uv run python -m evals.real_material_benchmark evaluate \
  --config /private/report-benchmark.json \
  --gold /private/annotations-reviewed.json \
  --predictions /private/predictions.json \
  --output /private/metrics.json
```
