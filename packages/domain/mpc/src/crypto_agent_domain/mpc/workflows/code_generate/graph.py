from deepagents import CompiledSubAgent
from langchain.agents import create_agent
from crypto_agent_domain.mpc.workflows.code_generate.prompts import prompt_common
from crypto_agent_domain.mpc.workflows.code_generate.tools import recall, transfer_to_coding_agent, ask_user
from crypto_agent_infra.llm.completion.qwen import qwen3_max

graph = create_agent(
    model=qwen3_max,
    tools=[recall, transfer_to_coding_agent,ask_user],
    system_prompt=prompt_common
)

code_generator = CompiledSubAgent(
    name="code_generator",
    description="提供安全多方计算协议设计与代码生成能力",
    runnable=graph
)
