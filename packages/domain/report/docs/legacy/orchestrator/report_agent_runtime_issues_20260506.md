# 报告智能体运行时问题诊断（2026-05-06）

## 概览

通过端到端追踪 `apps/backend → packages/core/runtime/services/chat → packages/domain/report/agent.py → workflows/orchestrator/graph.py → services/*.py → lifecycle/store.py` 这一条路径，定位到当前阻碍"生成报告"链路跑通的真实问题。

调用栈摘要（线上路径）：

```
POST /v1/chat/completions
  └─ chat_service.stream_chat(messages, model="密测智能体", chat_id, user_id)
       └─ AgentRegistry["密测智能体"] = REPORTAgent
            └─ router_node  ─┬─ 启发式: _is_report_material_collection_intent → route_to_manage_materials
                              ├─ 启发式: _is_explicit_generate_report_intent → route_to_generate_report
                              └─ LLM bind_tools → 5 个 route_to_*
            └─ orchestrator_subgraph(state.update={orchestrator_lifecycle, intent_kind})
                 └─ graph.py: load_session → parse_intent → … → publish_report
```

**根因结论：单纯通过 `/v1/chat/completions` 这条路径，绝大多数"生成报告"调用会在 `prepare_generation_context` 或 `write_chapters` 之前/之中以"lifecycle_status=failed"短路，无法走到 `render_report → audit_report → publish_report`。**

下面按"必然阻断"/"条件性失败"/"稳定性隐患"三档列出具体问题。

---

## 一、必然阻断报告生成的硬错误

### H1. `_BASE_AGENT` 在模块导入期实例化，强依赖 LLM 网络/凭证

**位置**：`workflows/orchestrator/graph.py:66-71`

```python
_BASE_AGENT = create_agent(
    model=qwen3_max,
    tools=[read_local_file, run_image_agent_tool],
    system_prompt=build_system_prompt(phase="orchestrator"),
    state_schema=ReportState,
)
```

**症状**：进程启动时执行；`qwen3_max` 在 `packages/infra/.../llm/completion/qwen.py:5-13` 也是模块级实例（`os.getenv("QWEN_API_KEY")`，未设置时 `api_key=None`）。`create_agent` 不会因为 `api_key=None` 立刻报错，但任何后续无 lifecycle 的 orchestrator 调用都会在第一次 `runtime_agent.ainvoke` 抛 401。

**根因**：将"客户端"和"图节点逻辑"绑死在模块加载期，不是 lazy 构造。

**修复建议**：把 `_BASE_AGENT = …` 改成 `@lru_cache` 函数 `_get_base_agent()`，在 `orchestrator_node` 第一次被调用时构造；同时让 LLM client 工厂在 `os.getenv` 缺失时显式 `raise` 而不是静默吞掉。

---

### H2. `chat_service` 的 `_get_or_create_agent` 把 `request.model` 强制改为 "密测智能体"，但只透传 `thread_id/user_id`

**位置**：`apps/backend/src/crypto_agent_backend/api/endpoints.py:63`、`packages/core/src/crypto_agent_core/runtime/services/chat.py:65`

```python
# endpoints.py
request.model = "密测智能体"
...
async for event in chat_service.stream_chat(messages=..., model=request.model, chat_id=chat_id, user_id=user_id)

# chat.py
config={"recursion_limit": 80, "configurable": {"thread_id": chat_id, "user_id": user_id}}
```

**症状**：`configurable` 里**只有** `thread_id` 与 `user_id`，没有任何报告生命周期路径。`graph.py::_lifecycle_runtime_config` 的 `setdefault` 会把所有路径回填为默认值（`Path.cwd() / "output" / "report_orchestrator"`）。但是：

1. `online_edit_base_api`、`user_jump_url` 缺失（落到 `os.environ.get(...)`）。
2. `chapter_ids` 缺失 → `_chapter_generation_mode` 默认返回 `"with_llm"` → 触发下一项 H3。
3. `initial_generated_data` 缺失 → 退路缺失，详见 H4。

