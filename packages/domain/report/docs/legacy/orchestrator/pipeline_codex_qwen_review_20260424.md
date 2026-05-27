# Pipeline Codex + Qwen-Code Review Record

日期：2026-04-24

## 结论

本轮已修改 `word/pipeline` 中的代码审查协议，使代码类任务明确进入 **Codex + Qwen-Code 双审、问题交换、逐条辩驳、编排者裁决、结果落盘** 的流程。

Qwen-Code 首次调用因外部 CLI 数据传输风险被阻断；用户随后明确批准在最小暴露范围内调用 Qwen-Code。批准后已使用只读 plan 模式完成 Qwen-Code 审查，并按其意见完成二次修订。

实际调用范围：

- 允许审查：`word/pipeline/README.md`、`word/pipeline/SKILL.md`、`word/pipeline/prompts/evaluator.md`、`word/pipeline/rubrics/code.md`、`word/pipeline/templates/report.md`、`word/pipeline/lessons.md`、本文档。
- 明确排除：`.env`、密钥、凭据、token、无关私有目录。
- 调用模式：`npx @qwen-code/qwen-code --auth-type openai --approval-mode plan --output-format text --bare ...`。

## 上下文工程实现状态

上下文工程核心模块已经实现，并有测试覆盖：

- `context/state.py`：`snapshot`、`summaries`、`ctx_artifacts`、`ctx_buffer`、`current_turn` 等大字段使用 `operator.replace`；只有 `messages` 使用 `add_messages`。
- `context/snapshot.py`：实现目录 metadata snapshot、临时文件过滤、`inode + mtime + size + rel_path` 指纹、增量刷新记录和 refresh note LRU。
- `context/ctx_builder.py`：实现每 turn 显式重建 `ctx_buffer`，包含分析基准、前章摘要、当前任务、工具摘要表。
- `context/artifact_store.py`：实现大工具结果通过 `ToolSessionStore` 落盘，小结果只注入摘要；摘要上限 500 字。
- `DefaultOrchestratorContextProvider`：在存在 `section_task` 时调用 `build_ctx_buffer()`，并写入 `ToolExecutionContext.context_snapshot["ctx_buffer"]`。

边界说明：核心上下文工程已实现并通过测试；`agent.py -> graph.py` 的完整 LangGraph 编排重构仍属于方案中 P2 后续项。

## 本轮修改范围

### `word/pipeline/SKILL.md`

- 在阶段 4 增加代码类任务强制双审协议。
- 规定 Codex 与 Qwen-Code 先独立审查，再交换问题清单并逐条辩驳；辩驳只进行 1 轮。
- 规定 Qwen-Code 只能只读参与，不能自动改文件。
- 规定如果 Qwen-Code 不可用或存在外传风险，必须在报告中记录阻塞原因，不能伪造结论。
- 规定用户批准 Qwen-Code 外部调用后的最小暴露清单。
- 规定代码审查结果必须落盘到任务指定 docs；本项目约定为 `orchestrator/docs/`。

### `word/pipeline/prompts/evaluator.md`

- 将代码类任务评估者配置明确为 Codex + Qwen-Code。
- 修复 Codex 指引残留空段落。
- 增加 Qwen-Code 异源评估者额外指引。
- 增加 Codex + Qwen-Code 辩驳 prompt 模板。
- 辩驳结论限定为：接受 / 部分接受 / 反驳 / 需要机械验证 / 需要用户澄清。

### `word/pipeline/rubrics/code.md`

- 增加 Codex 与 Qwen-Code 的审查侧重点。
- 增加同一代码事实判断冲突时的处理规则：先补机械验证，再由编排者按证据裁决。
- 增加代码审查结果落盘要求，并统一当前项目默认落盘路径为 `orchestrator/docs/`。

### `word/pipeline/templates/report.md`

- 增加 Codex + Qwen-Code 代码双审记录表。
- 增加 Qwen-Code 阻塞原因分类和实际调用范围记录字段。
- 增加辩驳详情折叠区。
- 明确 Qwen-Code 未实际运行时必须写明阻塞原因。

### `word/pipeline/README.md`

- 更新 Stage 4 描述：通用任务 Opus + Codex，代码任务 Codex + Qwen-Code。
- 更新信息隔离与 Qwen-Code 安全边界说明。

## Codex Review

Codex 认为当前修改方向正确，理由：

