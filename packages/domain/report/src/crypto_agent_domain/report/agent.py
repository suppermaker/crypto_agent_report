from langgraph.checkpoint.base import BaseCheckpointSaver
from langgraph.graph import END, START, StateGraph

from crypto_agent_core.interfaces.agents import DomainAgent

from .orchestration import router_node
from .state import ReportState
from .workflows.image.agent import agent as image_subgraph
from .workflows.qa_problem.agent import qa as qa_subgraph
from .workflows.report_lifecycle.agent import orchestrator as report_lifecycle_subgraph


class REPORTAgent(DomainAgent):
    name = "密测智能体"
    description = "密评报告生成专家"

    router_node = staticmethod(router_node)

    def build_graph(self, checkpointer: BaseCheckpointSaver = None, backend=None):
        agent = StateGraph(ReportState)

        agent.add_node("router", self.router_node)
        agent.add_node("image", image_subgraph)
        agent.add_node(
            "orchestrator",
            report_lifecycle_subgraph.with_config({"recursion_limit": 100}),
        )
        agent.add_node("qa_problem", qa_subgraph)

        agent.add_edge(START, "router")
        agent.add_edge("image", END)
        agent.add_edge("orchestrator", END)
        agent.add_edge("qa_problem", END)

        return agent.compile(checkpointer=checkpointer, name="Report Generation Expert")
