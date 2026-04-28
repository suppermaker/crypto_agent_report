# 上下文工程 Harness v2

> 务实版本：优先可落地，最小化对现有代码的侵入。

---

## 1. 新增目录结构（极简）

```
orchestrator/
├── __init__.py          （现有）
├── agent.py             （现有，最终可能被 graph.py 替代）
├── prompts.py           （现有，拆分 STABLE_BLOCK + dynamic_block()）
├── tools.py             （现有，不变）
│
└── context/             # 新增，只有4个文件
    ├── __init__.py
    ├── state.py         # ReportState TypedDict + operator 注解
    ├── snapshot.py      # DataSnapshot 构建 + 目录变更检测 (Filesystem Polling)
    ├── ctx_builder.py   # build_ctx_buffer() 主入口
    └── artifact_store.py # 工具结果落盘 + 摘要提取 + summary table
```

对比原方案：从 5 个子目录 12 个文件 → **1 个子目录 4 个文件**。

---

## 2. 核心文件实现

### 2.1 `context/state.py`

```python
from typing import Annotated, TypedDict
from langgraph.graph.message import add_messages

def replace(_old, new):
    return new

class ReportState(TypedDict):
    # ── Layer 1: 跨 Turn 持久（显式 replace，防堆积）
    thread_id: str
    snapshot: Annotated[dict, replace]
    # snapshot 结构: {data_timestamp, metrics_summary, inode_mtime_hash, file_index, refresh_note, refresh_count}
    
    summaries: Annotated[dict, replace]
    # summaries 结构: {chapter_id: "摘要文本 ≤500字"}
    
    ctx_artifacts: Annotated[dict, replace]
    # ctx_artifacts 结构: {tool_call_id: {summary, path, chapter_id, inline}}
    # 注意：此字段专指"工具调用结果缓存"（用于防止上下文爆炸），
    # 与工具系统方案 WriterArtifactStoreTool 管理的"章节中间产物"（writer_artifacts）无关，
    # 两者不得混用同一字段名。
    
    # ── Layer 2: 每 Turn 重建
    ctx_buffer: Annotated[str, replace]
    current_turn: Annotated[int, replace]
    current_chapter_id: Annotated[str, replace]
    
    # ── 消息历史（LangGraph 原生追加）
    messages: Annotated[list, add_messages]
```

### 2.2 `context/snapshot.py`

```python
import hashlib, os
from pathlib import Path

def build_snapshot(generated_data_path: str, metrics_extractor) -> dict:
    """Turn 0 时调用：构建数据目录初始 Metadata Snapshot"""
    inode_mtime_hash = _inode_mtime_hash(generated_data_path)
    file_index = _scan_file_index(generated_data_path, [".tmp", ".part", ".swp"])
    metrics = metrics_extractor(generated_data_path)  # 业务侧实现
    return {
        "data_timestamp": _now_iso(),
        "metrics_summary": metrics,        # ≤200 tokens 的核心指标文本
        "inode_mtime_hash": inode_mtime_hash,
        "file_index": file_index,
        "data_path": generated_data_path,
        "refresh_note": "",
        "refresh_count": 0,
    }

def check_dir_changed(snapshot: dict) -> bool:
    """
    Filesystem Polling：基于 inode + mtime 比对目录状态指纹。
    比全目录 MD5 性能更优；过滤临时文件后缀防脏读。
    """
    current_hash = _inode_mtime_hash(snapshot["data_path"])
    return current_hash != snapshot["inode_mtime_hash"]

def refresh_snapshot(old_snapshot: dict, config: DirWatchConfig) -> dict | None:
    """
    Metadata Snapshot Diffing：
    - 检测到目录变更时重建 file_index，计算增量（diff）
    - 返回 None 表示无变化；返回新 snapshot dict 表示已刷新
    - refresh_note 只包含增量路径（LRU 裁剪，最多保留最近3次）
    - refresh_count 超过 max_refreshes_per_session 时不再刷新并记录警告
    """
    if old_snapshot.get("refresh_count", 0) >= config.max_refreshes_per_session:
        return None
    if not check_dir_changed(old_snapshot):
        return None
    new_index = _scan_file_index(old_snapshot["data_path"], config.tmp_file_suffixes)
    added = list(set(new_index) - set(old_snapshot.get("file_index", [])))
    return {
        **old_snapshot,
        "inode_mtime_hash": _inode_mtime_hash(old_snapshot["data_path"]),
        "file_index": new_index,
        "refresh_note": f"[file_index refreshed] {len(added)} new file(s): {added[:5]}",
        "refresh_count": old_snapshot.get("refresh_count", 0) + 1,
    }

def _inode_mtime_hash(path: str) -> str:
    """基于 inode + mtime 计算目录指纹，忽略临时文件"""
    import hashlib
    from pathlib import Path
    h = hashlib.md5()
    for f in sorted(Path(path).rglob("*")):
        if f.is_file() and not any(f.name.endswith(s) for s in [".tmp", ".part", ".swp"]):
            h.update(f"{f.stat().st_ino}{f.stat().st_mtime_ns}".encode())
    return h.hexdigest()[:16]
```

