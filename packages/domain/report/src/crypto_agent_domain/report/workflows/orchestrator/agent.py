from langchain.agents import create_agent

from crypto_agent_infra.llm.completion.qwen import qwen3_max

from .prompts import ORCHESTRATOR_SYSTEM_PROMPT
from .tools import finish, read_local_file, run_image_agent_tool


orchestrator = create_agent(
    model=qwen3_max,
    tools=[read_local_file, run_image_agent_tool, finish],
    system_prompt=ORCHESTRATOR_SYSTEM_PROMPT,
)

# Backward compatibility
agent = orchestrator

