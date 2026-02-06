# DP Agent 测试计划

## 目标
- 覆盖 DP 新架构改造后的关键路径：顶层路由、工作流流转、中间件注入、流式输出与 OSS 下发。
- 基于 `UPGRADE_PLAN.md` 的已实现内容验证，并对 DP 代码实际行为进行扩展覆盖。

## 范围
- 代码范围：`crypto_agent_domain.dp` 及其工作流模块。
- 重点能力：
  - 顶层 `StateGraph` + 路由 `create_agent` 的 `Command goto` 行为。
  - `common_chat` / `planner` / `coding` 的中间件与 `with_config(tags=...)`。
  - 子工作流的正常流式输出与前端渲染。
  - OSS 文件下发能力 `return_sandbox_file`（router、common_chat、coding）。

## 环境准备
依赖安装：
```bash
uv sync --all-extras
```

激活环境：
```bash
source .venv/bin/activate
```

配置 `.env`：
需要至少包含 OSS 与索引相关变量，建议覆盖：`S3_ENDPOINT`、`S3_ACCESS_KEY`、`S3_SECRET_KEY`、`INDEX_PATH`。

如需代码检索能力：
```bash
bash scripts/repo_clone.sh
bash scripts/build_index.sh
```

## 外部依赖与真实服务
允许连接真实服务并作为默认测试路径：
- LLM 服务（qwen 系列）。
- 向量库（Milvus，`MILVUS_URI` 及账号/密码需可用）。
- OSS/S3（MinIO 或兼容服务）。

若外部服务不可用，相关用例需标记为 `blocked` 或通过 mock 降级。

## 测试分层与用例（丰富版）
单元级：
- 路由工具选择：`route_to_code_generate` / `route_to_common_chat` 返回 `Command(goto=...)`。
- 路由节点配置：router 使用 `create_agent` 且可编译进 `StateGraph`。
- 中间件注入：`build_chat_middlewares` / `build_planner_middlewares` / `build_coding_middlewares` 在 backend 有无时行为正确。
- skills 路径：`utils/paths.py` 返回 DP 包根目录下的 `skills/`。

集成级：
- common_chat E2E：问答类问题可通过 `common_chat` 正常响应。
- code_generate 流转：规划阶段进入 coding 并完成代码生成或分析。
- 流式输出：子工作流输出可正常流式渲染。
- OSS 下发：在 `router` / `common_chat` / `coding` 调用 `return_sandbox_file` 返回可下载链接。

手工冒烟：
- 纯知识问答场景。
- 纯代码生成场景。
- 混合场景（路由根据主要意图选择工作流）。
- `internal::progress` 标签不污染用户输出。

## 分步执行计划（可逐步完成）
**阶段 1：结构与配置自检**
命令：
```bash
rg -n "build_graph|create_agent|build_.*_graph" v3.x/newest/CryptoAgent/packages/domain/dp/src/crypto_agent_domain/dp
rg -n "build_chat_middlewares|build_planner_middlewares|build_coding_middlewares" v3.x/newest/CryptoAgent/packages/domain/dp/src/crypto_agent_domain/dp
rg -n "get_skills_dir|return_sandbox_file" v3.x/newest/CryptoAgent/packages/domain/dp/src/crypto_agent_domain/dp
```
验收标准：顶层与子工作流均通过 `create_agent + middleware + with_config` 构建，OSS 工具注入点正确，skills 路径指向 DP 包内目录。

**阶段 2：路由与流式输出**
执行方式：交互式（推荐）或 pytest。
```bash
langgraph dev --allow-blocking
```
验收标准：路由跳转正确，子工作流输出可在前端持续流式渲染，无重复回答。

**阶段 3：工作流联调**
验证输入示例（可任选）：
- common_chat：`解释差分隐私的 epsilon-delta 含义。`
- code_generate：`请给出拉普拉斯机制的 Python 实现。`
验收标准：路由命中正确子工作流，`planner -> coding` 流转可观察。

**阶段 4：OSS 文件下发**
准备一个沙箱内文件路径（可通过技能脚本或已有工具创建），调用 `return_sandbox_file`。
验收标准：返回 OSS 预签名链接且可在有效期内访问。

**阶段 5：边界与回归**
执行方式：
```bash
pytest v3.x/newest/CryptoAgent/packages/domain/dp/src/crypto_agent_domain/dp/tests -q
```
验收标准：backend 为空时不中断，`internal::progress` 标签不导致重复输出或干扰前端。

## 执行方式
pytest 执行：
```bash
pytest v3.x/newest/CryptoAgent/packages/domain/dp/src/crypto_agent_domain/dp/tests -q
```

交互式验证：
```bash
langgraph dev --allow-blocking
uv run backend-start
```

## 结果记录
记录每条用例的期望与实际，注明是否依赖外部服务，失败时提供最小可复现输入与日志片段。

## 后续扩展
- 增加 `planning` / `coding` 的性能与超时测试。
- 增加 `SkillsMiddleware` 中技能脚本的功能验证用例。
