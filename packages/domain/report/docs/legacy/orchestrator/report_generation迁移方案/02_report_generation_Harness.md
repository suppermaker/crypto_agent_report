# report_generation 迁移 Harness v2

日期：2026-05-06

> 本 Harness 把 v2 Spec 转成可执行阶段、文件落点、硬闸门和审查清单。每个 Phase 以机械验证通过作为完成条件；未通过时不得删除后续旧文件。
>
> v2 与 v1 的差别：v1 把多数阶段记为"将要做"，v2 按 2026-05-06 实际扫描结果重排：所有工具层新模块都未创建，5 个服务 + graph + 2 个工具仍 import 旧路径，并新增 `DataCollectionService` 阶段。

---

## 1. 当前基线（2026-05-06 扫描快照）

### 1.1 已具备

- `report/agent.py` 顶层 router 已收敛到 `image`、`orchestrator`、`qa_problem` 三条 workflow。
- `orchestrator/services/` 已实现 7 个服务：`material_ingestion`、`data_collection`、`planning`、`chapter_writing`、`rendering`、`auditing`、`publishing`。
- `orchestrator/lifecycle/` 已实现：`store.py::FileReportLifecycleStore.atomic_publish`、`types.py::ReportSession/ReportArtifact/ReportOperation/EvidenceItem/AuditResult` 等模型。
- `orchestrator/graph.py` 已实现 13 节点 lifecycle DAG，包括保留的 `retrieve_report_context`、`build_edit_plan`、`apply_section_patch`。
- `tools/report_tools/` 已实现 8 个工具：`attachment_info_tool`、`document_embedding_tool`、`structured_info_extract_tool`、`core_info_chapter_map_tool`、`dependency_context_tool`、`writer_artifact_store_tool`、`image_session_read_tool`、`score_summary_tool`。
- `orchestrator/harness/smoke_report_lifecycle.py` 提供 mock baseline。
- `tests/workflows/orchestrator/` 已有 `test_orchestrator_lifecycle_graph.py`、`test_chapter_writing_service.py`、`test_material_ingestion_service.py`、`test_lifecycle_phase1.py` 等。

### 1.2 仍需消除（运行时旧引用清单）

| 文件 | 行号（约） | 旧引用 | 处理阶段 |
|---|---|---|---|
| `orchestrator/graph.py` | 18 | `report_generation.preprocessor.schemas.schema` | Phase 5（preprocessor 资源） |
| `orchestrator/graph.py` | 19 | `report_generation.preprocessor.utils.generate_prompts, split_text_to_chunks` | Phase 5 |
| `orchestrator/graph.py` | 20 | `report_generation.prompt_loader.load_prompt` | Phase 2（prompt loader） |
| `orchestrator/graph.py` | 61 | `DEFAULT_TEMPLATE_ROOT = ... report_generation/renderer/templates` | Phase 4（renderer 路径） |
| `orchestrator/services/planning.py` | 8-9 | `report_generation.planner.config.{chapter,schema}` | Phase 1（schema） |
| `orchestrator/services/chapter_writing.py` | 19 | `report_generation.prompt_loader.load_prompt` | Phase 2 |
| `orchestrator/services/rendering.py` | 11 | `report_generation.renderer.tools.{merge_up_one_layer,pre_process_data}` | Phase 4 |
| `orchestrator/services/rendering.py` | 17-26 | `DEFAULT_TEMPLATE_PATH`、`DEFAULT_RENDER_OUTPUT_DIR` 默认值 | Phase 4 |
| `orchestrator/services/auditing.py` | 8 | `report_generation.auditor.tools` | Phase 6（audit） |
| `orchestrator/services/data_collection.py` | 8 | `report_generation.preprocessor.info.info_json` | Phase 7（data collection 资源） |
| `tools/report_tools/score_summary_tool/tool.py` | 48 | `report_generation.writer.tools` | Phase 3（writer 算法） |
| `tools/report_tools/dependency_context_tool/tool.py` | 8 | `report_generation.planner.config.schema.get_schema` | Phase 1 |

### 1.3 旧目录现状

```text
packages/domain/report/src/crypto_agent_domain/report/workflows/report_generation/
  auditor/        # 仍被 services/auditing 引用
  harness/        # 仍含旧 smoke_real_inputs.py
  planner/        # 仍被 services/planning + dependency_context_tool 引用
  preprocessor/   # 仍被 graph.py + services/data_collection 引用
  prompt_loader.py# 仍被 graph.py + services/chapter_writing 引用
  registry/       # 无运行时引用，可清理
  renderer/       # 仍被 services/rendering 引用，含模板和 generated_report 产物
  writer/         # 仍被 score_summary_tool 引用
```

