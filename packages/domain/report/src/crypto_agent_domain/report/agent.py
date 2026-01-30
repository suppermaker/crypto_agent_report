from deepagents import create_deep_agent
from deepagents.middleware import SkillsMiddleware
from langgraph.checkpoint.base import BaseCheckpointSaver

from crypto_agent_core.interfaces.agents import DomainAgent
from crypto_agent_infra.llm.completion.qwen import qwen3_max
from .state import ReportState

from .workflows.report_generation.auditor.graph import agent as auditor_agent
from .workflows.report_generation.planner.graph import agent as planner_agent
from .workflows.report_generation.writer.graph import agent as writer_agent
from .workflows.report_generation.renderer.graph import agent as renderer_agent
from .workflows.report_generation.preprocessor.graph import agent as preprocessor_agent
from langgraph.graph import StateGraph, add_messages, END


class REPORTAgent(DomainAgent):
    name = "REPORT Agent"
    description = "密评报告生成专家"
    
    def __init__(self, checkpointer = None, backend=None):
        super().__init__()
        self.model = qwen3_max
        self.checkpointer = checkpointer
        self.backend = backend
    
    def build_graph(self, checkpointer: BaseCheckpointSaver = None, backend=None):
        """构建报告生成的图结构"""
        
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
            checkpointer=checkpointer,  # 使用传入的checkpointer
            name="Report Generation Expert"
        )
        
        return agent