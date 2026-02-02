from langchain.agents import create_agent

from crypto_agent_domain.tc.searching.prompts import prompt_searching
from crypto_agent_domain.tc.searching.tools import search, transfer_to_planning_agent, finish
from crypto_agent_infra.llm.completion.qwen import qwen3_coder_plus

searching_agent = create_agent(
    model=qwen3_coder_plus,
    tools=[search, transfer_to_planning_agent, finish],
    system_prompt=prompt_searching
)
