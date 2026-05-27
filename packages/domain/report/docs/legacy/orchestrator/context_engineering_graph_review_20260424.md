# Context Engineering Graph Review

日期：2026-04-24

## 结论

本轮完成上下文工程 P2：`agent.py -> graph.py` 的真实 LangGraph 编排接入。

核心能力已经接入运行时：

- Turn 0 基于 `generated_data_path` 构建 metadata snapshot。
- 后续 turn 按 `DirWatchConfig` 调用 `refresh_snapshot()`。
- 每 turn 重建 `ctx_buffer`。
- 模型输入使用 `ctx_buffer SystemMessage + 最近 6 条消息`。
- 返回父图时只追加 agent 新消息，不把临时 `ctx_buffer` 写入长期消息历史。
- 大 `ToolMessage` 返回后通过 `store_tool_result()` 落盘，并替换为摘要和逻辑 key。
- 修复 `operator.replace` 实现偏差：改为本地 `replace(old, new) -> new` reducer，并用 LangGraph 测试验证覆写语义。

## 修改范围

- `workflows/orchestrator/graph.py`
  - 新增上下文感知 orchestrator StateGraph。
  - 新增 `prepare_context_state()`、`run_context_aware_agent()`。
  - 新增消息滑动窗口和大 ToolMessage 瘦身逻辑。

- `workflows/orchestrator/agent.py`
  - 改为兼容导出 `graph.py` 中的 `orchestrator` / `agent`。

- `workflows/orchestrator/context/state.py`
  - 新增本地 `replace()` reducer。
  - 所有大字段改用本地 replace reducer，避免 `operator.replace` 在 LangGraph schema 解析时失败。

- `workflows/orchestrator/context/ctx_builder.py`
  - `refresh_notes` 存在时优先展示最近多次刷新记录。

- `tests/workflows/orchestrator/test_context_engineering.py`
  - 覆盖 snapshot、refresh notes LRU、ctx_buffer、replace reducer、消息窗口、大 ToolMessage 落盘。

- `docs/上下文工程方案/*`
  - 同步 `operator.replace` 到本地 `replace` reducer 的真实实现口径。
  - 更新 P2 执行记录。

## Codex 验证

```bash
python -m compileall packages/domain/report/src/crypto_agent_domain/report/tools \
  packages/domain/report/src/crypto_agent_domain/report/workflows/orchestrator \
  packages/domain/report/src/crypto_agent_domain/report/workflows/report_generation/preprocessor/RAG/embedding.py \
  packages/domain/report/src/crypto_agent_domain/report/workflows/report_generation/preprocessor/graph.py \
  packages/domain/report/src/crypto_agent_domain/report/workflows/report_generation/writer/graph.py
```

结果：通过。

```bash
uv run pytest packages/domain/report/tests/tools packages/domain/report/tests/workflows/orchestrator -q
```

结果：`43 passed`，存在 3 个既有 Starlette deprecation warnings。

## Qwen-Code Review

Qwen-Code 首轮审查提出 5 个关注点：

| Qwen-Code 问题 | Codex 裁决 | 处理 |
|---|---|---|
| `ctx_buffer` 作为 `HumanMessage` 注入不够严谨 | 接受 | 已改为 `SystemMessage(content=ctx_buffer)` |
| `ctx_artifacts` 无 LRU 裁剪 | 部分接受 | 当前只保存摘要和逻辑 key，原文落盘；是否裁剪会影响旧工具结果可追溯，列为非阻塞后续策略项 |
| `refresh_notes` 未被 ctx_buffer 使用 | 接受 | `build_ctx_buffer()` 已优先展示 `refresh_notes`，无列表时回退 `refresh_note` |
| 缺少 replace reducer 行为测试 | 接受 | 新增 LangGraph StateGraph 测试验证大字段覆写 |
| `current_turn` 与 refresh 检查时序 | 反驳 | 当前实现先按当前 turn 判断再返回 `current_turn + 1`，Turn 0 初始化、Turn N 刷新语义清晰；测试覆盖常规刷新路径 |

Qwen-Code 复核结论：

- `ctx_buffer` 已使用 `SystemMessage`。
- `refresh_notes` 已进入 `ctx_buffer`。
- replace reducer 行为测试已补齐。
- 完整相关测试 `42 passed` 时已通过；随后补充 refresh_notes LRU 测试后本地验证为 `43 passed`。
- `ctx_artifacts` LRU 与 `OFFLOAD_THRESHOLD` 调优为非阻塞后续项。

## 剩余风险

- `ctx_artifacts` 当前不做 LRU 裁剪。状态内只保留摘要和逻辑 key，原始内容由 `ToolSessionStore` 管理；是否裁剪引用需要结合真实长会话使用模式决定。
- `OFFLOAD_THRESHOLD_BYTES=2048` 暂未基于真实报告生成负载调优。
- 仍建议做一次真实 orchestrator 调用 smoke 验证，覆盖工具调用、多 turn、snapshot refresh 与父图路由。
