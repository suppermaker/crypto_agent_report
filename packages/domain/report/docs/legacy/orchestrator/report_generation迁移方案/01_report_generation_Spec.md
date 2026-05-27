# report_generation 迁移 Spec v2

日期：2026-05-06

> 本 Spec 描述 `workflows/report_generation` 迁移工作 v2 的目标与现状对照。v1 的最终目标——删除 `report_generation` 目录——仍然成立，但 v1 假设的迁移进度与当前代码不符，因此本版按 2026-05-06 实际扫描结果重排目标、约束和边界。
>
> 控制面归 `workflows/orchestrator`，可复用能力归 `report/tools/report_tools`，运行产物归配置化 runtime output / session store。报告生成生命周期由 7 个 service 协作完成（材料入库、数据收集、规划、写作、渲染、审核、发布）。

---

## 1. v2 立项理由

v1 写于 2026-04-30，把迁移描述为接近完成，但 2026-05-06 扫描显示：

- `workflows/report_generation/` **目录仍然完整存在**：`auditor/`、`harness/`、`planner/`、`preprocessor/`、`prompt_loader.py`、`registry/`、`renderer/`、`writer/` 全部在位。
- v1 设想的工具层新模块——`report_schema/`、`report_prompt_loader/`、`report_rendering/`、`report_audit/`——**一个都没创建**；`tools/report_tools/` 当前只有 `attachment_info_tool/`、`core_info_chapter_map_tool/`、`dependency_context_tool/`、`document_embedding_tool/`、`image_session_read_tool/`、`score_summary_tool/`、`structured_info_extract_tool/`、`writer_artifact_store_tool/` 八项。
- `orchestrator/services/` 实际有 7 个服务（**多出一个 v1 未提到的 `DataCollectionService`**），并且 5 个服务 + `graph.py` + 2 个工具仍在 import 旧 `workflows.report_generation` 模块。
- `orchestrator/harness/` 只有 `smoke_report_lifecycle.py`，v1 假设的 `smoke_real_inputs.py` 不存在。
- 渲染服务 `DEFAULT_TEMPLATE_PATH` 与 `DEFAULT_RENDER_OUTPUT_DIR` 仍指向 `workflows/report_generation/renderer/...`。

因此：v2 把 v1 的"接近完成"改回"进行中"，把 `DataCollectionService` 纳入控制面，并把硬闸门时间表向后推。

---

## 2. 当前问题清单

| # | 问题 | 当前证据（2026-05-06） | 影响 |
|---|---|---|---|
| P1 | `orchestrator/services/*` 仍直接 import `workflows.report_generation` | `services/planning.py`（planner config）、`services/chapter_writing.py`（prompt loader）、`services/rendering.py`（renderer.tools + 默认模板/输出根）、`services/auditing.py`（auditor.tools）、`services/data_collection.py`（preprocessor.info） | 删除旧目录会立刻破坏报告生成链路 |
| P2 | `graph.py` 仍直接 import 旧 preprocessor 与 prompt_loader | `graph.py:18-20` 引用 `report_generation.preprocessor.schemas`、`report_generation.preprocessor.utils`、`report_generation.prompt_loader` | 控制面层未与旧 workflow 解耦 |
| P3 | 工具层仍反向依赖旧 workflow | `tools/report_tools/dependency_context_tool/tool.py:8` 引用 `planner.config.schema.get_schema`；`tools/report_tools/score_summary_tool/tool.py:48` 引用 `writer.tools` | 工具系统未稳定为独立能力层 |
| P4 | 默认运行产物路径仍指向源码目录 | `services/rendering.py` 的 `DEFAULT_TEMPLATE_PATH`、`DEFAULT_RENDER_OUTPUT_DIR`；`graph.py` 的 `DEFAULT_TEMPLATE_ROOT` | 删除旧目录与部署打包会受影响 |
| P5 | 工具层"目标新模块"未创建 | `tools/report_tools/` 没有 `report_schema/`、`report_prompt_loader/`、`report_rendering/`、`report_audit/` 子目录 | v1 描述的迁移落点不存在 |
| P6 | 真实输入 smoke 入口缺失 | `orchestrator/harness/` 只有 `smoke_report_lifecycle.py`，使用 mock 数据；旧 `report_generation/harness/smoke_real_inputs.py` 仍存在并阻碍目录删除 | 没有 orchestrator 完整生成基准，删除旧目录无对照 |
| P7 | `DataCollectionService` 未在 v1 中规划 | `services/data_collection.py` 实现了 in-session / online 双源数据收集；`graph.py` 的 `sync_collected_info_node` 与 `prepare_generation_context_node` 依赖它；v1 类图、时序图、接口定义都未涵盖 | 文档与代码控制面拓扑不一致 |
| P8 | 旧目录混含运行态产物 | `report_generation/data`、`report_generation/output`、`report_generation/generated_report`、`report_generation/writer/output` | 删除前需先归档或转移 |

