# 上下文工程 Spec v2

> 本版本基于 Claude × Qwen 可行性讨论后重写，核心原则：**务实落地优先，不追求完美分层**。

---

## 1. 核心问题（只有三个）

| # | 问题 | 影响 |
|---|------|------|
| P1 | 工具调用原始结果体积大（链上数据 JSON 几十 KB） | 5-10 Turn 后 context 必爆 |
| P2 | LangGraph State 默认叠加，历史 Tool Output 指数堆积 | 无显式覆写则 OOM |
| P3 | 多 Turn 报告生成期间行情突变，前后章节数据割裂 | 结论矛盾，报告失去严谨性 |

---

## 2. 解决方案：三件事

### 2.1 工具结果：落盘 + 摘要注入

原始结果**绝不进 Prompt**。工具执行后立即：

1. 原始 JSON 写盘（通过 ToolSessionStore）：逻辑键 `ctx_artifacts/{thread_id}/{tool_call_id}`
2. 提取章节维度摘要（≤500字）：按章节配置 Schema 决定保留哪些字段
   - 趋势类 → 保留统计值（均值、涨跌幅）
   - 风险类 → 保留原始关键标识（Tx Hash、地址）
3. 上下文只注入摘要 + 路径引用，需要详情时 agent 调 `read_local_file`

### 2.2 LangGraph State：显式 replace，不累加

实现说明：Python 标准库没有 `operator.replace`。代码中使用
`context.state.replace(old, new) -> new` 作为 LangGraph reducer，实现与
原方案相同的“显式覆写、不累加”语义。

```python
class ReportState(TypedDict):
    snapshot: Annotated[dict, replace]                # 基准快照，覆写不累加
    summaries: Annotated[dict, replace]               # {ch_id: 摘要文本}，覆写不累加
    ctx_buffer: Annotated[str, replace]               # 当前 Turn 的紧凑上下文，每 Turn 重建
    messages: Annotated[list, add_messages]           # 消息追加（LangGraph 原生）
    current_turn: Annotated[int, replace]
    ctx_artifacts: Annotated[dict, replace]           # {tool_call_id: {summary, path, chapter_id, inline}}
    # ctx_artifacts 专指工具调用结果缓存（防上下文爆炸），与 WriterArtifactStoreTool 管理的章节产物无关
```

**关键**：`snapshot`、`summaries`、`ctx_buffer`、`ctx_artifacts` 全部用 `replace` reducer，禁止自动累加。

### 2.3 数据一致性：Metadata Snapshot + 运行时目录变更检测

- **Turn 0**：扫描 `generated_data_path`，基于 `inode + mtime` 构建目录状态指纹（`inode_mtime_hash`），记录初始 `file_index`，写入 `state.snapshot`
- **Turn N（Filesystem Polling）**：每隔 `check_every_n_turns` 个 Turn 重新计算 `inode_mtime_hash`，与 snapshot 中的值比对
  - **无变化**：沿用当前 snapshot，不做任何操作
  - **有变化（新增或修改文件）**：
    1. 计算增量文件列表（新 `file_index` diff 旧 `file_index`）
    2. 更新 `snapshot.file_index` 和 `snapshot.inode_mtime_hash`
    3. 将增量路径写入 `snapshot.refresh_note`，作为 system-reminder 注入 LLM
    4. 已生成章节的内容**不受影响**

**边界条件（来自 Qwen Review）**：

| 边界 | 处理方式 |
|------|---------|
| 脏读（外部进程未完成写入） | 过滤临时后缀 `.tmp` / `.part` / `.swp`，文件大小稳定后才纳入 index |
| Checkpointer 一致性 | `file_index` 须纳入 LangGraph 持久化 State，防止图回放时与磁盘脱节 |
| refresh_note 膨胀 | 只追加增量路径（diff），做 LRU 裁剪，最多保留最近 3 次刷新记录 |

---

## 3. 上下文构建：每 Turn 显式重建

每次 LLM 调用前，`build_ctx_buffer()` 显式组装（不依赖消息历史堆积）：

```
[分析基准]
时间戳：{snapshot.data_timestamp}
核心指标：{snapshot.metrics_summary}  （≤200 tokens）

[前置章节摘要]
{summaries.get(prev_chapter_id, "无")}  （≤500 tokens）

[当前任务]
章节：{section_task.chapter_id}
要求：{section_task.prompt}

[可用工具结果]
{artifacts_summary_table}  （每条 ≤100 tokens）
```

