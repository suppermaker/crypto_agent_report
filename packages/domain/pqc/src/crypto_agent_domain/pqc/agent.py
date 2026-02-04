from typing import Annotated, List, TypedDict

from langchain_core.messages import AnyMessage
from langgraph.checkpoint.base import BaseCheckpointSaver
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, START, StateGraph, add_messages

from crypto_agent_core.interfaces.agents import DomainAgent

from .router import create_router_node
from .workflows.deep_report_agent import pqc_deep_report_workflow
from .workflows.default import create_general_pqc_agent
from .workflows.pqc_migration import create_pqc_migration_workflow
from .workflows.security_analysis import create_security_analysis_workflow


class AgentState(TypedDict):
    messages: Annotated[List[AnyMessage], add_messages]
    session_id: str
    next: str


class PQCAgent(DomainAgent):
    name = "PQC Agent"
    description = "此智能体专精于后量子密码学（PQC）领域，负责评估系统在量子计算威胁下的安全性，提供从传统加密向后量子加密（如 Kyber, Dilithium 等算法）迁移的策略指导与实施建议，并自动生成符合 NIST 标准的合规性与安全性审计报告。当用户涉及抗量子攻击评估、PQC 算法替换或加密合规性文档编写时，请调用此智能体。"

    def build_graph(self, checkpointer: BaseCheckpointSaver = None, backend=None):
        if checkpointer is None:
            checkpointer = MemorySaver()
        security_workflow = create_security_analysis_workflow()
        general_workflow = create_general_pqc_agent()
        pqc_migration_workflow = create_pqc_migration_workflow()

        candidates = [
            {
                "name": "general_pqc",
                "description": "General Post-Quantum Cryptography Agent that answers general questions.",
            },
            {
                "name": "security_analysis",
                "description": "后量子密码学安全分析工作流，如果用户的问题与Kyber/ML-KEM、Falcon、HQC、BIKE、McEliece算法的安全性分析有关，使用该工作流",
            },
            {
                "name": "pqc_migration",
                "description": "如果用户的间题有关openhitls的代码编写，必须使用该工作流",
            },
            {
                "name": "deep_report_agent",
                "description": "写后量子领域报告的智能体，只要有“写报告”等字眼，必须使用它！！！（支持word格式）",
            },
        ]

        router_node = create_router_node(candidates)

        workflow = StateGraph(AgentState)
        workflow.add_node("router", router_node)
        workflow.add_node("security_analysis", security_workflow)
        workflow.add_node("general_pqc", general_workflow)
        workflow.add_node("pqc_migration", pqc_migration_workflow)
        workflow.add_node("deep_report_agent", pqc_deep_report_workflow)

        workflow.add_edge(START, "router")

        def route_condition(state):
            return state["next"]

        workflow.add_conditional_edges(
            "router",
            route_condition,
        )

        workflow.add_edge("security_analysis", END)
        workflow.add_edge("general_pqc", END)
        workflow.set_entry_point("router")

        return workflow.compile(checkpointer=checkpointer)