---

## 2. Phase 0：基线冻结与静态闸门

### 2.1 目标

- 把 1.2 / 1.3 的清单作为本 Phase 的基线，写入文档。
- 每个 Phase 完成时更新本清单。
- 建立 `smoke_report_lifecycle.py` 完整生成基准输出，作为后续删除旧目录前的对照。

### 2.2 交付

- 本 Harness 的"仍需消除"列表保持最新。
- 每个 Phase 维护目标文件、修改文件、验收条件、硬闸门。

### 2.3 硬闸门

```bash
rg -n "workflows[.]report_generation|workflows/report_generation|report_generation" \
  packages/domain/report/src/crypto_agent_domain/report \
  packages/domain/report/tests \
  --glob '*.py' \
  --glob '!**/__pycache__/**' \
  --glob '!**/docs/**'
```

本 Phase 允许有输出，但每条输出必须在 1.2 清单中有目标处理阶段。

### 2.4 完整生成基准

```bash
uv run python -m crypto_agent_domain.report.workflows.orchestrator.harness.smoke_report_lifecycle \
  --input-path word/1689639379401088.pdf \
  --thread-id orchestrator_lifecycle_baseline \
  --user-id smoke_user \
  --skip-external \
  --output-json /tmp/orchestrator_lifecycle_baseline.json
```

验收：若该命令在当前代码不可用，必须先补齐 orchestrator smoke，再继续后续 Phase。

---

## 3. Phase 1：迁移 report schema

### 3.1 目标文件（新增）

```text
report/tools/report_tools/report_schema/__init__.py
report/tools/report_tools/report_schema/chapter.py        # REPORT_STRUCTURE
report/tools/report_tools/report_schema/schema.py         # ChapterSchema、CHAPTER_SCHEMAS、get_schema
```

### 3.2 修改文件

```text
workflows/orchestrator/services/planning.py               # 改为 from ....tools.report_tools.report_schema import ...
tools/report_tools/dependency_context_tool/tool.py        # get_schema 改从新 schema 导入
tools/report_tools/__init__.py                            # 新增 report_schema 导出
tools/__init__.py                                         # 视情况转发
```

### 3.3 验收

- `ReportPlanningService.load_plan()` 从新 schema 模块加载计划。
- `DependencyContextTool` 从新 schema 模块补齐缺省依赖。
- 旧 `planner.config` 在运行时无 import。

### 3.4 硬闸门

```bash
uv run pytest packages/domain/report/tests/workflows/orchestrator/test_report_planning_service.py \
  packages/domain/report/tests/tools/test_writer_tools.py -q
python -m compileall packages/domain/report/src/crypto_agent_domain/report/tools/report_tools/report_schema \
  packages/domain/report/src/crypto_agent_domain/report/workflows/orchestrator/services/planning.py -q
rg -n "report_generation[.]planner|report_generation/planner" \
  packages/domain/report/src/crypto_agent_domain/report \
  packages/domain/report/tests \
  --glob '*.py' --glob '!**/docs/**'
```

期望最后一条无运行时旧引用。

---

## 4. Phase 2：迁移 prompt loader

### 4.1 目标文件（新增）

```text
report/tools/report_tools/report_prompt_loader/__init__.py
report/tools/report_tools/report_prompt_loader/loader.py
```

### 4.2 修改文件

```text
workflows/orchestrator/services/chapter_writing.py         # load_prompt import 切换
workflows/orchestrator/graph.py                            # 删除顶层 load_prompt import 或改为新路径
```

### 4.3 新增测试

```text
packages/domain/report/tests/tools/test_report_prompt_loader.py
```

### 4.4 验收

- 加载 `packages/domain/report/skills/report-generation/prompts/**/*.md`。
- frontmatter 缺失 `name` 报错。
- 重复 prompt name 报错。
- 缺失 prompt 抛 `KeyError`。
- 不再 import 旧 `prompt_loader.py`。

### 4.5 硬闸门

```bash
uv run pytest packages/domain/report/tests/tools/test_report_prompt_loader.py \
  packages/domain/report/tests/workflows/orchestrator/test_chapter_writing_service.py -q
rg -n "report_generation[.]prompt_loader|report_generation/prompt_loader" \
  packages/domain/report/src/crypto_agent_domain/report \
  packages/domain/report/tests \
  --glob '*.py' --glob '!**/docs/**'
```

