"""ZKP 协议分析工作流。

整合 V2 zkp_analysis 的分析能力与 V3 deepagents 架构。

功能：
- 零知识证明协议安全性审计
- 形式化验证（Z3 求解器）
- 漏洞检测与修复建议

架构：
- 使用 create_deep_agent 构建（与 V3 代码生成保持一致）
- 支持 SkillsMiddleware（沙箱环境）
- 通过 CompiledSubAgent 封装供主 Agent 调用
"""
from typing import Optional

from langchain_core.runnables import RunnableConfig
from langgraph.checkpoint.base import BaseCheckpointSaver
from langgraph.graph import MessagesState

from deepagents import create_deep_agent, CompiledSubAgent
from deepagents.middleware import SkillsMiddleware

from crypto_agent_infra.llm.completion.qwen import qwen3_max

from .prompts import ANALYSIS_AGENT_PROMPT
from .tools import verify_circuit_with_z3, analyze_protocol_structure


def create_analysis_agent(
    checkpointer: Optional[BaseCheckpointSaver] = None,
    backend=None,
):
    """创建 ZKP 协议分析智能体。
    
    整合 V2 的安全审计能力与 V3 的架构：
    - 使用 V2 完整的安全审计提示词
    - 使用 V2 的 Z3 验证工具
    - 支持 V3 的 SkillsMiddleware 和沙箱执行
    
    Args:
        checkpointer: 状态检查点保存器（可选）
        backend: Daytona 沙箱后端（可选）
        
    Returns:
        编译后的分析 Agent
    """
    # 构建中间件列表
    middleware = []
    
    # 如果有沙箱后端，添加 SkillsMiddleware
    if backend is not None:
        middleware.append(
            SkillsMiddleware(backend=backend, sources=["/home/daytona/skills/"])
        )
    
    # 使用 deepagents 创建分析 Agent
    agent = create_deep_agent(
        model=qwen3_max,
        tools=[
            verify_circuit_with_z3,      # 核心 Z3 验证工具
            analyze_protocol_structure,   # 协议结构分析辅助工具
        ],
        system_prompt=ANALYSIS_AGENT_PROMPT,  # V2 完整提示词
        middleware=middleware,
        backend=backend,
        checkpointer=checkpointer,
    )
    
    # 添加默认配置（增加递归限制以支持复杂分析）
    default_config = RunnableConfig(
        recursion_limit=200,
        configurable={"recursion_limit": 200}
    )
    
    return agent.with_config(default_config)


# 创建默认的分析 Agent 实例（无沙箱）
_default_analysis_graph = create_analysis_agent()

# 封装为 CompiledSubAgent，供主 ZKPAgent 使用
# 这种封装方式与 code_generator 保持一致
analysis_agent = CompiledSubAgent(
    name="analysis_agent",
    description=(
        "ZKP 协议安全分析与形式化验证专家。"
        "能够分析零知识证明协议的安全性，发现漏洞，"
        "并使用 Z3 求解器进行形式化验证。"
        "适用于：协议审计、安全性分析、漏洞检测、形式化证明。"
    ),
    runnable=_default_analysis_graph,
)


# 导出
__all__ = [
    "create_analysis_agent",
    "analysis_agent",
]