**根因**：后端入口和 orchestrator runtime config 之间没有契约。`/v1/chat/completions` 的请求体里也没有任何透传 `configurable` 的字段。

**修复建议**：要么在 `ChatCompletionRequest` 中扩展 `configurable: dict` 字段，由前端控制路径；要么在 `chat_service.stream_chat` 注入一份适配 orchestrator 的默认 `configurable`（包含 `chapter_ids`、`template_roots`、`render_output_root` 等）。

---

### H3. `with_llm` 章节写作硬依赖外部 LLM env，链路里没有降级

**位置**：`workflows/orchestrator/graph.py:632-660`、`services/chapter_writing.py:280-319`、`tools/runtime/clients/report_clients.py:48-49,154-155,185-193`

```python
# graph.py
generation_mode = _chapter_generation_mode(state, cfg)   # 默认 with_llm
writer_llm = cfg.get("writer_llm")
if generation_mode == "with_llm" and writer_llm is None:
    writer_llm = build_default_report_client_provider().build_writer_llm()
```

```python
# report_clients.py
WRITER_CHAT_MODEL = ChatModelSpec(model="qwen-max", temperature=0.1)
def _build_chat_model(spec): return ChatOpenAI(model=spec.model, api_key=os.getenv("QWEN_API_KEY"), base_url=os.getenv("QWEN_BASE_URL"))
```

```python
# chapter_writing.py
response = await writer_llm.ainvoke([SystemMessage(...), HumanMessage(context_text)], config={"callbacks": []})
parsed = json.loads(str(response.content).strip())
if not isinstance(parsed, dict):
    raise ChapterWritingError(chapter_id, "writer response must be a JSON object.")
```

**症状**：

* 缺 `QWEN_API_KEY`/`QWEN_BASE_URL` → 第一次 `ainvoke` 401。
* 模型偶发返回非 JSON（带 markdown 围栏、思考链等）→ `json.loads` 抛 → 直接 `ChapterWritingError`，整个 `write_chapters_node` 返回 `lifecycle_status=failed`，整次生成终结。

**根因**：(1) 默认进入 LLM 模式而不是确定性模式；(2) JSON 解析无重试 / 无围栏剥离；(3) `STRICT_JSON_SUFFIX` 只是 prompt 约束，对真实模型不构成保证。

**修复建议**：

1. 默认对未配置 LLM 的部署（生产前）走 `deterministic_only`；或在 LLM 缺失时自动降级。
2. 用统一的 `extract_json_block(text)` 把 ```json ``` 围栏剥掉再 parse；解析失败重试 1 次（带"上次输出非合法 JSON"提示）。
3. 单章节失败应可降级为占位内容 + 在 `gate_results` 里记录 issue，而不是把整篇报告整体置为 failed。

---

### H4. 启发式 router 让"生成"指令直接跳过物料摄取

**位置**：`workflows/report/agent.py:36-69`、`graph.py:584-613`

`_is_explicit_generate_report_intent` 命中 `(密测报告/密评报告/测评报告/报告正文/...)` × `(生成/输出/导出/渲染/...)` 时，立刻 `route_to_generate_report` 进入 `intent=generate_report`。

`prepare_generation_context_node` 拿到的 session 此时往往**没有任何 evidence**：

```python
result = await DataCollectionService().load_for_generation(session, _data_collection_input(state, cfg))
if result.status != "succeeded":
    initial_generated_data = dict(state.get("initial_generated_data") or cfg.get("initial_generated_data") or {})
    if initial_generated_data:
        return {... "collection_source": "initial_generated_data"}
    message = "报告生成未开始：尚未找到已提取或已确认的报告数据。请先提供材料完成信息提取。"
    return {"service_result": result, "lifecycle_status": "failed", ...}
```

而 `data_collection.py:104-117` 在 `online_edit_base_api` 缺失、`key_info_chapter`/`core_info`/`system_key_info_chapter2` 全空时，恒返回 `EVIDENCE_NOT_FOUND`。同时 `chat_service` 也不会向 state 注入 `initial_generated_data`。

