from langgraph.checkpoint.memory import MemorySaver
from crypto_agent_core.interfaces.agents import DomainAgent
from crypto_agent_infra.llm.completion.qwen import qwen3_max
from ...state import ReportState

from .auditor.graph import agent as auditor_agent
from .planner.graph import agent as planner_agent
from .writer.graph import agent as writer_agent
from .renderer.graph import agent as renderer_agent
from .preprocessor.graph import agent as preprocessor_agent
from langgraph.graph import StateGraph, add_messages, END


name = "REPORT Agent"
description = "密评报告生成专家"

memory = MemorySaver()

# --- 路由逻辑 ---
def route_after_preprocess(state: ReportState) -> str:
    """预处理后的条件判断"""
    print("info_end-----", state.get("info_end"))
    if state.get("info_end", True):
        return "planner"
    return END

# --- 构建主图 ---
workflow = StateGraph(ReportState)

# 1) 注册节点
workflow.add_node("preprocessor", preprocessor_agent)
workflow.add_node("planner", planner_agent)
workflow.add_node("writer", writer_agent)
workflow.add_node("renderer", renderer_agent)
workflow.add_node("auditor", auditor_agent)

# 2) 定义边
workflow.set_entry_point("preprocessor")

workflow.add_conditional_edges(
    "preprocessor",
    route_after_preprocess
)

workflow.add_edge("planner", "writer")
workflow.add_edge("writer", "renderer")
workflow.add_edge("renderer", "auditor")
workflow.add_edge("auditor", END)

# 3) 编译并返回图
agent = workflow.compile(
    checkpointer=memory,  
    name="Report Generation Expert"
)
