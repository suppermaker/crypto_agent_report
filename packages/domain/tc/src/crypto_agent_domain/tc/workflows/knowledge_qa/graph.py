from deepagents import CompiledSubAgent
from langchain.agents import create_agent

from crypto_agent_domain.tc.searching.prompts import prompt_searching
from crypto_agent_domain.tc.searching.tools import (
    search,
    transfer_to_planning_agent,
    finish,
    mirror_fetch,
)
from crypto_agent_infra.llm.completion.qwen import qwen3_coder_plus


graph = create_agent(
    model=qwen3_coder_plus,
    tools=[search, mirror_fetch, transfer_to_planning_agent, finish],
    system_prompt=prompt_searching,
)

knowledge_qa = CompiledSubAgent(
    name="knowledge_qa",
    description="机密计算领域知识检索与问答工作流",
    runnable=graph,
)
