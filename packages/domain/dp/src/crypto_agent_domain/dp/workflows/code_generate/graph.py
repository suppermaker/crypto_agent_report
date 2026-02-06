from deepagents import CompiledSubAgent
from langchain.agents import AgentState, create_agent
from langgraph.graph import StateGraph

from crypto_agent_domain.dp.utils.middleware import build_planner_middlewares
from crypto_agent_domain.dp.workflows.code_generate.prompts import prompt_common
from crypto_agent_domain.dp.workflows.code_generate.coding.graph import build_coding_agent
from crypto_agent_domain.dp.workflows.code_generate.tools import (
    extract_code_snippets,
    recall,
    transfer_to_coding_agent,
)
from crypto_agent_infra.llm.completion.qwen import qwen3_coder_plus


# ========== 新的StateGraph结构（注释以保留原始方法）==========
def build_planner_node(backend=None):
    return create_agent(
        model=qwen3_coder_plus,
        tools=[recall, transfer_to_coding_agent, extract_code_snippets],
        system_prompt=prompt_common,
        middleware=build_planner_middlewares(backend),
    ).with_config(tags=["internal::progress"])


def build_code_generate_graph(backend=None):
    planner_node = build_planner_node(backend)
    coding_agent = build_coding_agent(backend)

    builder = StateGraph(AgentState)
    builder.add_node("planner", planner_node)
    builder.add_node("coding_agent", coding_agent)
    builder.set_entry_point("planner")
    return builder.compile()


def build_code_generator(backend=None):
    return CompiledSubAgent(
        name="code_generator",
        description="提供差分隐私（DP）协议设计与代码生成能力",
        runnable=build_code_generate_graph(backend=backend),
    )


code_generate_graph = build_code_generate_graph()
code_generator = build_code_generator()