**症状**：用户一句"请生成密测报告"，启发式直接命中 → 没有材料 → 失败消息 "报告生成未开始：尚未找到已提取或已确认的报告数据。" → END。**这正是用户反馈"甚至不能生成报告"的最常见出口。**

**修复建议**：

1. 启发式触发 `route_to_generate_report` 前，要求 session.evidence_index 非空或 `online_edit_base_api` 可用，否则改走 `route_to_manage_materials` 并提示用户补材料。
2. 把"用户上一轮已经提供过材料但还没显式确认"这种状态显式建模成 `pending_confirmation`，避免在同一轮里被启发式直接跳过。

---

### H5. `FileReportLifecycleStore.from_root` 仅支持 Linux

**位置**：`workflows/orchestrator/lifecycle/store.py:71-72`

```python
if os.name != "posix" or platform.system() != "Linux":
    raise RuntimeError("FileReportLifecycleStore.from_root requires Linux/POSIX file locking semantics.")
```

**症状**：在 macOS / Windows 直接报 `RuntimeError`，且发生在 `load_session_node` 第一行，整个生命周期路径不可用。生产 Linux 部署当前 OK，但任何开发者在本机调试都被卡死。

**修复建议**：抽出 `LifecycleLock` 接口（已有 `PosixFileLifecycleLock`），增加一个 `ThreadingLifecycleLock` fallback；macOS/Windows 走 fallback + warning 而不是直接拒绝。

---

### H6. `PLACEHOLDER_IDS` 拒绝大量常见 thread_id / user_id

**位置**：`workflows/orchestrator/lifecycle/constants.py:6-30`、`gates.py:14-24`

```python
PLACEHOLDER_IDS = frozenset({"admin","anonymous","default","default_thread","default_user",
"demo","dummy","example","fake","guest","localhost","mock","unknown","unknown_thread",
"none","null","root","sample","system","test","placeholder"})
```

**症状**：如果上游系统传入 `chat_id="test"`、`user_id="admin"` / `"system"` / `"default"`，`validate_thread_id` 或 `validate_user_id` 直接抛 `LifecycleError`，`load_session_node` 进 except 路径返回 "报告生成未完成：会话初始化失败"。OpenWebUI 等前端把当前登录账号叫 "admin" 是非常常见的。

**修复建议**：把"占位 ID"改为只在用 ID 拼路径前做转义检查；或者 down-grade 成 warning 并自动加随机 suffix。强行拒绝合法用户名是过度防御。

---

## 二、条件性失败（特定输入或配置下生效）

### C1. 渲染服务的 `template_path` 必须落在 `template_roots` 内

**位置**：`services/rendering.py:99-109`

```python
if not any(_is_relative_to(template_path, root) for root in roots):
    raise ValueError("template_path is outside allowed template roots.")
```

`graph.py::_lifecycle_runtime_config` 默认 `template_roots=[DEFAULT_TEMPLATE_ROOT]`。但 `_extract_docx_path_from_text` 会从用户消息里 regex 出任意 `*.docx` 路径作为 `template_path`，几乎一定不在默认根目录下 → 渲染失败。

**修复建议**：当用户给出自定义模板路径时，自动把其父目录加入 `template_roots`（前提是绝对路径解析不含 symlink），而不是直接拒绝。

### C2. `output_root` / `report_draft_roots` / `final_report_roots` 之间需要严格一致

**位置**：`services/rendering.py:111-118`、`services/publishing.py:176-187`、`services/auditing.py:80-89`

`_lifecycle_runtime_config` 默认值是一致的，但只要调用方覆盖其中一个（例如只设置 `render_output_dir` 而忘了同步 `report_draft_roots`），后续 audit/publish 就会以 "report_draft_roots is required" 或 "file path is outside allowed roots" 短路。

**修复建议**：把这组路径合并成一个 `RenderingPaths` dataclass，提供一次性构造和单一入口；避免分散校验。

