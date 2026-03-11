# Report Generation Performance Refactor

## 1. 背景与目标

这次改动的目标，是解决 `packages/domain/report/src/crypto_agent_domain/report` 下报告生成链路耗时过长的问题。

优化前的主要现象：

- 报告生成经常需要 20 分钟甚至更久。
- `writer` 阶段虽然章节很多，但基本按章节一个接一个串行调用 LLM。
- `preprocessor` 阶段存在多处同步阻塞调用，包括：
  - `model.invoke(...)`
  - `requests.get(...)`
  - `requests.post(...)`
  - 同步 embedding 调用

这次改动不涉及以下内容：

- 不改 prompt 内容
- 不更换模型
- 不调整最终报告结构
- 不改图片处理链路的业务逻辑

## 2. 总体设计

本次优化分成两条主线：

1. `writer` 从“逐章节串行”改成“按依赖分批并发”
2. `preprocessor` 从“同步阻塞”改成“异步执行 + 并发等待”

核心原则：

- 只并发没有直接依赖冲突的章节
- 同一个章节内部的多个 prompt 仍然串行，避免改变合并语义
- 尽量不改对外状态结构和下游渲染接口
- 保留回退能力

## 3. 受影响文件

本次实际改动的文件如下：

- `packages/domain/report/src/crypto_agent_domain/report/state.py`
- `packages/domain/report/src/crypto_agent_domain/report/workflows/report_generation/writer/tools.py`
- `packages/domain/report/src/crypto_agent_domain/report/workflows/report_generation/writer/graph.py`
- `packages/domain/report/src/crypto_agent_domain/report/workflows/report_generation/preprocessor/graph.py`
- `packages/domain/report/tests/test_report_generation_optimizations.py`

## 4. Writer 改动详解

### 4.1 改动前

改动前的 `writer` 流程是：

1. `node_init_writer` 初始化输出路径
2. `node_write_chapter` 每次只生成一个章节
3. 生成完成后更新 `writer_chapter_index`
4. 条件边判断是否继续下一章

每生成一个章节时，都会重复做以下动作：

- 从磁盘读取一次 `generated_data_path`
- 构造当前章节上下文
- 调一次或多次 LLM
- 把结果写回磁盘

这会带来两个问题：

- LLM 网络等待时间线性累加
- 中间 JSON 文件频繁读写

### 4.2 改动后

改动后的 `writer` 流程是：

1. `node_init_writer` 基于 `report_plan + dep_chapters` 预计算 `writer_batches`
2. `node_write_batch` 每次处理一个 batch，而不是一个 chapter
3. batch 内使用 `asyncio.gather(...)` 并发执行多个章节
4. batch 结束后统一写回中间 JSON 文件

### 4.3 新增状态字段

在 `ReportState` 中新增了两个字段：

- `writer_batch_index: int`
- `writer_batches: List[List[str]]`

保留了原有字段：

- `writer_chapter_index`

保留原因：

- 避免潜在兼容问题
- 继续为进度文案提供“当前到第几个章节”的索引语义

### 4.4 批次计算逻辑

新增了 `build_execution_batches(plan)`，逻辑是稳定分层拓扑：

- 遍历 `report_plan`
- 检查每个章节的 `dep_chapters`
- 如果依赖章节已经全部在之前批次中 resolved，则把该章节放入当前 batch
- 每一轮得到一个 batch
- 直到所有章节都被分配完

特点：

- 同一 batch 内章节互不依赖，可以并发
- batch 内顺序保持原 `report_plan` 顺序
- 如果出现循环依赖或缺失依赖，会抛错，避免死循环

### 4.5 章节执行逻辑变化

旧逻辑：

- `node_write_chapter(...)`
- 一次只处理一个 `chap_id`

新逻辑：

- `_generate_chapter(...)` 负责生成单个章节
- `node_write_batch(...)` 负责批量并发调度

`_generate_chapter(...)` 的职责：

- 读取 schema
- 构造基础上下文
- 拼接依赖章节上下文
- 拼接图片证据上下文
- 串行执行该章节的多个 prompt
- 合并结果并返回

`node_write_batch(...)` 的职责：

- 读取该批次要处理的章节列表
- 一次性加载中间 JSON
- 创建共享的依赖上下文缓存
- 用 `asyncio.Semaphore(max_concurrency)` 控制批内并发
- 用 `asyncio.gather(...)` 并发执行每个章节
- 合并全部结果
- 一次性写回中间 JSON
- 按原章节顺序发送 milestone 进度事件

