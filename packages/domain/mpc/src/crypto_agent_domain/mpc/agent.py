from __future__ import annotations

from deepagents import create_deep_agent
from deepagents.middleware import SkillsMiddleware
from langgraph.checkpoint.base import BaseCheckpointSaver
# from langgraph.checkpoint.postgres import PostgresSaver

from crypto_agent_core.interfaces.agents import DomainAgent
from crypto_agent_infra.llm.completion.qwen import qwen3_max




class MPCAgent(DomainAgent):
    name = "安全多方计算智能体"
    description = "专注于安全多方计算（MPC）领域的专家代理，能够生成高质量的基于MPC代码/进行UC安全性证明。"

    # runnable = create_agent(
    #     model=qwen3_max,
    #     tools=[],
    #     system_prompt="你是一个专注于安全多方计算（MPC）领域的专家代理，",
    #     middleware=[
    #         TodoListMiddleware(),
    #         SubAgentMiddleware(
    #             default_model=qwen3_max,  # 必需参数
    #             default_tools=[],  # 必需参数
    #             subagents=[code_generator, uc_security_proofer]
    #         ),
    #         SkillsMiddleware(backend=FilesystemBackend(),sources=["packages/core/src/crypto_agent_core/skills/"]),
    #         FilesystemMiddleware(backend=FilesystemBackend())
    #     ],
    #     checkpointer=MemorySaver()
    # )

    def build_graph(self, checkpointer: BaseCheckpointSaver = None, backend = None):
        return create_deep_agent(
            model=qwen3_max,
            tools=[],
            system_prompt="你是一个专注于安全多方计算（MPC）领域的专家代理，",
            subagents=[],
            middleware=[
                SkillsMiddleware(backend=backend, sources=["/home/daytona/skills/"]),
            ],
            backend=backend,
            checkpointer=checkpointer
        )
