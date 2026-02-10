"""ZKP Planning Agent Graph（遵循 v3 架构）。

注意：此模块只导出原始 graph，不封装为 CompiledSubAgent。
组合后的 code_generator 在上级 code_generate/graph.py 中定义。
"""
from __future__ import annotations

from langchain.agents import create_agent

from crypto_agent_infra.llm.completion.qwen import qwen3_max

from .prompts import prompt_common
from .tools import recall, transfer_to_coding_agent, ask_user


# 创建 Planning Agent（只处理需求分析和知识库检索）
graph = create_agent(
    model=qwen3_max,
    tools=[recall, transfer_to_coding_agent, ask_user],
    system_prompt=prompt_common,
)