---

## 5. Phase 3：迁移 writer 确定性算法

### 5.1 目标文件（新增）

```text
report/tools/report_tools/score_summary_tool/calculators.py            # calculate_5_2_summary 等
report/tools/report_tools/score_summary_tool/chapter_3_calculator.py
report/tools/report_tools/score_summary_tool/scoring.py
```

### 5.2 修改文件

```text
report/tools/report_tools/score_summary_tool/tool.py     # 删除运行时 from ....workflows.report_generation.writer import tools
packages/domain/report/tests/tools/test_writer_tools.py
```

### 5.3 验收

- `ScoreSummaryTool` 不导入旧 writer。
- 现有 `section_5_2`、`section_3_1_3`、`section_7`、`front_overall_3_1`、`front_overall_3_10` 测试通过。
- 若迁移 appendix scoring，增加输入/输出黄金样例。

### 5.4 硬闸门

```bash
uv run pytest packages/domain/report/tests/tools/test_writer_tools.py \
  packages/domain/report/tests/workflows/orchestrator/test_chapter_writing_service.py -q
rg -n "report_generation[.]writer|report_generation/writer" \
  packages/domain/report/src/crypto_agent_domain/report \
  packages/domain/report/tests \
  --glob '*.py' --glob '!**/docs/**'
```

---

## 6. Phase 4：迁移 renderer 工具、模板与默认路径

### 6.1 目标文件（新增）

```text
report/tools/report_tools/report_rendering/__init__.py
report/tools/report_tools/report_rendering/render_context.py     # merge_up_one_layer / pre_process_data
report/tools/report_tools/report_rendering/render_pic_cite.py
report/tools/report_tools/report_rendering/templates/*.docx
```

### 6.2 修改文件

```text
workflows/orchestrator/services/rendering.py
  - import 切到 report_tools.report_rendering
  - DEFAULT_TEMPLATE_PATH 改为 report_tools/report_rendering/templates 或 runtime 配置
  - DEFAULT_RENDER_OUTPUT_DIR 改为 runtime root（不再写源码目录）
workflows/orchestrator/graph.py
  - DEFAULT_TEMPLATE_ROOT 同步迁移
packages/domain/report/tests/workflows/orchestrator/test_report_rendering_service.py
```

### 6.3 验收

- `ReportRenderingService` 不 import 旧 renderer。
- 默认模板根不在旧目录。
- 模板路径、generated data 路径、输出路径都受 roots 校验。
- docx 模板作为包资源或明确文件资源存在。

### 6.4 硬闸门

```bash
uv run pytest packages/domain/report/tests/workflows/orchestrator/test_report_rendering_service.py -q
python -m compileall packages/domain/report/src/crypto_agent_domain/report/tools/report_tools/report_rendering \
  packages/domain/report/src/crypto_agent_domain/report/workflows/orchestrator/services/rendering.py -q
rg -n "report_generation[.]renderer|report_generation/renderer" \
  packages/domain/report/src/crypto_agent_domain/report \
  packages/domain/report/tests \
  --glob '*.py' --glob '!**/docs/**'
```

---

## 7. Phase 5：迁移 preprocessor 剩余资源

### 7.1 目标

- 保留 `MaterialIngestionService`、`AttachmentInfoTool`、`DocumentEmbeddingTool`、`StructuredInfoExtractTool`、`CoreInfoChapterMapTool` 覆盖材料入库能力。
- 把 `graph.py` 仍依赖的 `preprocessor.schemas.schema`、`preprocessor.utils.{split_text_to_chunks, generate_prompts}` 迁出。
- 删除无引用的旧 `preprocessor/graph.py`、`preprocessor/RAG/`。

### 7.2 修改文件

```text
workflows/orchestrator/graph.py           # 切除 preprocessor.schemas / preprocessor.utils import
workflows/orchestrator/services/material_ingestion.py    # 必要时复用迁出后的 utils
（可选）report/tools/report_tools/structured_info_extract_tool/   # 接管 schemas 和 chunks 工具
```

### 7.3 验收

- `MaterialIngestionService` 和 `graph.py` 不 import 旧 preprocessor。
- 结构化抽取链路（split_text_to_chunks → StructuredInfoExtractTool → CoreInfoChapterMapTool）保持原行为。