### 2.3 `context/artifact_store.py`

> **落盘委托给 ToolSessionStore**：此模块不直接调用 `Path.write_text()`，
> 而是通过 `ToolSessionStore` 接口落盘，与工具系统方案保持统一的 session 写协议。

```python
import json
from tool_system.core.sessions import ToolSessionStore  # 工具系统方案定义的接口

OFFLOAD_THRESHOLD = 2048  # bytes

def store_tool_result(
    tool_call_id: str,
    tool_name: str,
    raw_result: str,
    chapter_id: str,
    thread_id: str,
    session_store: ToolSessionStore,  # 注入，不硬编码路径
) -> dict:
    """
    处理工具调用结果（ctx_artifacts，用于防止上下文爆炸）：
    - 小结果（<2KB）：直接存摘要，不落盘
    - 大结果（>=2KB）：通过 ToolSessionStore 落盘 + 生成摘要
    返回 ctx_artifact entry，调用方写入 state.ctx_artifacts
    """
    entry = {
        "tool_call_id": tool_call_id,
        "tool_name": tool_name,
        "chapter_id": chapter_id,
        "summary": _extract_summary(raw_result, chapter_id),  # ≤500字
        "path": None,
        "inline": True,
    }
    if len(raw_result.encode()) >= OFFLOAD_THRESHOLD:
        key = f"ctx_artifacts/{thread_id}/{tool_call_id}"
        session_store.save(key, {"raw": raw_result})
        entry["path"] = key  # 逻辑键，由 ToolSessionStore 决定物理路径
        entry["inline"] = False
    return entry

def build_summary_table(ctx_artifacts: dict, chapter_id: str | None = None) -> str:
    """
    生成注入 LLM 上下文的工具结果概况表（基于 ctx_artifacts）
    chapter_id=None 时返回全部，否则只返回当前章节相关
    """
    entries = ctx_artifacts.values()
    if chapter_id:
        entries = [e for e in entries if e.get("chapter_id") == chapter_id]
    if not entries:
        return ""
    lines = ["工具调用结果概况（需要详情请调用 read_local_file）："]
    for e in entries:
        status = "✅内联" if e["inline"] else f"📦落盘→{e['path']}"
        lines.append(f"- [{e['tool_name']}] {e['summary'][:80]}... | {status}")
    return "\n".join(lines)

def _extract_summary(raw: str, chapter_id: str) -> str:
    """
    按章节 Schema 提取摘要，降级策略：
    1. 尝试 JSON parse → 按 schema 提取关键字段
    2. 失败 → 截取前 500 字
    """
    try:
        data = json.loads(raw)
        schema = CHAPTER_SUMMARY_SCHEMAS.get(chapter_id, {})
        fields = {k: data.get(k) for k in schema.get("keep_fields", []) if k in data}
        return json.dumps(fields, ensure_ascii=False)[:500]
    except Exception:
        return raw[:500]

# 业务侧按章节配置需保留的字段
CHAPTER_SUMMARY_SCHEMAS: dict[str, dict] = {
    # 示例：
    # "chapter_03_market": {"keep_fields": ["price", "change_24h", "volume"]},
    # "chapter_05_risk": {"keep_fields": ["whale_txs", "large_transfers"]},
}
```