- 代码审查协议从“两个模型主观打分”升级为“独立问题清单 + 证据辩驳 + 机械验证优先”，更符合代码质量审查需要。
- 明确禁止伪造 Qwen-Code 结论，避免在工具不可用时制造虚假双审。
- 将 Qwen-Code 的职责聚焦到运行时配置、外部 client、权限边界、状态持久化、并发/异步问题，和 Codex 的契约/测试/工程一致性审查形成互补。
- 审查结果落盘到 `orchestrator/docs`，符合用户要求和 pipeline 的可审计原则。

Codex 对 Qwen-Code 的意见裁决：全部接受或部分接受，已完成对应文档修订。没有保留未处理的 Qwen-Code P0/P1 问题。

## Qwen-Code Review

Qwen-Code 已实际参与审查。

尝试命令：

```bash
npx @qwen-code/qwen-code --auth-type openai --approval-mode plan --output-format text --bare "请只读审查 word/pipeline ..."
```

Qwen-Code 主要问题与裁决：

| Qwen-Code 问题 | Codex 结论 | 处理 |
|---|---|---|
| 双审流程旧记录未闭环 | 接受 | 用户授权后已完成真实 Qwen-Code 审查，并更新本文档 |
| `rubrics/code.md` 默认 `docs/` 与本项目 `orchestrator/docs/` 不一致 | 接受 | 已改为当前仓库存在 orchestrator docs 时优先使用该路径 |
| 辩驳轮次上限缺失 | 接受 | 已规定辩驳只进行 1 轮 |
| Qwen-Code 用户批准流程未形式化 | 接受 | 已加入最小暴露清单 |
| `templates/report.md` 缺少阻塞原因分类 | 接受 | 已加入阻塞原因分类和调用范围字段 |
| `lessons.md` 来源任务缺少记录链接 | 接受 | 已补本文档路径 |
| `evaluator.md` Codex 指引存在残留空段落 | 接受 | 已重写 Codex/Qwen/辩驳三段 |
| 辩驳结论缺少“部分接受” | 接受 | 已加入 `部分接受` |

Qwen-Code 认可点：

- 认可信息隔离原则。
- 认可硬闸门与软评估分离。
- 认可 Qwen-Code 安全边界。
- 认可 lessons 的可泛化写入门槛。
- 认可上下文工程实现状态如实记录。

## Codex vs Qwen-Code 辩驳状态

| 项 | 状态 |
|---|---|
| Codex 独立审查 | 已完成 |
| Qwen-Code 独立审查 | 已完成 |
| 双方问题交换 | 已完成 |
| 逐条辩驳 | 已完成 1 轮 |
| 编排者裁决 | 已完成 |

## Qwen-Code 复核

修订后再次调用 Qwen-Code 进行只读复核。Qwen-Code 确认以下 7 项问题均已关闭，仍需修复列表为空：

| 已关闭问题 | 复核证据 |
|---|---|
| 落盘路径 | `rubrics/code.md` 已优先使用 `orchestrator/docs/`，不存在时才用 `docs/` |
| 辩驳 1 轮上限 | `SKILL.md` 和 `evaluator.md` 均明确 1 轮 |
| 用户批准后最小暴露清单 | `SKILL.md` 已包含允许范围、禁止范围、只读模式、报告记录 |
| 阻塞原因字段 | `templates/report.md` 已包含 7 类阻塞原因分类 |
| lessons 回溯链接 | `lessons.md` 已补本文档路径 |
| evaluator markdown 残留 | `evaluator.md` Codex/Qwen/辩驳三段已重写 |
| 部分接受 | `evaluator.md` 辩驳结论已包含 `部分接受` |

Qwen-Code 最终结论：协议文件与审查记录内容一致，闭环完整。

## 硬闸门

本轮修改为 Markdown 协议文件，无运行时代码变更。已做语义审查：

- 不伪造 Qwen-Code 结论。
- 不引入与 pipeline 原有“硬闸门优先、软评估异源、信息隔离、教训沉淀”相冲突的规则。
- Qwen-Code 外部调用已在用户批准后按最小暴露范围执行。
- Qwen-Code 指出的 P0/P1/P2/P3 文档问题均已处理。

## 后续建议

1. 后续每次真实调用 Qwen-Code，都应先记录允许发送范围和明确排除范围。
2. 若后续需要让 Qwen-Code 审查源码实现，不要传整个仓库，优先传文件清单、局部 diff、测试结果和必要上下文。
3. 上下文工程后续开发应继续 P2：将 `agent.py` 完整重构为 `graph.py`，把 `snapshot` 初始化、`refresh_snapshot`、`ctx_buffer` 滑动窗口注入纳入真实 LangGraph 执行流。
