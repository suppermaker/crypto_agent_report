from dotenv import load_dotenv
from langchain.agents import create_agent
from deepagents import CompiledSubAgent
from langgraph.checkpoint.memory import InMemorySaver

from crypto_agent_domain.abe.workflows.code_generate.planning.prompts import prompt_common
from crypto_agent_domain.abe.workflows.code_generate.planning.tools import recall, transfer_to_coding_agent
from crypto_agent_infra.llm.completion.qwen import qwen3_max

load_dotenv()
checkpointer = InMemorySaver()

planning_node = create_agent(
    model=qwen3_max,
    tools=[recall, transfer_to_coding_agent],
    system_prompt=prompt_common,
    checkpointer=checkpointer,
)


planning_agent = CompiledSubAgent(
    name="code_generator",
    description="ABE requirement analysis and code generation planning.",
    runnable=planning_node,
)


