# Pipeline 执行报告 v2

## 本次讨论性质
无约束可行性讨论：Claude × Qwen 独立出方案后碰撞，不依赖原有设计，只求落地可行。

---

## Claude vs Qwen 方案对比

| 维度 | Qwen 方案 | Claude 方案 | 综合结论 |
|------|-----------|-------------|---------|
| 核心抽象 | DataSnapshot + summaries dict + ctx_buffer | ContextPackage 三层对象 | **采用 Qwen 路线**（更轻量） |
| LangGraph 适配 | TypedDict + 本地 replace reducer | Pydantic + 全量序列化 | **采用 Qwen 路线**（原生适配） |
| 数据一致性 | Turn 0 冻结快照 + Filesystem Polling | RefreshPolicy 多档枚举 | **采用 Qwen 路线**，Claude 补充 inode+mtime 变更检测 |
| 工具结果 | 落盘 + 摘要，Raw 不进 Prompt | ToolResultMap 复杂索引 | **两者一致**，简化为 ArtifactStore |
| 消息历史 | 滑动窗口硬截断（最近6条） | normalize + repair | **采用 Qwen 路线**，ctx_buffer 承载信息，messages 只保连贯性 |

**关键共识**：原设计最大问题不是技术错误，而是**过度分层**。一个 `ReportState` TypedDict + 4个工具函数，解决 80% 问题，开发成本降低 60%。

---

## 主要设计决策

| 决策 | 选择 | 理由 |
|------|------|------|
| 状态模型 | LangGraph TypedDict（非 Pydantic BaseModel）| LangGraph 原生，无序列化摩擦 |
| 大字段更新策略 | `replace(old, new) -> new` | 防止 snapshot/summaries/artifacts 跨 Turn 堆积 |
| 消息窗口 | 最近 6 条（≈2-3 Turn） | ctx_buffer 已承载信息，messages 只需连贯性 |
| Token 预算计算 | 字符数 ÷ 1.5（中文保守估算） | 不依赖 tokenizer，误差可接受，开发成本零 |
| 数据一致性 | Turn 0 快照 + 运行时目录变更检测 (Filesystem Polling) | 平衡稳定性与实时性，目录变更不影响已生成章节 |
| 依赖注入 | summaries dict 直接传前章摘要 | 不需要 DependencyProjection 投影档位 |

---

## 交付物清单（v2）

| 文件 | 变化 |
|------|------|
| `00_项目代码分析.md` | 不变 |
| `01_上下文工程Spec.md` | **重写**：三件事原则，含"不做什么"约束 |
| `02_上下文工程Harness.md` | **重写**：4文件极简目录，完整执行流含层归属 |
| `03_核心类图.md` | **重写**：TypedDict + 值对象 + 服务层 |
| `04_核心时序图.md` | **重写**：3张图（完整Turn + 目录变更检测 + 按需获取） |
| `05_Pydantic接口定义.py` | **重写**：去除 ContextPackage，保留 DataSnapshot/ArtifactEntry/SectionTask/CtxBudgetEstimate 等实用值对象 |

---

## 开发路径建议

```
Week 1:
  Day 1: context/state.py（ReportState 定义）
  Day 2-3: context/artifact_store.py（工具结果落盘，立即解决 context 爆炸）
  Day 4-5: context/ctx_builder.py（统一上下文组装）

Week 2:
  Day 1-2: context/snapshot.py（DataSnapshot + Filesystem Polling）
  Day 3-5: 重构 orchestrator_node 接入新 context/ 模块，集成测试
```
