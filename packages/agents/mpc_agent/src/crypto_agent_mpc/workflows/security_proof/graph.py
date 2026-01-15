from deepagents import CompiledSubAgent
from langchain.agents import create_agent

from crypto_agent_mpc.workflows.security_proof.prompts import SECURITY_PROOF_PROMPT

from crypto_agent_core.infra.llm.completion.qwen import qwen3_max

graph = create_agent(
    model=qwen3_max,
    tools=[],
    system_prompt=SECURITY_PROOF_PROMPT
)

uc_security_proofer = CompiledSubAgent(
    name="uc-security-proofer",
    description="为安全多方计算协议/代码提供安全性验证和报告生成",
    runnable=graph
)