### 2.4 `context/ctx_builder.py`

> **集成说明**：`build_ctx_buffer()` 是工具系统方案中 `DefaultOrchestratorContextProvider.build_context()` 的**内部实现**。
> `DefaultOrchestratorContextProvider` 调用此函数，将结果写入 `ToolExecutionContext.context_snapshot["ctx_buffer"]`，
> 供工具实例在执行时读取当前会话的上下文摘要。

```python
def build_ctx_buffer(
    state: ReportState,
    section_task: dict,
    prev_chapter_id: str | None = None,
) -> str:
    """
    每 Turn 显式重建上下文缓冲，不依赖消息历史堆积
    目标：总长度 ≤ 6000 tokens（约 9000 中文字）
    """
    parts = []

    # 1. 分析基准（~200 tokens）
    snap = state.get("snapshot", {})
    if snap:
        refresh_note = snap.get("refresh_note", "")
        parts.append(
            f"## 分析基准\n"
            f"数据时间戳：{snap.get('data_timestamp', '未知')}\n"
            f"核心指标：{snap.get('metrics_summary', '')}\n"
            + (f"⚠️ {refresh_note}\n" if refresh_note else "")
        )

    # 2. 前置章节摘要（~500 tokens）
    if prev_chapter_id and prev_chapter_id in state.get("summaries", {}):
        parts.append(
            f"## 前章摘要（{prev_chapter_id}）\n"
            f"{state['summaries'][prev_chapter_id]}"
        )

    # 3. 当前任务（~300 tokens）
    parts.append(
        f"## 当前任务\n"
        f"章节：{section_task.get('chapter_id')}\n"
        f"要求：{section_task.get('prompt', '')}"
    )

    # 4. 工具结果概况表（每条 ~100 tokens）
    table = build_summary_table(
        state.get("ctx_artifacts", {}),
        chapter_id=section_task.get("chapter_id"),
    )
    if table:
        parts.append(f"## 工具结果\n{table}")

    return "\n\n".join(parts)
```

---

## 3. Orchestrator 执行流（升级后，简洁版）

```python
async def orchestrator_node(state: ReportState, config: RunnableConfig) -> dict:
    thread_id = state["thread_id"]
    current_turn = state.get("current_turn", 0)
    chapter_id = state.get("current_chapter_id", "")

    # ── Step 1: Turn 0 初始化快照，后续轮询检查目录变更 (Filesystem Polling)
    snapshot = state.get("snapshot", {})
    if current_turn == 0:
        snapshot = build_snapshot(state["generated_data_path"], metrics_extractor)
    else:
        new_snapshot = refresh_snapshot(snapshot, dir_watch_config)
        if new_snapshot:
            snapshot = new_snapshot  # 仅刷新 file_index，已生成章节内容不变

    # ── Step 2: 重建 ctx_buffer（每 Turn 显式，不累积）
    section_task = _get_current_section_task(state)
    prev_chapter_id = _get_prev_chapter_id(state)
    ctx_buffer = build_ctx_buffer(state, section_task, prev_chapter_id)

    # ── Step 3: 组装消息调用 LLM
    system_prompt = STABLE_BLOCK + "\n\n" + dynamic_block(phase="writer")
    response = await llm.ainvoke([
        SystemMessage(content=system_prompt),
        HumanMessage(content=ctx_buffer),
        *state["messages"][-6:],  # 滑动窗口：只保留最近 6 条消息
    ])

    # ── Step 4: 处理工具调用结果
    ctx_artifacts = dict(state.get("ctx_artifacts", {}))
    if response.tool_calls:
        for tc in response.tool_calls:
            raw = str(await execute_tool(tc))
            entry = store_tool_result(tc["id"], tc["name"], raw, chapter_id, thread_id, session_store)
            ctx_artifacts[tc["id"]] = entry

    # ── Step 5: 若章节完成，存摘要
    summaries = dict(state.get("summaries", {}))
    if _is_chapter_complete(response):
        summaries[chapter_id] = _extract_chapter_summary(response.content)

    # ── Step 6: 返回（全部 replace，无堆积）
    return {
        "snapshot": snapshot,
        "summaries": summaries,
        "ctx_artifacts": ctx_artifacts,
        "ctx_buffer": ctx_buffer,
        "messages": [response],          # add_messages 追加
        "current_turn": current_turn + 1,
    }
```