---

## 3. 最终目标

完成后必须满足：

1. `packages/domain/report/src/crypto_agent_domain/report/workflows/report_generation` 目录不存在。
2. `report/agent.py` 顶层入口仍是 `image`、`orchestrator`、`qa_problem` 三条 workflow（已达成）。
3. 报告生成生命周期由 `orchestrator/graph.py` 与 `orchestrator/services/*`（7 个服务）控制，且仍能完整生成密评报告。
4. `DataCollectionService` 留在 `orchestrator/services/data_collection.py`，不迁工具系统；其 HTTP 客户端走 `ReportHttpClient`，纯函数（`info_json` 章节字段映射）由 v2 阶段从 `report_generation.preprocessor.info` 迁出。
5. 仍有价值的 schema、prompt loader、writer 纯计算、renderer 辅助、audit 辅助、模板资源迁入 `report/tools/report_tools/*`。
6. `orchestrator` 与 `report/tools` 的非文档 Python 代码无 `workflows.report_generation` import，也无 `workflows/report_generation/` 路径拼接。
7. `orchestrator/harness/smoke_real_inputs.py` 存在并验证材料、规划、写作、渲染、审核、发布全路径；`smoke_report_lifecycle.py` 保留为 mock baseline。
8. 删除旧目录前后，完整生成路径业务结果保持可用：writer artifact、rendered docx、audit result、published artifact、active report/version、section index、evidence index 与 operation 记录都可追踪。

---

## 4. 架构原则

| 原则 | 说明 |
|---|---|
| 控制面唯一 | 报告生命周期只由 `orchestrator/graph.py` 决定，不保留旧 graph 控制流 |
| 7 个服务 | material_ingestion、data_collection、planning、chapter_writing、rendering、auditing、publishing；data_collection 与其它 6 个并列 |
| 工具能力稳定 | 可复用算法、模板、prompt、schema 落入 `report/tools/report_tools` |
| 路径配置化 | writer/render/vector/runtime 输出由配置或 session store 决定，不写回旧源码目录 |
| 上下文有界 | 章节产物、工具大结果、docx 内容不进入 LangGraph messages；上下文走 `ctx_buffer` 与 `ctx_artifacts` 摘要 |
| 完整生成优先 | 每个迁移阶段都不得破坏 `generate_report` 主链路；删除旧目录前必须有 orchestrator 完整生成 smoke |
| 不做兼容 shim | 不新增 `report_generation` re-export，不做 import 失败后 fallback |
| 不伪造成功 | 外部 DashScope/Milvus/HTTP 不可用时返回结构化失败或 smoke `skipped/blocked`，不返回伪成功 |
| ask/edit 节点保留但不开放 | `retrieve_report_context`、`build_edit_plan`、`apply_section_patch` 节点仍存在；顶层 router 当前不开放对应入口 |

---

## 5. 目标目录结构