### 7.4 硬闸门

```bash
uv run pytest packages/domain/report/tests/tools/test_attachment_info_tool.py \
  packages/domain/report/tests/tools/test_document_embedding_tool.py \
  packages/domain/report/tests/tools/test_structured_info_extract_tool.py \
  packages/domain/report/tests/tools/test_core_info_chapter_map_tool.py \
  packages/domain/report/tests/workflows/orchestrator/test_material_ingestion_service.py -q
rg -n "report_generation[.]preprocessor|report_generation/preprocessor" \
  packages/domain/report/src/crypto_agent_domain/report \
  packages/domain/report/tests \
  --glob '*.py' --glob '!**/docs/**'
```

---

## 8. Phase 6：迁移 auditor 工具

### 8.1 目标文件（新增）

```text
report/tools/report_tools/report_audit/__init__.py
report/tools/report_tools/report_audit/audit.py    # integrity_check / consistency_check / 可选 core_check
```

### 8.2 修改文件

```text
workflows/orchestrator/services/auditing.py    # 切到 report_tools.report_audit
packages/domain/report/tests/workflows/orchestrator/test_report_auditing_service.py
```

### 8.3 验收

- `ReportAuditingService` 不 import 旧 auditor。
- audit 输出稳定映射到 `AuditResult`。
- docx 读取失败、完整性失败、一致性失败均返回结构化错误或 issue。
- `AuditResult.passed=False` 仍允许 service 返回 `succeeded`，由 graph 决定是否继续发布（保持当前行为）。

### 8.4 硬闸门

```bash
uv run pytest packages/domain/report/tests/workflows/orchestrator/test_report_auditing_service.py -q
rg -n "report_generation[.]auditor|report_generation/auditor" \
  packages/domain/report/src/crypto_agent_domain/report \
  packages/domain/report/tests \
  --glob '*.py' --glob '!**/docs/**'
```

---

## 9. Phase 7：data_collection 资源剥离

### 9.1 目标

`DataCollectionService` 留在 `orchestrator/services/`，但其依赖的 `info_json`（章节字段映射表）需要从 `workflows/report_generation/preprocessor/info.py` 剥离。

### 9.2 修改文件

```text
workflows/orchestrator/services/data_collection.py
  - 把 info_json 内联或改为导入新的资源模块
（可选）report/tools/report_tools/report_schema/info_map.py    # 章节↔字段映射作为 schema 资源
```

### 9.3 验收

- `DataCollectionService` 不 import `report_generation.preprocessor.info`。
- 在线模式 `_load_online`、session 模式 `_build_key_info_chapter_map` 行为不变。
- `key_info_chapter` 中的 `front_statement`、`front_conclusion`、`front_overall_3_10` 字段集合保持稳定。

### 9.4 硬闸门

```bash
uv run pytest packages/domain/report/tests/workflows/orchestrator/test_data_collection_service.py -q
rg -n "preprocessor[.]info|preprocessor/info" \
  packages/domain/report/src/crypto_agent_domain/report \
  packages/domain/report/tests \
  --glob '*.py' --glob '!**/docs/**'
```

> Phase 7 测试需要先创建：当前没有 `test_data_collection_service.py`，新增测试覆盖 in-session / online 双模式、`_has_collected_values` 判断、`_failed_result` 错误结构。

---

## 10. Phase 8：writer 输出目录脱离源码

### 10.1 修改文件

```text
tools/report_tools/writer_artifact_store_tool/tool.py
  - 显式传入 output_dir 时仍优先使用
  - 默认目录改为 runtime root（不再落 workflows/report_generation/writer/output）
  - 占位 thread_id 仍被拒绝
packages/domain/report/tests/tools/test_writer_tools.py
```

### 10.2 验收

- 显式 `output_dir` 优先。
- 默认目录不在 `workflows/report_generation` 下。
- 占位 `thread_id` 仍被拒绝。

### 10.3 硬闸门

```bash
uv run pytest packages/domain/report/tests/tools/test_writer_tools.py -q
rg -n "report_generation/writer/output|workflows/report_generation/writer/output" \
  packages/domain/report/src/crypto_agent_domain/report \
  packages/domain/report/tests \
  --glob '*.py' --glob '!**/docs/**'
```

---

## 11. Phase 9：迁移真实输入 smoke

### 11.1 目标文件（新增）

```text
workflows/orchestrator/harness/smoke_real_inputs.py
```