---

## 4. 开发优先级

| 优先级 | 文件 | 工时估算 |
|--------|------|---------|
| P0 | `context/state.py` | 已通过：ReportState replace 字段已落地 |
| P0 | `context/artifact_store.py` | 已通过：ctx_artifacts 摘要与 ToolSessionStore 落盘已落地 |
| P1 | `context/ctx_builder.py` | 已通过：build_ctx_buffer 与工具摘要表已落地 |
| P1 | `context/snapshot.py` | 已通过：Metadata Snapshot 与目录变更检测已落地 |
| P2 | 重构 `agent.py` → `graph.py` | 已通过：上下文感知 StateGraph 接入已落地 |
| P2 | `prompts.py` 拆分 | 已通过：`STABLE_BLOCK` + `dynamic_block()` + 兼容常量已落地 |

**总计约 6天**（对比原方案的 ~15天）。

---

## 5. 消息滑动窗口策略

```python
# 不保留全量消息历史，只取最近 N 条
WINDOW_SIZE = 6  # 约覆盖最近 2-3 Turn 的对话

# ctx_buffer 已包含所有关键信息（快照+摘要+任务），
# 消息历史只用来维持对话连贯性，不用来传递数据
messages_to_send = state["messages"][-WINDOW_SIZE:]
```

这是与原方案最大的差异：**消息历史不是上下文信息的载体，ctx_buffer 才是**。

## 6. P2 执行记录

- 新增 `orchestrator/graph.py`，导出上下文感知 `orchestrator` / `agent` 子图，`agent.py` 保留兼容导出。
- 每次调用前执行 `prepare_context_state()`：
  - Turn 0 基于 `generated_data_path` 构建 snapshot；
  - 后续 Turn 按 `DirWatchConfig.check_every_n_turns` 调用 `refresh_snapshot()`；
  - 每 Turn 重新构建 `ctx_buffer`。
- 模型输入只使用 `ctx_buffer SystemMessage + 最近 6 条消息`，避免历史消息承载业务数据。
- 返回父图时只追加 agent 新产生的消息，不把临时 `ctx_buffer` SystemMessage 写入长期消息历史。
- 对返回状态中的大 `ToolMessage` 调用 `store_tool_result()` 落盘，并把消息内容替换为摘要和逻辑 key。
- 修复实现偏差：Python 标准库没有 `operator.replace`，已改为本地 `replace(old, new) -> new` reducer，保持显式覆写语义。
- `build_ctx_buffer()` 已优先展示 `refresh_notes` 中最近多次刷新记录；无列表时回退到单条 `refresh_note`。
- `build_ctx_buffer()` 已加入确定性预算器：分析基准、前章摘要、当前任务、工具结果表分别按字符预算裁剪，整体 `ctx_buffer` 上限为 9000 字符。
- `prepare_context_state()` 已对 `state.summaries` 做写回前归一化，每条章节摘要稳定限制在 500 字以内。
- 当前验证：`python -m compileall ...` 通过；`uv run pytest packages/domain/report/tests -q` 通过，52 passed。