```text
report/
  agent.py                         # 顶层 router：image / orchestrator / qa_problem
  state.py                         # 顶层 ReportState（thread_id、orchestrator_lifecycle、intent_kind 等）
  workflows/
    image/
    qa_problem/
    orchestrator/
      agent.py                     # 兼容导出：from .graph import agent, orchestrator
      graph.py                     # 13 节点 lifecycle DAG（含 ask/edit 保留路径）
      prompts.py                   # orchestrator system prompt（普通分支）
      tools.py                     # read_local_file / run_image_agent_tool LangChain 适配
      context/
        state.py                   # ReportState（context + lifecycle 字段）
        ctx_builder.py             # snapshot / summaries / ctx_buffer
      lifecycle/
        types.py                   # ReportSession / ReportArtifact / ReportOperation / EvidenceItem ...
        store.py                   # FileReportLifecycleStore.atomic_publish
        gates.py / errors.py / ids.py / constants.py / locks.py
      services/
        material_ingestion.py
        data_collection.py         # 保留为 orchestrator 服务（v2 决定）
        planning.py
        chapter_writing.py
        rendering.py
        auditing.py
        publishing.py
      harness/
        smoke_report_lifecycle.py  # mock baseline
        smoke_real_inputs.py       # 真实输入 baseline（v2 阶段补齐）
      docs/
        report_generation/
          01..05 v2 文档
  tools/
    report_tools/
      attachment_info_tool/
      document_embedding_tool/
      structured_info_extract_tool/
      core_info_chapter_map_tool/
      dependency_context_tool/
      writer_artifact_store_tool/
      image_session_read_tool/
      score_summary_tool/
      report_schema/               # v2 阶段创建
        chapter.py                 # REPORT_STRUCTURE
        schema.py                  # ChapterSchema、CHAPTER_SCHEMAS、get_schema
      report_prompt_loader/        # v2 阶段创建
        loader.py
      report_rendering/            # v2 阶段创建
        render_context.py          # merge_up_one_layer / pre_process_data
        render_pic_cite.py
        templates/
      report_audit/                # v2 阶段创建
        audit.py                   # integrity_check / consistency_check / core_check
```

---

## 6. 能力迁移映射

| 旧能力 | 当前位置 | 新落点 | 状态 |
|---|---|---|---|
| 报告章节顺序 | `report_generation/planner/config/chapter.py::REPORT_STRUCTURE` | `report_tools/report_schema/chapter.py` | 待迁移 |
| 章节 schema | `report_generation/planner/config/schema.py::CHAPTER_SCHEMAS / ChapterSchema / get_schema` | `report_tools/report_schema/schema.py` | 待迁移 |
| prompt 加载 | `report_generation/prompt_loader.py::load_prompt` | `report_tools/report_prompt_loader/loader.py` | 待迁移 |
| writer 批次拆分 | 已在 `tools/report_tools/dependency_context_tool/tool.py`，但仍 import 旧 `get_schema` | 工具内部不依赖旧 schema | 待解耦 |
| writer artifact 存储 | `tools/report_tools/writer_artifact_store_tool` | 默认输出根需脱离旧目录 | 部分迁移：默认目录待校准 |
| 图片上下文 | `tools/report_tools/image_session_read_tool` | 已经位于工具系统 | 已完成 |
| 确定性章节计算 | `tools/report_tools/score_summary_tool/tool.py`，但运行时仍 import `report_generation.writer.tools` | `report_tools/score_summary_tool/{calculators,scoring,chapter_3_calculator}.py` | 待迁移 |
| 渲染上下文预处理 | `report_generation/renderer/tools.py::merge_up_one_layer / pre_process_data` | `report_tools/report_rendering/render_context.py` | 待迁移 |
| docx 引用后处理 | `report_generation/renderer/render_pic_cite.py` | `report_tools/report_rendering/render_pic_cite.py` | 待迁移 |
| docx 模板 | `report_generation/renderer/templates/report_template_v3.docx` | `report_tools/report_rendering/templates/` | 待迁移 |
| 审核检查 | `report_generation/auditor/tools.py::integrity_check / consistency_check` | `report_tools/report_audit/audit.py` | 待迁移 |
| 材料预处理控制流 | 已经被 `MaterialIngestionService` 取代；旧 `preprocessor/graph.py` 不再被运行时引用 | 删除即可，纯函数（split_text_to_chunks、generate_prompts）需迁工具或留 service 内部辅助 | 待清理 |
| 数据收集字段映射 | `report_generation/preprocessor/info.py::info_json` | 由 `DataCollectionService` 持有的资源（v2：内联到 `services/data_collection.py` 或 `report_tools/data_collection_resources/`） | 待迁移 |
| 文档向量化 | `tools/report_tools/document_embedding_tool` | 已位于工具系统 | 已完成 |
| 真实输入 smoke | `report_generation/harness/smoke_real_inputs.py`（旧位置） | `orchestrator/harness/smoke_real_inputs.py` | 待迁移 |

