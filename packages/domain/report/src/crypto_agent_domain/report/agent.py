from langgraph.checkpoint.base import BaseCheckpointSaver
from langgraph.graph import END, START, StateGraph

from crypto_agent_core.interfaces.agents import DomainAgent

from .orchestration import (
    OPENWEBUI_FILES_PATTERN,
    _build_router_prompt,
    _has_generated_report,
    _has_pending_report_material_source,
    _last_user_message,
    _last_user_text,
    _message_content_has_file,
    _message_content_has_image,
    _message_content_text,
    _message_file_fields,
    _message_role_and_content,
    _messages_have_files,
    _report_not_generated_message,
    _route_to_edit_report_with_text,
    _route_to_generate_report_with_text,
    _route_to_manage_materials_with_text,
    _route_to_report_interaction_command,
    _state_file_items,
    _state_or_message_has_files,
    _unclear_route_result,
    route_to_edit_report,
    route_to_generate_report,
    route_to_image,
    route_to_manage_materials,
    route_to_orchestrator,
    route_to_qa_problem,
    route_to_report_interaction,
    router_node,
)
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
