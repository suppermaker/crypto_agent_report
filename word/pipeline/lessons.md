# Pipeline 历次教训沉淀

> 本文件在每次 pipeline 启动时**自动注入所有 SubAgent 的 system prompt**（planner / executor / evaluator）。
>
> 只沉淀"可泛化"的教训——本次返工的根因，下次遇到类似场景会重蹈覆辙的那种。 一次性的任务特异性问题不写进来。

## 写入规则

每条教训必须包含三部分：

1. **触发条件** — 什么场景下这条教训生效（让 SubAgent 能判断本次任务是否适用）
2. **原则** — 一句话规则（正向或禁止）
3. **对协议的具体改动** — 这条教训的载体：是加到 `prompts/X.md` 的禁止事项？还是加到 `rubrics/Y.md` 的某维度描述？还是加到某硬闸门清单？

无具体改动的条目不写（只是"感想"对 agent 无约束力）。

## 条目格式

### {YYYY-MM-DD} — {一句话标题}

**触发条件**：{什么场景}

**原则**：{规则}

**改动**：{具体落在哪个文件的哪条上}

**来源任务**：{简要描述本次 pipeline 任务，方便未来回溯}

## 已沉淀教训

### 2026-04-25 — 代码续跑必须先从项目 docs 恢复任务状态

**触发条件**：用户在已有长期项目中要求“使用 pipeline 写代码 / 继续执行 / 找未完成任务 / 主智能体设计”，且项目 docs 中已有 Spec、Harness、review、smoke 记录。

**原则**：不要从空白访谈或记忆开始；必须先扫描任务索引目录，交叉比对 Harness、review、smoke 的状态，生成任务发现报告，再选择本轮执行范围。

**改动**：已写入 `SKILL.md` 的 `CryptoAgent 续跑模式`，并在 `prompts/planner.md` 增加 `task_discovery_report` 输入，在 `prompts/executor.md` 增加 `source_evidence` 对齐要求。

**来源任务**：优化 CryptoAgent_QingDao 的 pipeline skill，使后续主智能体设计和代码续写能自动从 `packages/domain/report/src/crypto_agent_domain/report/workflows/orchestrator/docs/` 发现未完成任务。

### 2026-04-24 — 外部代码审查 CLI 必须显式处理数据外传风险

**触发条件**：pipeline 需要调用 Qwen-Code、Codex CLI、Claude CLI 或其他外部代理审查私有代码/文档时。

**原则**：外部 CLI 未被证明为本地只读执行前，不能把项目代码、审查上下文、密钥或私有文档发送出去；若调用被阻断，必须记录阻塞原因，禁止伪造该外部评估者结论。

**改动**：已写入 `SKILL.md` 阶段 4 代码类任务双审协议、`prompts/evaluator.md` 的 Qwen-Code 指引、`rubrics/code.md` 的门槛汇总与落盘要求、`templates/report.md` 的 Qwen-Code 未运行记录要求。

**来源任务**：为 CryptoAgent_QingDao 的 orchestrator 工具系统/上下文工程审查接入 Codex + Qwen-Code 双审时，Qwen-Code CLI 首次调用因项目上下文外传风险被阻断；记录见 `packages/domain/report/src/crypto_agent_domain/report/workflows/orchestrator/docs/pipeline_codex_qwen_review_20260424.md`。



---

## 反向规则（减法）

当某条教训因模型升级或反复证明无用时，编排者在阶段 5 建议删除。 删除条目时必须标注 **删除日期 + 原因**，保留痕迹不直接消失。

### [已删除 YYYY-MM-DD] {原标题}

**删除原因**：{例如"模型 Opus 4.8 已稳定处理此问题，无需约束"}