---

## 7. 与工具系统的边界

`report/tools/report_tools` 负责：

- 类式工具实现 + Pydantic I/O。
- report schema、prompt loader、渲染模板、审核纯函数、writer 纯计算。
- session/runtime/client/path 安全规则。

`orchestrator/services` 负责：

- 把工具组合成报告生命周期阶段。
- 调用 HTTP 客户端（`ReportHttpClient`）做控制面级数据同步（`DataCollectionService`）。
- 把阶段结果转成 `ServiceResult`、`QualityGateResult`、`ReportArtifact`。
- 失败时保留结构化错误，不吞异常，不返回伪成功。

`orchestrator/graph.py` 负责：

- 根据 `UserIntent` 路由生命周期节点。
- 合并 replace 状态字段。
- 触发：`load_session` → `parse_intent` → `ingest_materials` → `{sync_collected_info | prepare_generation_context}` → `plan_report` → `write_chapters` → `render_report` → `audit_report` → `publish_report`。
- 保留 `retrieve_report_context`、`build_edit_plan`、`apply_section_patch` 三个节点供后续 ask/edit intent 复用。

---

## 8. 与上下文工程的边界

- `ctx_artifacts` 仅表示工具大结果缓存，不表示 writer 章节产物。
- `generated_data_path` 表示 writer artifact JSON 路径，由 `WriterArtifactStoreTool` 管理。
- 章节内容、docx 全文不得写入 `messages`；服务返回状态只写路径、索引、摘要、结构化结果。
- `ReportState` 中的 lifecycle 大字段（`material_ingestion_result`、`generated_content`、`writer_batches`、`audit_result`、`key_info_chapter`、`collection_url` 等）使用 replace reducer。
- 真实输入 smoke 若读取大文件，只记录 preview、hash、路径引用与 evidence；不把全文注入 prompt。

---

## 9. 不做事项

| 不做项 | 原因 |
|---|---|
| 不保留 `workflows/report_generation` 空包或 re-export | 让最终删除目标失真 |
| 不做新模块失败后 fallback 到旧模块 | 隐藏迁移不完整问题 |
| 不把旧 graph 复制到 orchestrator | 形成两套控制面 |
| 不把 `DataCollectionService` 拆成工具 | v2 决定保留为 orchestrator 控制面服务 |
| 不把默认输出目录设在源码目录 | 删除旧目录与部署打包都会受影响 |
| 不为单一样例硬编码章节、文件名、模板名 | 必须由 schema、config、roots 与资源索引驱动 |
| 不用外部依赖失败伪造 smoke 通过 | 不符合硬闸门优先原则 |
| 不在没有完整生成基准的情况下删除旧目录 | smoke 失败即视为 `blocked`，不能掩盖主链路不可用 |

---

## 10. 成功判定

最终必须全部通过：

