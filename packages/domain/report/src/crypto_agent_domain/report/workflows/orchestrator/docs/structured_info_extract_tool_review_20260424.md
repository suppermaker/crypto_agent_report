# StructuredInfoExtractTool Review Record

## 变更范围

- 新增 `StructuredInfoExtractTool`，用于将 preprocessor 的 chunk 抽取、JSON 对象解析、跨 chunk 冲突消解收口到内部工具。
- `preprocessor/graph.py` 的 `parse_user_info` 改为通过 `ToolExecutor` 调用 `StructuredInfoExtractTool`，graph 只负责准备参数、合并 `merged_info` 与章节映射结果。
- 更新工具导出和默认 registry 注册。
- 新增单测覆盖代码围栏 JSON 解析、结构化抽取/冲突消解、非法 JSON issues 记录。
- 更新工具系统 Spec/Harness 中 preprocessor 内部工具进度。

## Codex 审查

结论：无 P0/P1 阻塞问题。

- 工具符合 `BaseTool` 契约：声明了 `input_model`、`output_model`、`exposure`、只读/并发安全语义，并通过 `ToolExecutor` 固定链路执行。
- JSON 处理不再使用二次 LLM 修复或静默兜底；解析失败进入结构化 `issues`，避免 graph 层吞错。
- `parse_user_info` 不再直接管理 chunk/prompt 级 `model.ainvoke()` 与 `json.loads()`，结构化抽取边界已进入 `report_tools`。
- 导出链路已覆盖 `report_tools/__init__.py`、`tools/__init__.py`、`build_default_tool_registry()`。

## Qwen-Code Review

Qwen-Code 未实际参与审查。

阻塞原因分类：`安全阻断`

阻塞原因：

- 调用 `npx @qwen-code/qwen-code --auth-type openai --approval-mode plan --output-format text --bare ...` 时，安全审查器拒绝执行。
- 拒绝理由为：该动作可能把私有 workspace 代码和文档发送到不受信任的外部服务，存在高风险数据外传。
- 已停止实际调用，未使用替代外传方式，未伪造 Qwen-Code 结论。

原计划允许读取范围：

- `packages/domain/report/src/crypto_agent_domain/report/tools/report_tools/structured_info_extract_tool/`
- `packages/domain/report/src/crypto_agent_domain/report/workflows/report_generation/preprocessor/graph.py`
- `packages/domain/report/src/crypto_agent_domain/report/tools/__init__.py`
- `packages/domain/report/src/crypto_agent_domain/report/tools/report_tools/__init__.py`
- `packages/domain/report/tests/tools/test_structured_info_extract_tool.py`
- `packages/domain/report/src/crypto_agent_domain/report/workflows/orchestrator/docs/工具系统方案/01_工具系统Spec.md`
- `packages/domain/report/src/crypto_agent_domain/report/workflows/orchestrator/docs/工具系统方案/02_工具系统Harness.md`

明确禁止范围：

- `.env`
- 密钥、凭据、token
- 无关私有目录
- 自动修改文件
- 破坏性命令

## 验证

- `python -m compileall packages/domain/report/src/crypto_agent_domain/report/tools packages/domain/report/src/crypto_agent_domain/report/workflows/report_generation/preprocessor` 通过。
- `uv run pytest packages/domain/report/tests -q` 通过，`46 passed`，仅有 Starlette deprecation warnings。

## 剩余风险

- Qwen-Code 因安全策略未能实际给出异源意见；本轮仅有 Codex 本地审查与机械验证。
- 结构化抽取 issues 当前只打印，不写回长期 state；若后续需要 UI 展示抽取失败原因，应新增显式 state 字段或审计事件。
