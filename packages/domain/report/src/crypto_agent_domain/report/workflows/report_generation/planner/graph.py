from types import SimpleNamespace
from langgraph.graph import StateGraph, END
from packages.domain.report.src.crypto_agent_domain.report.state import ReportState
from . import tools
from langchain_core.callbacks.manager import adispatch_custom_event
from langchain_core.runnables import RunnableConfig

async  def node_plan(state: ReportState, config: RunnableConfig) -> dict:
    print("\n[Agent 2: Planner] 生成执行计划...")
    
    # 获取 Config 中的静态计划
    plan = tools.get_report_plan()
    
    print(f"计划加载完成: 共 {len(plan)} 个章节待生成。")
    print(plan)
    msg = f"【当前阶段】规划生成计划\n  计划加载完成: 共 {len(plan)} 个章节待生成。\n"

    await adispatch_custom_event(
        "thinking::beginning", # 事件名称
        {"chunk": None}, # 数据
        config=config # 必须传入 config
    )

    await adispatch_custom_event(
        "content::custom", # 事件名称
        {"chunk": SimpleNamespace(content=msg)}, # 数据
        config=config # 必须传入 config
    )
    
    return {"report_plan": plan}

workflow = StateGraph(ReportState)
workflow.add_node("planning", node_plan)
workflow.set_entry_point("planning")
workflow.add_edge("planning", END)
agent = workflow.compile()
