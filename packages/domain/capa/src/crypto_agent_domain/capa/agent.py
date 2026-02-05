from typing import Annotated, List, TypedDict

from langchain_core.messages import AnyMessage
from langgraph.checkpoint.base import BaseCheckpointSaver
from langgraph.graph import END, START, StateGraph, add_messages

from crypto_agent_core.interfaces.agents import DomainAgent

from .router import create_router_node
from .workflows.default import create_general_capa_agent
from .workflows.security_analysis import create_security_analysis_workflow

class AgentState(TypedDict):
    messages: Annotated[List[AnyMessage], add_messages]
    session_id: str
    next: str


class CAPAAgent(DomainAgent):
    name = "CAPA Agent"
    description = "CAPA 专家"

    def build_graph(self, checkpointer: BaseCheckpointSaver = None, backend=None):
        security_workflow = create_security_analysis_workflow()
        general_workflow = create_general_capa_agent()

        candidates = [
            {
                "name": "security_analysis",
                "description": "CAPA安全分析工作流",
            },
            {
                "name": "general_capa",
                "description": "General Post-Quantum Cryptography Agent that answers general questions.",
            },
        ]

        router_node = create_router_node(candidates)

        workflow = StateGraph(AgentState)
        workflow.add_node("router", router_node)
        workflow.add_node("security_analysis", security_workflow)
        workflow.add_node("general_capa", general_workflow)

        workflow.add_edge(START, "router")

        def route_condition(state):
            return state["next"]

        workflow.add_conditional_edges(
            "router",
            route_condition,
        )

        workflow.add_edge("security_analysis", END)
        workflow.add_edge("general_capa", END)
        workflow.set_entry_point("router")

        return workflow.compile(checkpointer=checkpointer)
