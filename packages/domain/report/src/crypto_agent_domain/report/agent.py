from typing import Literal

from langchain.tools import tool
from langchain_core.messages import SystemMessage
from langgraph.checkpoint.base import BaseCheckpointSaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command

from crypto_agent_core.interfaces.agents import DomainAgent
from crypto_agent_infra.llm.completion.qwen import qwen3_max

from .state import ReportState
from .workflows.image.agent import agent as image_subgraph
from .workflows.orchestrator.agent import orchestrator as orchestrator_subgraph
from .workflows.qa_problem.agent import qa as qa_subgraph
from .workflows.report_generation.agent import agent as report_subgraph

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
def route_to_orchestrator() -> Command[Literal["orchestrator"]]:
    """
    当用户提取图片、绘制图表、处理视觉内容时调用此工具。
    """
    return Command(
        goto="orchestrator",
    )


@tool
def route_to_qa() -> Command[Literal["qa"]]:
    """
    当用户询问密码测评题库、流程、标准、规范、合规相关问题时调用此工具。
    """
    return Command(
        goto="qa",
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
    name = "密测智能体"
    description = "密评报告生成专家"

    def router_node(self, state: ReportState):
        """
        路由器节点：单纯调用 LLM，LLM 会决定调用哪个工具。
        注意：我们这里不需要显式执行工具，而是让 LangGraph 的 prebuilt ToolNode 或手动执行来触发 Command。
        但为了简单，我们在本节点直接执行工具调用，捕获 Command 并返回。
        """
        messages = state["messages"]
        system_prompt = (
            "你是密测智能体的路由助手，请根据用户意图在工具中做唯一选择。"
            "如果用户诉求是图片理解、图片分析或视觉内容，选择 image。"
            "如果用户诉求是密评报告生成、文档信息提取、报告编辑，选择 report。"
            "如果用户诉求是通用工具使用，选择 orchestrator。"
            "如果用户诉求是密码测评题库问答、刷题、单选多选题解析、题号 Qxxxxx，或密码测评流程、标准、规范、合规相关解释，选择 qa。"
            "如果用户已经说任务结束，选择 finish。"
        )

        # 1. 调用 LLM
        model_tool = qwen3_max.bind_tools(
            [
                route_to_image_agent,
                route_to_report_agent,
                route_to_orchestrator,
                route_to_qa,
                finish_task,
            ]
        )
        response = model_tool.invoke([SystemMessage(content=system_prompt)] + messages)

        # 2. 检查是否有工具调用
        if response.tool_calls:
            tool_call = response.tool_calls[0]  # 获取第一个工具调用
            selected_tool_name = tool_call["name"]

            # 3. 手动执行对应的工具函数以获取 Command 对象
            if selected_tool_name == "route_to_image_agent":
                return route_to_image_agent.invoke(tool_call)
            if selected_tool_name == "route_to_report_agent":
                return route_to_report_agent.invoke(tool_call)
            if selected_tool_name == "route_to_orchestrator":
                return route_to_orchestrator.invoke(tool_call)
            if selected_tool_name == "route_to_qa":
                return route_to_qa.invoke(tool_call)
            if selected_tool_name == "finish_task":
                return finish_task.invoke(tool_call)

        # 如果没有工具调用（比如只是闲聊），可以默认回复或路由到某个默认节点
        return {"messages": [response]}

    def build_graph(self, checkpointer: BaseCheckpointSaver = None, backend=None):
        agent = StateGraph(ReportState)

        # 添加节点
        agent.add_node("router", self.router_node)
        agent.add_node("image_agent", image_subgraph)
        agent.add_node(
            "report_agent", report_subgraph.with_config({"recursion_limit": 100})
        )
        agent.add_node("orchestrator", orchestrator_subgraph)
        agent.add_node("qa", qa_subgraph)

        # 定义入口
        agent.add_edge(START, "router")

        # 定义闭环：子智能体结束后，回到 router 继续听候差遣
        agent.add_edge("image_agent", END)
        agent.add_edge("report_agent", END)
        agent.add_edge("orchestrator", END)
        agent.add_edge("qa", END)

        return agent.compile(
            checkpointer=checkpointer,
            name="Report Generation Expert"
        )
