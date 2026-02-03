"""Concept Explainer Workflow - ABE 领域知识问答工作流"""

from deepagents import CompiledSubAgent
from langchain.agents import create_agent

from crypto_agent_domain.abe.workflows.concept_explainer.prompts import prompt_common
from crypto_agent_domain.abe.workflows.concept_explainer.tools import recall
from crypto_agent_infra.llm.completion.qwen import qwen3_max


concept_explainer_graph = create_agent(
    model=qwen3_max,
    tools=[recall],
    system_prompt=prompt_common,
)

concept_explainer = CompiledSubAgent(
    name="concept_explainer",
    description="ABE 领域知识问答助手，专注于概念解释与场景建议",
    runnable=concept_explainer_graph,
)