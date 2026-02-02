from deepagents import create_deep_agent

from crypto_agent_core.interfaces.agents import DomainAgent
from crypto_agent_infra.llm.completion.qwen import qwen3_max
from langgraph.checkpoint.base import BaseCheckpointSaver
from typing import Literal, Annotated
from langchain.tools import tool
from langgraph.types import Command
from langgraph.graph import StateGraph, START, END
from langchain_core.messages import SystemMessage, ToolMessage

# 假设你已经有了这两个编译好的子图
from .workflows.image.agent import image_subgraph
from .workflows.report_generation.agent import report_subgraph
from .state import ReportState
from langgraph.checkpoint.memory import MemorySaver

# --- 1. 定义路由工具 (返回 Command 对象) ---

@tool
def route_to_image_agent() -> Command[Literal["image_agent"]]:
    """
    当用户需要生成图片、修改图片、绘制图表或处理视觉内容时调用此工具。
    """
    # goto="image_agent" 告诉 LangGraph 停止当前节点，直接跳到 image_agent 节点
    # graph=Command.PARENT 表示在这个跳转是在父图层级进行的
    return Command(
        goto="image_agent",
    )

@tool
def route_to_report_agent() -> Command[Literal["report_agent"]]:
    """
    当用户需要撰写报告、修改文本、生成大纲或进行文本分析时调用此工具。
    """
    return Command(
        goto="report_agent",
    )

@tool
def finish_task() -> Command[Literal[END]]:
    """
    当任务已经全部完成，不需要进一步操作时调用。
    """
    return Command(
        goto=END,
    )

# --- 2. REPORTAgent 类定义 ---

class REPORTAgent(DomainAgent):
    name = "REPORT Agent"
    description = "密评报告生成专家"
    
    def __init__(self, checkpointer=None, backend=None):
        super().__init__()
        self.model = qwen3_max
        # 绑定路由工具到模型
        self.tools = [route_to_image_agent, route_to_report_agent, finish_task]
        self.model_with_tools = self.model.bind_tools(self.tools)
        self.checkpointer = checkpointer
        self.backend = backend

    def router_node(self, state: ReportState):
        """
        路由器节点：单纯调用 LLM，LLM 会决定调用哪个工具。
        注意：我们这里不需要显式执行工具，而是让 LangGraph 的 prebuilt ToolNode 或手动执行来触发 Command。
        但为了简单，我们在本节点直接执行工具调用，捕获 Command 并返回。
        """
        messages = state["messages"]
        system_prompt = "你是密测报告生成以及图像解析的路由助手。根据用户意图选择合适的工具跳转。如果涉及图片解析去image，涉及报告生成去report。"
        
        # 1. 调用 LLM
        response = self.model_with_tools.invoke([SystemMessage(content=system_prompt)] + messages)
        
        # 2. 检查是否有工具调用
        if response.tool_calls:
            tool_call = response.tool_calls[0] # 获取第一个工具调用
            selected_tool_name = tool_call["name"]
            
            # 3. 手动执行对应的工具函数以获取 Command 对象
            if selected_tool_name == "route_to_image_agent":
                return route_to_image_agent.invoke(tool_call)
            elif selected_tool_name == "route_to_report_agent":
                return route_to_report_agent.invoke(tool_call)
            elif selected_tool_name == "finish_task":
                return finish_task.invoke(tool_call)
        
        # 如果没有工具调用（比如只是闲聊），可以默认回复或路由到某个默认节点
        return {"messages": [response]} 

    def build_graph(self, checkpointer: BaseCheckpointSaver = None, backend=None):

        if checkpointer is None:
            checkpointer = MemorySaver()

        agent = StateGraph(ReportState)

        # 添加节点
        agent.add_node("router", self.router_node)
        agent.add_node("image_agent", image_subgraph)
        agent.add_node("report_agent", report_subgraph)

        # 定义入口
        agent.add_edge(START, "router")

        # --- 关键区别 ---
        # 这里的 add_conditional_edges 消失了！
        # 因为 router 节点返回的 Command 对象会自动处理跳转。
        
        # 定义闭环：子智能体结束后，回到 router 继续听候差遣
        agent.add_edge("image_agent", END)
        agent.add_edge("report_agent", END)

        return agent.compile(
            checkpointer=checkpointer,  # 使用传入的checkpointer
            name="Report Generation Expert"
            )