总计 budget：`基准(200) + 前章摘要(500) + 任务(300) + 工具摘要表(N×100) + 输出预留(4096)` = 可控

---

## 4. System Prompt 分层（轻量版）

不搞复杂的 stable/dynamic 分离机制，只做一件事：

```python
SYSTEM_PROMPT = STABLE_BLOCK + "\n\n" + dynamic_block(phase, language, flags)
```

`STABLE_BLOCK` 内容固定（角色、规则、输出格式），`dynamic_block` 每次构建但体积极小（< 200 tokens）。前缀尽量稳定，有利于 DashScope 的上下文缓存。

---

## 5. 验收标准

### 硬闸门

- [x] Turn 5 时 `ctx_buffer` token 数 < 6000（不随 Turn 数线性增长）
- [x] `state.snapshot` 类型为 `dict`（`replace` reducer 覆写，无历史堆积）
- [x] 工具结果 > 2KB 时 `ctx_artifacts/` 目录（或 ToolSessionStore 对应存储键前缀）存在对应记录
- [x] `state.summaries` 中每条摘要长度 ≤ 500 字
- [x] `ReportState` 中无 `Annotated[list, operator.add]` 修饰的大字段

### 软验收

- `artifacts_summary_table` 是否让 agent 准确识别哪条需要 `read_local_file`
- 快照摘要是否保留了足够的关键数值（价格、涨跌幅、链上核心指标）
- 目录变更触发时前后章节是否有 `refresh_note` 的上下文提示

---

## 6. 不做什么（主动约束）

| 放弃的设计 | 理由 |
|------------|------|
| ContextPackage 复杂分层对象 | 与 LangGraph TypedDict 摩擦大，开发成本高 |
| RefreshPolicy 多档枚举 | 过度设计，目录变更检测（Metadata Snapshot Diffing）机制已够用 |
| DependencyProjection 三档自动降级 | 简化为：摘要 dict 直接 replace，不需要投影档位 |
| simulate_tokenize 精确计算 | 用保守的字符数估算（1 token ≈ 1.5 中文字）足够 |
| Anthropic prompt caching | 当前用 Qwen，等切换 Claude API 时再做 |

---

## 7. 命名边界（与工具系统方案对齐）

### 7.1 artifacts 的两个含义（必须区分）

本方案中的 `ReportState.ctx_artifacts` 专指**工具调用结果缓存**（ctx_artifacts）：

- 键：`tool_call_id`（工具调用 ID）
- 值：`{summary, path, chapter_id, inline}`
- 用途：防止工具原始结果撑爆 LLM 上下文
- 落盘路径：`output/ctx_artifacts/{thread_id}/{tool_call_id}.json`

**与工具系统方案的 `WriterArtifactStoreTool` 完全不同**：
- `WriterArtifactStoreTool` 管理的是**章节中间产物**（writer_artifacts），即 writer 节点生成的章节内容文件
- 键：章节 ID，非 tool_call_id
- 用途：章节生成结果持久化，供后续章节依赖读取
- 两者在代码中必须使用不同的字段名和路径前缀，不得混用

### 7.2 与工具系统的集成边界

本方案的 `artifact_store.py` 负责 ctx_artifacts 的落盘与摘要提取。其底层文件读写**委托给 `ToolSessionStore`** 实现，不直接调用 `Path.write_text()`：

- `artifact_store.py` 调用 `ToolSessionStore.save(key, data)` 落盘
- `ToolSessionStore` 的默认实现（`FileSessionStore`）负责具体路径和格式
- 好处：将来切换到 Redis/DB 存储时，`artifact_store.py` 无需修改

本方案的 `ctx_builder.py`（`build_ctx_buffer()` 函数）是工具系统方案中 `DefaultOrchestratorContextProvider.build_context()` 的**内部实现**：

- `DefaultOrchestratorContextProvider.build_context(config, state, params)` 调用 `build_ctx_buffer(state, ...)` 构建上下文文本
- 构建结果赋值给 `ToolExecutionContext.context_snapshot["ctx_buffer"]`
- 工具系统的工具实例如需读取当前上下文摘要，从 `context.context_snapshot["ctx_buffer"]` 取值
