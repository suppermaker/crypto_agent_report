# Context Budget Review Record

## 变更范围

- `ctx_builder.py` 新增确定性上下文预算器，按分析基准、前章摘要、当前任务、工具结果表分段裁剪，并限制整体 `ctx_buffer` 长度。
- 新增 `clamp_summaries()`，在 `prepare_context_state()` 写回前归一化 `state.summaries`，保证每条章节摘要不超过 500 字。
- 补充上下文工程测试，覆盖 `ctx_buffer` 上限、前章摘要裁剪、`summaries` state 归一化。
- 更新上下文工程 Spec/Harness 的硬闸门状态与验证结果。

## Codex 审查

结论：无 P0/P1 阻塞问题。

- 裁剪算法按字段分段预算，不是对最终字符串做无结构截断。
- `ctx_buffer` 仍保留 `分析基准 / 当前任务 / 工具结果` 等段落标识。
- `summaries` 通过 replace patch 写回，避免旧 state 中超长摘要继续传播。
- 本地机械验证通过。

## Qwen-Code Review

Qwen-Code 未实际完成审查。

阻塞原因分类：`账户/服务端拒绝`

实际调用：

```bash
scripts/qwen_review.sh /tmp/qwen-review-context-budget.diff
```

结果：

- Qwen CLI 已启动并进入服务端请求阶段。
- DashScope/Model Studio 返回 `400 Access denied`，错误详情为 `overdue-payment`。
- 未产生 Qwen-Code 问题清单，未伪造 Qwen-Code 结论。

## 验证

- `python -m compileall packages/domain/report/src/crypto_agent_domain/report/workflows/orchestrator packages/domain/report/tests/workflows/orchestrator/test_context_engineering.py` 通过。
- `uv run pytest packages/domain/report/tests/workflows/orchestrator/test_context_engineering.py -q` 通过，`14 passed`。
- `uv run pytest packages/domain/report/tests -q` 通过，`52 passed`，仅有 Starlette deprecation warnings。

## 剩余风险

- 当前预算按字符数近似 token 预算；中文报告场景下 9000 字符约束用于压住 6000 token 级别目标。
- Qwen-Code 因账户状态未参与本轮实际评估。