### 11.2 验收

- smoke 位于 orchestrator。
- 输出 JSON 包含步骤状态。
- `--skip-external` 不伪造外部向量化成功。
- 至少完成 active artifact 发布。
- 覆盖材料入库、数据收集、规划、写作、渲染、审核、发布全部阶段。
- 输出的 docx 路径存在；writer artifact 路径存在；lifecycle store 中可读取 active artifact。

### 11.3 硬闸门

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
assert data['status'] == 'passed'
assert data['active_report_id']
assert data['active_version_id']
assert data['artifact_status'] == 'published'
assert data['section_count'] >= 1
assert data['evidence_count'] >= 1
required = {'material_ingestion', 'planning', 'writing', 'rendering', 'auditing', 'publishing'}
seen = {step['name'] for step in data.get('steps', []) if step.get('status') == 'passed'}
assert required.issubset(seen)
PY
```

> 若 `data_collection` 在 smoke 中也走在线模式，`steps` 应额外包含 `data_collection`；session 模式可由 `material_ingestion` 之后直接进入规划，不强制要求该步骤。

---

## 12. Phase 10：删除 report_generation 目录

### 12.1 删除前置条件

1. Phase 9 的 orchestrator 真实输入完整生成 smoke 已通过。
2. smoke 结果包含 published artifact、active report/version、section index、evidence index。
3. writer artifact、rendered docx、audit result 均可从输出 JSON 或 lifecycle store 追踪。
4. Phase 1-7 的所有"修改文件"列表都已落地，旧目录中所有模板、schema、prompt、纯函数、审核函数、字段映射均已迁入新落点并由测试覆盖。
5. 旧目录运行产物（`data/`、`output/`、`generated_report/`、`writer/output/`）已归档或明确判定可删除。

### 12.2 删除顺序

1. 删除旧 `graph.py` 文件。
2. 删除已迁移的 `planner`、`writer`、`renderer`、`auditor`、`preprocessor`、`registry`、`harness`、`prompt_loader.py`。
3. 处理旧 `data`、`output`、`generated_report`、`writer/output` 中的运行产物；需要归档的迁移到 runtime output 根。
4. 删除空包和目录。

### 12.3 最终硬闸门

```bash
uv run python -m crypto_agent_domain.report.workflows.orchestrator.harness.smoke_real_inputs \
  --input-path word/1689639379401088.pdf \
  --thread-id orchestrator_real_input_before_delete \
  --user-id smoke_user \
  --skip-external \
  --output-json /tmp/orchestrator_real_input_before_delete.json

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

`test ! -d` 只能在完整生成 smoke 通过后执行。若 smoke 失败，迁移状态为 `blocked`，不得通过清旧引用或删除目录来掩盖报告生成主链路不可用。

---

## 13. 审查重点

- 是否新增旧路径 import。
- 是否把旧控制流复制为新控制流。
- 是否绕过 `ToolExecutor` 调用工具实现。
- 是否把大字段塞进 `messages`。
- 是否默认写源码目录。
- 是否存在旧目录 fallback。
- 删除前是否确认旧运行产物归档策略。
- `DataCollectionService` 是否被错误地拆为工具（v2 决定保留为 service）。
- `retrieve_report_context` / `build_edit_plan` / `apply_section_patch` 节点是否被误删（保留供 ask/edit intent）。

---

## 14. 阶段映射速查

| Phase | 关键消除目标 | 负责文件 |
|---|---|---|
| 0 | 基线冻结 + 完整生成基准 | 本文档 + `smoke_report_lifecycle.py` |
| 1 | report_schema 迁移 | `services/planning.py` + `dependency_context_tool` |
| 2 | prompt_loader 迁移 | `services/chapter_writing.py` + `graph.py` |
| 3 | writer 算法迁移 | `score_summary_tool` |
| 4 | renderer 工具/模板/默认路径迁移 | `services/rendering.py` + `graph.py` |
| 5 | preprocessor schemas/utils 迁移 | `graph.py` + `services/material_ingestion.py` |
| 6 | auditor 迁移 | `services/auditing.py` |
| 7 | data_collection 资源剥离 | `services/data_collection.py` |
| 8 | writer 输出目录脱钩 | `writer_artifact_store_tool` |
| 9 | 真实输入 smoke 迁移 | `harness/smoke_real_inputs.py` |
| 10 | 删除旧目录 | `workflows/report_generation/` |
