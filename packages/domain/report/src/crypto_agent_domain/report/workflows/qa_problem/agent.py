from langchain.agents import create_agent

from crypto_agent_infra.llm.completion.qwen import qwen3_max

from .prompts import QA_SYSTEM_PROMPT
from .tools import finish, lookup_problem_by_id, search_qa_knowledge

qa = create_agent(
    model=qwen3_max,
    tools=[lookup_problem_by_id, search_qa_knowledge, finish],
    system_prompt=QA_SYSTEM_PROMPT,
)

# Backward compatibility
agent = qa