### C3. `online_edit_base_api` 配置一旦失败，"manage_materials" 链路被堵死

**位置**：`services/data_collection.py:72-90`

```python
report_response = await self.http.post(f"{base_url}/file/saveReport", json=report_payload)
measured_response = await self.http.post(f"{base_url}/measured/save", json=measured_payload)
_raise_for_status(report_response, "file/saveReport")
_raise_for_status(measured_response, "measured/save")
```

* 远端 4xx/5xx 直接 raise → 当前轮 `lifecycle_status=failed`，提示"报告材料已提取，但同步数据收集系统失败"。
* `requests.request` 没设 timeout（参见 `report_clients.py:73-80`）→ 远端慢 = FastAPI worker 阻塞。

**修复建议**：在 `ReportHttpClient.__init__` 给 `requests.request` 一个默认 timeout（比如 `(5, 30)`），并在 4xx 上做有限次重试；保留可恢复路径"materials saved locally, online sync deferred"，让用户后面还能走"确认生成"。

### C4. `audit_result.passed=False` 时仍照常发布

**位置**：`graph.py::audit_report_node:685-700`

```python
if result.status != "succeeded":
    return {"service_result": result, "lifecycle_status": "failed"}
return {"service_result": result, "audit_result": result.data["audit_result"], ...}
```

`ReportAuditingService.audit` 只有在抛异常时才返回 `failed`；审核发现问题（`passed=False`）仍然 `status="succeeded"`。`publishing._build_artifact` 会用 `ArtifactStatus.REVIEWED` 直接发布。**审核形同虚设。**

**修复建议**：路由层加一个"audit_passed" gate，`audit_result.passed=False` 时跳到 `END` 并把问题写回 `final_message`。

### C5. `_route_after_ingest` 对 `GENERATE_REPORT` 的分支永远走不到

**位置**：`graph.py:488-494`、`graph.py:467-479`

`_route_intent` 已经把 `GENERATE_REPORT` 引到 `prepare_generation_context`，根本不进 `ingest_materials`。`_route_after_ingest` 里 `else: return "continue"` → `plan_report` 这条边其实是 dead code。

如果将来想"同一轮提取材料并直接生成"，需要 (a) `_route_intent` 也允许 `GENERATE_REPORT` 走 `ingest_materials`，(b) `_route_after_ingest` 路径正确。否则保留这条 edge 是误导。

**修复建议**：要么删掉这条死分支，要么让 router 真正复用它。

---

## 三、稳定性 / 设计隐患

### S1. `_runtime_messages` 在 ctx_buffer 之外可能再叠加 SystemMessage

**位置**：`graph.py:291-294`

```python
window = list(state.get("messages") or [])[-WINDOW_SIZE:]
return [SystemMessage(content=ctx_buffer)] + window
```

如果 `messages` 末尾保留了上一轮的 SystemMessage，本轮就会有两个 SystemMessage 叠加。LangGraph 的 `create_agent` 还会再注入它自己的 system_prompt（来自 `_BASE_AGENT` 的 build_system_prompt）→ 实际是 3 个 system 段落，对 Qwen 这类模型不友好。

### S2. 新消息切片可能错位

**位置**：`graph.py:357-360`

```python
result_messages = list((result or {}).get("messages") or [])
new_messages = result_messages[len(runtime_messages) :]
```

依赖 `create_agent` 不会回写/重排原 messages。如果未来 langchain 版本变了语义，会把 prefix 误认成"new"或漏掉 ToolMessage。建议改用唯一 `id` 集合去重。

### S3. `DEFAULT_RUNTIME_ROOT = Path.cwd() / "output" / "report_orchestrator"`

**位置**：`graph.py:60`

模块加载时求值。FastAPI uvicorn 实际 cwd 取决于启动姿势（systemd unit、docker workdir、shell 当前目录），同一份代码在不同环境产物落在不同位置，且不一定在挂载卷里。

