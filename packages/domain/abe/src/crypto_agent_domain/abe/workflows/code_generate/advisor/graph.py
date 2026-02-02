from dotenv import load_dotenv
from langchain.agents import create_agent
from langgraph.graph import StateGraph
from langchain.agents import AgentState
from deepagents import CompiledSubAgent

from crypto_agent_domain.abe.workflows.code_generate.advisor.prompts import prompt_advisor
from crypto_agent_domain.abe.workflows.code_generate.advisor.tools import transfer_to_planning_agent
from crypto_agent_domain.abe.workflows.code_generate.planning.graph import planning_node
from crypto_agent_domain.abe.workflows.code_generate.coding.graph import coding_agent

from crypto_agent_infra.llm.completion.qwen import qwen3_max

load_dotenv()

advisor_node = create_agent(
    model=qwen3_max,
    tools=[transfer_to_planning_agent],
    system_prompt=prompt_advisor,
)

# 构建工作流图
builder = StateGraph(AgentState)
builder.add_node("advisor", advisor_node)
builder.add_node("planning", planning_node)
builder.add_node("coding_agent", coding_agent)

# 设置入口点
builder.set_entry_point("advisor")

# 编译图
code_generate_graph = builder.compile()