### 4.6 I/O 优化

改动前：

- 每章读一次 JSON
- 每章写一次 JSON

改动后：

- 每批读一次 JSON
- 每批写一次 JSON

这意味着如果一个 batch 有 10 个章节：

- 之前是 10 次读 + 10 次写
- 现在是 1 次读 + 1 次写

### 4.7 依赖上下文缓存

在 `writer/tools.py` 中扩展了 `format_dependency_context(...)`：

- 新增可选参数 `cache`
- 使用 `tuple(dep_chapters)` 作为缓存 key
- 同一批次里如果多个章节依赖相同章节集合，就不再重复做 `json.dumps(...)`

### 4.8 新增辅助函数

`writer/tools.py` 新增了以下函数：

- `load_generated_data(path)`
- `save_generated_data(path, payload)`
- `get_writer_max_concurrency()`
- `build_execution_batches(plan)`

### 4.9 并发配置项

新增环境变量：

- `REPORT_WRITER_MAX_CONCURRENCY`

当前行为：

- 如果显式配置该变量，则按配置值执行
- 如果没有配置，则默认并发度为 `4`
- 如果配置非法，则回退到 `4`

注意：

最初实现时默认值是 `1`，这会导致虽然代码结构是并发的，但实际运行仍是串行。
在用户反馈“完全没有并发”之后，已将默认值修正为 `4`。

### 4.10 关键行为保持不变的部分

以下行为保持不变：

- `section_5_2` 仍然通过本地汇总函数 `calculate_5_2_summary(...)` 生成
- 单章节内部多个 prompt 仍然串行
- milestone 文案结构不变
- 结果 JSON 的章节 key 仍按原计划顺序写入

## 5. Preprocessor 改动详解

### 5.1 改动前

改动前 `preprocessor` 中的关键阻塞点包括：

- `update_or_generate(...)` 使用同步 `model.invoke(...)`
- `parse_user_info(...)` 中多个 prompt 逐个同步调用
- `ask_user(...)` 使用同步 `model.invoke(...)`
- `check_key_info(...)` 使用同步 `model.invoke(...)`
- `vector_files(...)` 使用同步 `requests.get(...)`
- `update_state(...)` 使用同步 `requests.get/post(...)`

这些调用会阻塞整个链路。

### 5.2 改动后

以下函数改为了异步：

- `update_or_generate(...)`
- `vector_files(...)`
- `parse_user_info(...)`
- `ask_user(...)`
- `check_key_info(...)`

新增统一异步辅助函数：

- `_ainvoke(messages)`
- `_ainvoke_text(messages)`
- `_request(method, url, **kwargs)`
- `_normalize_json_response(content)`
- `_strip_json_markdown(content)`

### 5.3 parse_user_info 的变化

旧逻辑：

- 生成 `parse_prompt_list`
- 遍历每个 prompt
- 每个 prompt 串行调用一次模型
- 如果 JSON 解析失败，再串行做一次修复调用

新逻辑：

- 生成 `parse_prompt_list`
- 用 `asyncio.Semaphore(4)` 限流
- 用 `asyncio.gather(...)` 并发执行所有 prompt
- 每个 prompt 如有 JSON 解析失败，再调用 `_normalize_json_response(...)`
- 所有结果返回后，按 `parse_prompt_list` 原顺序合并

这样做的目的有两个：

- 降低总等待时间
- 保持“后一个 prompt 覆盖前一个 prompt”的原语义

### 5.4 update_state 的变化

旧逻辑：

- 先同步查询 report content
- 再同步查询 core info
- 再同步调用 `saveReport`
- 再同步调用 `measured.save`

新逻辑：

- 查询接口改成 `await _request(...)`
- 两个独立保存请求改成 `asyncio.gather(...)` 并发发出
- 复用 `_build_key_info_chapter_map(...)` 减少重复构造逻辑

### 5.5 vector_files 的变化

`vector_files(...)` 的变化：

- `requests.get(...)` 改成 `await _request(requests.get, ...)`
- `embedding(...)` 改成 `await asyncio.to_thread(embedding, uri, content)`

这样虽然没有改变 embedding 的业务逻辑，但避免了直接阻塞事件循环。

## 6. 前后差别总结

### 6.1 Writer

改动前：

- 逐章节串行
- 每章重复读写中间 JSON
- 无实际并发

改动后：

