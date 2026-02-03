from langchain.agents import create_agent

from crypto_agent_domain.tc.planning.prompts import prompt_common
from crypto_agent_domain.tc.planning.tools import recall, transfer_to_coding_agent
from crypto_agent_infra.llm.completion.qwen import qwen3_coder_plus

planning_agent = create_agent(
    model=qwen3_coder_plus,
    tools=[recall, transfer_to_coding_agent],
    system_prompt=prompt_common
)
