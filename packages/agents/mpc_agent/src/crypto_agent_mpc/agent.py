from deepagents import SubAgentMiddleware
from langchain.agents import create_agent
from langchain.agents.middleware import TodoListMiddleware

from crypto_agent_mpc.workflows.code_generate.graph import code_generator
from crypto_agent_mpc.workflows.security_proof.graph import uc_security_proofer
from crypto_agent_core.core.agents import DomainAgent
from crypto_agent_core.infra.llm.completion.qwen import qwen3_max


class MPCAgent(DomainAgent):
    name = "MPC Agent"
    description = "专注于安全多方计算（MPC）领域的专家代理，能够生成高质量的基于MPC代码/进行UC安全性证明。"
    runnable = create_agent(
        model=qwen3_max,
        tools=[],
        system_prompt="你是一个专注于安全多方计算（MPC）领域的专家代理，",
        middleware=[
            TodoListMiddleware(),
            SubAgentMiddleware(
                default_model=qwen3_max,  # 必需参数
                default_tools=[],  # 必需参数
                subagents=[code_generator, uc_security_proofer]
            )
        ]
    )
