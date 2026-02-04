from deepagents import CompiledSubAgent
from langchain.agents import create_agent
from packages.infra.src.crypto_agent_infra.llm.completion.qwen import qwen3_max

from crypto_agent_domain.he.workflows.knowledge_qa.prompts import prompt_knowledge_qa
from crypto_agent_domain.he.workflows.knowledge_qa.tools import (
    evaluate_context_metrics,
    recommend_ckks_parameters,
    select_he_scheme,
)

knowledge_qa_graph = create_agent(
    model=qwen3_max,
    tools=[recommend_ckks_parameters, evaluate_context_metrics, select_he_scheme],
    system_prompt=prompt_knowledge_qa,
)

knowledge_qa_workflow = CompiledSubAgent(
    name="knowledge_qa",
    description="Implement knowledge Q&A and parameter analysis & recommendation for homomorphic encryption.",
    runnable=knowledge_qa_graph,
)
