"""ZKP 领域 Agent（遵循 v3 架构）。

实现 DomainAgent 接口，使用 create_deep_agent 构建带中间件的工作流。
包含子 Agent:
- code_generator: 需求分析 + 代码搜索 + 代码生成 + 沙箱执行
- analysis_agent: 协议安全分析 + 形式化验证 (Z3)

工作流:
用户请求 → 主 Agent → code_generator/analysis_agent → 返回结果
"""
from __future__ import annotations

from deepagents import create_deep_agent
from deepagents.middleware import SkillsMiddleware
from langgraph.checkpoint.base import BaseCheckpointSaver

from crypto_agent_core.interfaces.agents import DomainAgent
from crypto_agent_infra.llm.completion.qwen import qwen3_max

# 导入 RAG 检索工具
from crypto_agent_domain.zkp.workflows.code_generate.planning.tools import recall

# 导入 code_generator（组合了 planning + coding 的完整工作流）
from crypto_agent_domain.zkp.workflows.code_generate import code_generator

# 导入 analysis_agent（协议分析 + 形式化验证工作流）
from crypto_agent_domain.zkp.workflows.analysis import analysis_agent

# 导入过滤空工具调用的中间件
from crypto_agent_domain.zkp.middleware import FilterEmptyToolCallsMiddleware


class ZKPAgent(DomainAgent):
    """零知识证明（ZKP）领域专家智能体。

    支持的功能:
    - ZKP 协议设计与需求分析
    - Arkworks (Rust) 代码生成
    - pysnark/py_ecc (Python) 代码生成
    - 代码检索与知识库查询
    - 沙箱环境代码执行与验证
    - 协议安全性分析与漏洞检测 (NEW)
    - 形式化验证 (Z3 求解器) (NEW)
    """

    name = "ZKP Agent"
    description = (
        "专注于零知识证明（ZKP）领域的专家代理，"
        "能够生成高质量的 ZKP 代码（支持 Arkworks/pysnark 等框架），"
        "进行协议安全性分析、漏洞检测和形式化验证。"
    )

    def build_graph(self, checkpointer: BaseCheckpointSaver = None, backend=None):
        """构建 ZKP Agent 的执行图。

        使用 create_deep_agent 构建带中间件的完整工作流，
        支持 SkillsMiddleware 等 v3 架构特性。

        Args:
            checkpointer: 状态检查点保存器。
            backend: 沙箱后端（由 core 层传入，可为 None）。

        Returns:
            编译后的 Agent 执行图。
        """
        # 构建中间件列表（只在 backend 可用时才添加 SkillsMiddleware）
        middleware = [
            FilterEmptyToolCallsMiddleware(),  # 过滤空工具调用，防止死循环
        ]
        
        if backend is not None:
            middleware.append(
                SkillsMiddleware(backend=backend, sources=["/home/daytona/skills/"])
            )
        
        return create_deep_agent(
            model=qwen3_max,
            tools=[recall],  # RAG检索工具
            system_prompt="""你是一个专注于零知识证明（ZKP）领域的专家代理。

## 可用子代理

1. **code_generator**: ZKP 代码生成工作流
   - 需求分析与规划
   - 代码搜索与检索
   - 代码生成与沙箱执行

2. **analysis_agent**: ZKP 协议安全分析工作流 (NEW)
   - 协议安全性审计
   - 漏洞检测与分析
   - 形式化验证 (Z3 求解器)
   - 修复方案建议

## 工作流程

### 代码生成任务
当用户请求实现 ZKP 代码时，调用 code_generator：
```
task(
    subagent_type="code_generator",
    description="用户需求：[完整复制用户需求]"
)
```

### 安全分析任务 (NEW)
当用户请求分析 ZKP 协议安全性、发现漏洞、进行形式化验证时，调用 analysis_agent：
```
task(
    subagent_type="analysis_agent",
    description="分析以下 ZKP 协议的安全性：[协议描述]"
)
```

**适用场景**：
- "分析这个协议的安全性"
- "帮我找出这个 ZKP 协议的漏洞"
- "使用 Z3 验证这个电路"
- "这个 Sigma 协议是否满足零知识性？"

### 可选步骤
- 调用 `recall` 工具检索 ZKP 相关知识文档

### 理论咨询
对于概念解释、理论分析等问题，可以直接回答，无需调用工具。

## 重要提示
- 一次只调用一个工具
- 代码生成必须使用 code_generator，不要自己生成代码
- 安全分析必须使用 analysis_agent，它会使用 Z3 进行形式化验证
""",
            subagents=[code_generator, analysis_agent],  # 代码生成 + 安全分析
            middleware=middleware,
            backend=backend,
            checkpointer=checkpointer,
        )