**修复建议**：用 `os.environ` + 显式 `getcwd_at_call_time`，或要求部署侧显式指定 `CRYPTO_AGENT_REPORT_RUNTIME_ROOT`。

### S4. `_emit_content` 的失败被吞

`adispatch_custom_event` 异常 → 整个 node 抛 → 上层 catch 后返回 lifecycle_status=failed。建议在 `_emit_content` 内部捕获一次（对非流式模式静默忽略）。

### S5. publishing 多次重复 `_resolve_existing_file`

`services/publishing.py:117-125` 把同一个 docx 路径作为 `final_report_path / generated_data_path / report_draft_path` 三处分别校验，每一处都要求对应 `*_roots` 非空——三套配置任一缺失即整体失败，但其实它们指向的是同一份产物。

**修复建议**：合并为一次校验，传一份 roots 给所有派生路径。

### S6. 章节并发 + WriterArtifactStoreTool 串行写盘

`chapter_writing.py:145-175` 每个 batch 内并发，但 batch 结束再 `WriterArtifactStoreTool save`。如果 batch 中某个章节抛 `ChapterWritingError`，`asyncio.gather` 默认取消其余 task，已部分完成的章节也丢失。建议 `return_exceptions=True` + 局部失败容忍。

### S7. Audit `auditor_tools.consistency_check` 的 key_info 直传

`graph.py:692` 把 `state.get("key_info")` 传给 audit。但生成阶段的 key_info 可能因 prepare_generation_context 来自 online，与渲染时使用的 render_context 不一致——审核基线和生成基线不同。

### S8. 启发式 router 文本匹配过宽

`agent.py:46-69` 的字面量匹配遇到 "请改写密测报告生成方案" 这类指令也会匹配 `(密测报告)+(生成)`，再叠加 `edit_terms` 排除规则只过滤"改写/修改"等动词，但中文里仍有大量绕过路径，可能误进生命周期。

---

## 四、最小修复路径建议（按优先级）

1. **后端契约**（H2）：在 `chat_service` 中显式装配 orchestrator 需要的最小 `configurable`，至少包括 `chapter_ids`（默认 `None` 表示全章节）、`generation_mode`（在没有 LLM 凭证的部署里强制 `deterministic_only`）。
2. **生命周期降级**（H4 + C3）：当无 evidence 且无 online API 可用时，`prepare_generation_context` 不应直接 failed，而是用启发式插桩 `initial_generated_data={}` 或要求用户上轮先 manage_materials；同时 `data_collection` 远端失败要可降级为 session 模式。
3. **章节写作健壮性**（H3）：JSON 解析容错 + 单章节失败降级 + LLM 缺失时自动 `deterministic_only`。
4. **启动期解耦**（H1 + S3）：`_BASE_AGENT` lazy 化；`DEFAULT_RUNTIME_ROOT` 求值后置到首次调用。
5. **ID 校验放宽**（H6）：`PLACEHOLDER_IDS` 改为 warning，或仅在内部 evidence_id 拼接时使用，不要拦截 thread_id/user_id。
6. **多平台支持**（H5）：lifecycle lock 增加 threading fallback，方便本地复现 bug。
7. **审计闸门生效**（C4）：`audit_result.passed=False` 应作为 lifecycle 失败信号。

---

## 五、复现建议

最快速验证当前阻塞点的方式：

```bash
# 1) 直接跑 smoke harness（已经使用 deterministic_only + 完整 configurable）：
python -m crypto_agent_domain.report.workflows.orchestrator.harness.smoke_report_lifecycle \
  --input-path /tmp/dummy.txt --thread-id smoke_thread --user-id smoke_user \
  --skip-external --output-json /tmp/smoke.json

# 2) 对比通过 /v1/chat/completions 端到端：
#    用一句"请生成密测报告"触发，观察响应 final_message。
#    几乎一定会落在 "报告生成未开始：尚未找到已提取或已确认的报告数据。"
```

两路径之间的差异（`chapter_ids`、`initial_generated_data`、`template_path` 等是否注入）就是 H2/H3/H4 的实证。