```bash
uv run python -m crypto_agent_domain.report.workflows.orchestrator.harness.smoke_real_inputs \
  --input-path word/1689639379401088.pdf \
  --thread-id orchestrator_real_input_smoke \
  --user-id smoke_user \
  --skip-external \
  --output-json /tmp/orchestrator_real_input_smoke.json

python - <<'PY'
import json
data = json.load(open('/tmp/orchestrator_real_input_smoke.json', encoding='utf-8'))
assert data["status"] == "passed"
assert data["active_report_id"]
assert data["active_version_id"]
assert data["artifact_status"] == "published"
assert data["section_count"] >= 1
assert data["evidence_count"] >= 1
required = {"material_ingestion", "planning", "writing", "rendering", "auditing", "publishing"}
seen = {step["name"] for step in data.get("steps", []) if step.get("status") == "passed"}
assert required.issubset(seen)
PY

test ! -d packages/domain/report/src/crypto_agent_domain/report/workflows/report_generation

rg -n "workflows[.]report_generation|workflows/report_generation|report_generation" \
  packages/domain/report/src/crypto_agent_domain/report \
  packages/domain/report/tests \
  --glob '*.py' \
  --glob '!**/__pycache__/**' \
  --glob '!**/docs/**'

python -m compileall packages/domain/report/src/crypto_agent_domain/report/workflows/orchestrator \
  packages/domain/report/src/crypto_agent_domain/report/tools -q

uv run pytest packages/domain/report/tests -q
```

第三条命令期望无输出。

完整生成 smoke 是删除旧目录的**前置条件**，不是删除后的补充检查。若完整生成不通过，即使旧引用已经清零，也不得删除 `report_generation` 目录中仍作为对照与恢复依据的资源；必须先修复 orchestrator/services 或 report/tools 的真实生成链路。

---

## 11. 完整生成验收定义

`generate_report` 主链路通过的最低定义：

| 阶段 | 必须产物 | 验收 |
|---|---|---|
| 材料入库 | `evidence_ids`、`file_list`/`current_files`、可选 `file_vector_uri`、`structured_snapshot`、`tool_issues` | 至少 1 条 evidence；外部向量化跳过时记录 `skipped`/`blocked` |
| 数据收集 | `key_info_chapter`、`collection_source`、可选 `collection_url` | 在线模式必须返回有效 chapter map；session 模式必须能从 key_info 回填 |
| 规划 | `report_plan`、`chapter_specs`、`dependency_map` | 章节 ID 全部能在 schema 中解析；依赖拓扑无环 |
| 写作 | `generated_data_path`、`generated_data`、`writer_batches`、`written_chapter_ids`、`skipped_chapter_ids` | writer artifact 文件存在；至少 1 个章节 payload 写入 |
| 渲染 | `report_draft_path`、`render_key_count` | docx 文件存在且位于允许 output root 内 |
| 审核 | `AuditResult`（passed / integrity_passed / consistency_passed / issues / audit_ref） | 审核结果结构化；执行失败阻断发布；`AuditResult.passed=False` 仍允许发布并保留 issue |
| 发布 | `ReportArtifact`、`ReportOperation`、active 指针 | `artifact_status="published"`；`active_report_id`、`active_version_id` 非空 |
| 生命周期索引 | `section_index`、`evidence_index` | `section_count >= 1` 且 `evidence_count >= 1` |

迁移阶段允许用小章节集合做 smoke。最终验收必须至少覆盖一条真实输入文件路径与完整发布链路。若未来要宣称"全量报告完整生成"，还必须增加全章节生成 smoke，覆盖所有 `REPORT_STRUCTURE` 章节、模板变量完整性与 docx 关键段落存在性。

---

## 12. 与 v1 的差异摘要

| 维度 | v1（2026-04-30） | v2（2026-05-06） |
|---|---|---|
| 服务数量 | 6（无 data_collection） | 7（含 data_collection） |
| 控制图节点数 | 8 | 13（多 sync_collected_info、prepare_generation_context、retrieve_report_context、build_edit_plan、apply_section_patch） |
| 工具层新模块 | 假设已经创建 4 个 | 0 个，全部待迁移 |
| 旧 import 计数 | 假设清零 | 8 处运行时 import 仍存在 |
| smoke_real_inputs 位置 | 假设已迁入 orchestrator/harness | 仍在旧目录 |
| 渲染默认路径 | 假设 runtime output | 仍指向旧 renderer 目录 |
| 删除旧目录可行性 | 假设可以执行 | `blocked`：必须先完成迁移与新 smoke |