- 按依赖分批执行
- 批内章节并发
- 批级别统一读写 JSON
- 支持通过环境变量控制并发度

### 6.2 Preprocessor

改动前：

- LLM 调用同步
- HTTP 请求同步
- prompt 抽取串行

改动后：

- LLM 调用异步
- HTTP 请求通过线程转异步
- prompt 抽取并发
- JSON 修复逻辑保留

## 7. 测试与验证

新增测试文件：

- `packages/domain/report/tests/test_report_generation_optimizations.py`

覆盖内容：

- 批次构建是否满足依赖和顺序
- `writer` 并发与 milestone 顺序
- `parse_user_info` 在并发情况下是否保持原合并顺序
- `update_state` 的请求 payload 是否保持预期

已执行验证：

```bash
./.venv/bin/python -m py_compile \
  packages/domain/report/src/crypto_agent_domain/report/state.py \
  packages/domain/report/src/crypto_agent_domain/report/workflows/report_generation/writer/tools.py \
  packages/domain/report/src/crypto_agent_domain/report/workflows/report_generation/writer/graph.py \
  packages/domain/report/src/crypto_agent_domain/report/workflows/report_generation/preprocessor/graph.py

./.venv/bin/pytest packages/domain/report/tests/test_report_generation_optimizations.py -q
```

结果：

- 语法检查通过
- 新增优化测试通过

额外验证：

- `apps/backend/tests/test_backend_imports.py` 失败

失败原因：

- 现有 `Milvus` 外连不可用
- 这不是本次改动直接引入的问题

## 8. 已知问题与注意事项

### 8.1 “看起来没有并发”的原因

用户在第一次体验时反馈“完全没有并发”，排查结果是：

- 代码确实进入了批次并发逻辑
- 但默认并发度最初设置为 `1`
- 因此 `Semaphore(1)` 把所有任务串行化了

已修复：

- 默认并发度改为 `4`

### 8.2 仍然天然串行的部分

即使开启并发，也不是所有章节都能同时执行。

因为主链路依赖关系仍然存在，例如：

- `appendix_a_* -> section_4_* -> section_5_2 -> section_6 -> section_7`

所以并发只能发生在“同一层没有直接依赖”的章节之间。

### 8.3 真实效果依赖外部服务

最终耗时仍受以下因素影响：

- Qwen 模型响应速度
- OpenWebUI 文件接口速度
- Online edit 接口速度
- 图片与 embedding 数据量

所以这次改动解决的是“链路结构本身不合理”的问题，不代表在所有环境下都一定线性加速。

## 9. 回滚方式

如果要回退 `writer` 并发行为，有两种方式：

1. 设置环境变量：

```bash
REPORT_WRITER_MAX_CONCURRENCY=1
```

2. 回退对应代码文件

最小回退面：

- `writer/graph.py`
- `writer/tools.py`
- `state.py`

## 10. 后续建议

如果后续继续优化，优先级建议如下：

1. 增加阶段级耗时埋点
2. 对真实数据跑串行 / 并发对比
3. 视效果决定是否分层模型
4. 排查是否有部分 prompt 可进一步缩短上下文
5. 如果外部接口仍然慢，再考虑 HTTP 客户端级别优化

## 11. 一句话结论

这次改动本质上不是“调 prompt”，而是把原来串行、阻塞、频繁 I/O 的报告生成链路改成了：

- `writer` 按依赖批次并发
- `preprocessor` 异步执行
- 中间状态按批次读写

它解决的是架构层面的等待时间累加问题。

## 12. 函数级说明

这一节专门说明本次改动涉及到的关键函数分别负责什么。这里的“每个函数”是指本次修改到的核心函数，不是整个 `report` 域的所有历史函数。

### 12.1 state.py

#### `ReportState`

作用：

- 定义报告生成主图共享状态结构。
- 本次新增 `writer_batch_index` 和 `writer_batches`，让 Writer 能从“单章节循环”切换到“按批次循环”。

关键字段说明：

- `writer_chapter_index`
  - 旧字段，表示章节级进度索引。
  - 这次保留，是为了兼容旧语义和进度文案。
- `writer_batch_index`
  - 新字段，表示当前执行到第几个批次。
- `writer_batches`
  - 新字段，保存预计算好的批次执行计划。
  - 类型是 `List[List[str]]`，每个内层列表是一批可以并发执行的章节。

### 12.2 writer/tools.py

#### `generate_unique_data_path(thread_id, force_clear=False)`

