from deepagents import CompiledSubAgent
from langchain.agents import create_agent, AgentState
from langgraph.graph import StateGraph

from crypto_agent_domain.dp.workflows.code_generate.prompts import prompt_common
from crypto_agent_domain.dp.workflows.code_generate.tools import recall, transfer_to_coding_agent, extract_code_snippets
from crypto_agent_domain.dp.workflows.code_generate.coding.graph import coding_agent
from crypto_agent_infra.llm.completion.qwen import qwen3_coder_plus


# ========== 新的StateGraph结构（注释以保留原始方法）==========
# 创建主规划节点
planner_node = create_agent(
    model=qwen3_coder_plus,
    tools=[recall, transfer_to_coding_agent, extract_code_snippets],
    system_prompt=prompt_common
)

# 构建工作流图
builder = StateGraph(AgentState)
builder.add_node("planner", planner_node)
builder.add_node("coding_agent", coding_agent)

# 设置入口点
builder.set_entry_point("planner")

# 编译图
code_generate_graph = builder.compile()



code_generator = CompiledSubAgent(
    name="code_generator",
    description="提供差分隐私（DP）协议设计与代码生成能力",
    runnable=code_generate_graph
)