作用：

- 根据 `thread_id` 生成 Writer 使用的中间 JSON 文件路径。
- 当文件不存在或 `force_clear=True` 时，初始化为空 JSON。

#### `load_generated_data(path)`

作用：

- 统一读取 Writer 的中间结果文件。
- 文件不存在、损坏或 JSON 解析失败时返回空字典。

为什么存在：

- 以前每章都内联读文件。
- 现在改成 batch 级读写后，需要一个稳定入口。

#### `save_generated_data(path, payload)`

作用：

- 统一把内存中的 `all_data` 写回中间 JSON 文件。

为什么存在：

- 和 `load_generated_data(...)` 配套。
- 明确表达“每批只写一次”。

#### `get_writer_max_concurrency()`

作用：

- 读取环境变量 `REPORT_WRITER_MAX_CONCURRENCY`。
- 返回 Writer 当前实际并发度。

当前规则：

- 有配置就按配置值执行
- 没配置时默认返回 `4`
- 配置非法时回退到 `4`

#### `build_execution_batches(plan)`

作用：

- 根据 `report_plan` 和各章节 schema 的 `dep_chapters`，构造稳定分层拓扑批次。

输入：

- Planner 输出的章节列表 `plan`

输出：

- `List[List[str]]`

行为：

- 每一轮找出所有“依赖已经在之前批次满足”的章节
- 把这些章节组成一个 batch
- 重复直到所有章节都分配完

#### `format_dependency_context(generated_data, dependency_ids, cache=None)`

作用：

- 把依赖章节结果拼成可直接注入模型的上下文文本。

本次增强：

- 新增 `cache`
- 同批次中如果多个章节依赖相同章节集合，则不重复序列化 JSON

#### `_load_session_data_cached(thread_id)`

作用：

- 读取图片会话文件，并用 `mtime` 做缓存。

备注：

- 本次没有改核心逻辑，但它仍然是图片上下文构造的基础能力。

#### `parse_llm_json(content)`

作用：

- 尽可能从 LLM 返回文本中提取 JSON。
- 支持处理直接 JSON 和 ```json 包裹两种情况。

#### `build_pictures_context(thread_id, picture_vars)`

作用：

- 从图片会话文件中提取与章节相关的图片标题信息
- 把这些标题转成文本上下文注入 Writer

#### `calculate_5_2_summary(all_data)`

作用：

- 负责本地计算 `section_5_2`
- 根据附录 A 的评分结果，生成第五章整体测评结果和量化评估

备注：

- 这次没有改变它的业务逻辑，只是把它纳入了新的 batch 调度。

### 12.3 writer/graph.py

#### `_build_plan_index(plan)`

作用：

- 构造 `{chapter_id: 原计划顺序索引}` 映射。

用途：

- batch 并发结束后，仍按原顺序恢复章节进度编号
- 保证 milestone 文案里的 `(当前/总数)` 与旧逻辑一致

#### `_generate_chapter(chapter_id, state, all_data, thread_id, dependency_context_cache, semaphore)`

作用：

- 负责生成“单个章节”
- 它是 batch 内被并发调度的最小执行单元

具体职责：

- 进入 `Semaphore`，受并发度限制
- 读取该章节 schema
- 如果是 `section_5_2`，走本地汇总逻辑
- 如果没有 prompt，直接返回空结果
- 切该章节的基础信息
- 拼接依赖章节上下文
- 拼接图片上下文
- 串行执行该章节内部的多个 prompt
- 解析并合并模型输出
- 返回 `(chapter_id, chapter_result)`

#### `node_init_writer(state, config)`

作用：

- Writer 的初始化节点

具体职责：

- 读取 `thread_id`
- 读取 Planner 输出的 `report_plan`
- 读取实际并发度
- 预计算 `writer_batches`
- 初始化中间 JSON 文件路径
- 初始化 `writer_batch_index`
- 发送 Writer 启动事件

#### `node_write_batch(state, config)`

作用：

- Writer 的核心执行节点
- 每次处理一个 batch，而不是一个章节

具体职责：

- 取出当前 batch
- 读取一次中间 JSON
- 创建依赖上下文缓存
- 创建并发控制器 `Semaphore`
- 用 `asyncio.gather(...)` 并发执行多个 `_generate_chapter(...)`
- 合并本批所有章节结果
- 一次性写回中间 JSON
- 按原计划顺序发送 milestone 进度事件
- 更新 `writer_batch_index` 和 `writer_chapter_index`

#### `route_check_loop(state)`

作用：

- 决定 Writer 图是否继续循环

旧版判断：

- 看 `writer_chapter_index` 是否小于总章节数

新版判断：

- 看 `writer_batch_index` 是否小于总 batch 数

### 12.4 preprocessor/graph.py

#### `_ainvoke(messages)`

作用：

- 统一封装异步 LLM 调用
- 内部调用 `model.ainvoke(...)`

为什么要加：

- 避免每个调用点重复写同样的 `config`
- 保证调用风格一致

#### `_ainvoke_text(messages)`

作用：

- 调用 `_ainvoke(...)`
- 直接返回 `.content`

适用于：

- 意图识别
- 路由判断
- 文本回复

#### `_strip_json_markdown(content)`

作用：

- 去掉模型返回文本中的 ```json 包裹
- 方便后续直接 `json.loads(...)`

#### `_normalize_json_response(content)`

作用：

- 尝试把模型返回文本解析成标准 JSON
- 如果第一次失败，就调用一次 JSON 修复 prompt 再解析

为什么重要：

- 保留了旧版本“坏 JSON 自动修复”的能力
- 只是把它异步化了

#### `_request(method, url, **kwargs)`

作用：

- 用 `asyncio.to_thread(...)` 包裹同步 `requests`
- 让 HTTP 请求不阻塞事件循环

#### `static_get_files(message)`

作用：

- 从系统消息中的 `<openwebui_files>...</openwebui_files>` 提取文件列表

备注：

- 本次没有改业务逻辑。

#### `update_or_generate(content)`

作用：

- 判断用户当前意图是：
  - `generate`
  - `update`
  - 或其他无关意图

本次变化：

- 从同步 `model.invoke(...)` 改成异步 `_ainvoke_text(...)`

#### `get_files(state)`

作用：

- 从消息历史里提取文件列表
- 更新 `file_list` 和 `current_files`

备注：

- 本次没有改业务逻辑。

#### `vector_files(state)`

作用：

- 调 OpenWebUI 接口获取文件内容
- 把文件正文放进 `file_content`
- 对新文件做 embedding，生成 `file_vector_uri`

本次变化：

- HTTP 调用改成异步 `_request(...)`
- embedding 调用改成 `asyncio.to_thread(...)`

#### `extract_text_from_content(content)`

作用：

- 把用户消息内容统一提取成纯文本
- 兼容字符串、多模态列表、字典片段等多种输入格式

备注：

- 本次没有改业务逻辑。

#### `parse_user_info(state)`

作用：

- `preprocessor` 的核心信息抽取函数
- 从用户消息和文件内容中抽取系统信息、核心信息表等字段

具体职责：

- 组装 `user_message`
- 生成 `parse_prompt_list`
- 并发执行每个 prompt 的抽取任务
- 对坏 JSON 做修复
- 按原 prompt 顺序合并结果
- 回写 `state["key_info"]` 和 `core_info`

#### `_build_key_info_chapter_map(key_info)`

作用：

- 把扁平 `key_info` 重组为按章节分组的 `key_info_chapter`

为什么要加：

- 旧版本这段逻辑在 `update_state(...)` 里写了两遍
- 这次提成公用函数减少重复

#### `update_state(state, config)`

作用：

- 根据当前提取到的 `key_info` 和在线编辑平台的数据状态，决定后续流程

具体职责：

- 查询当前会话是否已经有在线维护数据
- 如果没有，就初始化在线编辑数据
- 如果已有，就拉取线上数据并判断用户是继续补充还是直接生成
- 在必要时并发调用 `saveReport` 和 `measured.save`
- 更新 `info_end`、`key_info_chapter`、`key_info`

#### `ask_user(state)`

作用：

- 当关键信息不完整时，生成向用户追问的消息

本次变化：

- 从同步模型调用改成异步模型调用

#### `check_key_info(state)`

作用：

- 决定当前图应该走：
  - `ask_user`
  - 或 `update_state`

本次变化：

- 从同步路由判断改成异步路由判断

#### `init_node(state)`

作用：

- 初始化 `key_info`
- 给缺省字段补默认值

备注：

- 本次没有改业务逻辑。

#### `image_process_adapter(state, config)`

作用：

- 调用 `vision_node(...)` 处理图片
- 把图片节点产出的消息合并回主流程

备注：

- 这次没有改逻辑，因为图片节点本身已经是 async。
