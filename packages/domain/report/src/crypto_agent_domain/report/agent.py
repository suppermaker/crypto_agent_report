from langgraph.checkpoint.base import BaseCheckpointSaver
from langgraph.graph import END, START, StateGraph

from crypto_agent_core.interfaces.agents import (
    AgentCapabilityManifest,
    AgentOperation,
    AgentPermission,
    DomainAgent,
)

from .orchestration import router_node
from .state import ReportState
from .workflows.image.agent import agent as image_subgraph
from .workflows.qa_problem.agent import qa as qa_subgraph
from .workflows.report_lifecycle.agent import orchestrator as report_lifecycle_subgraph


class REPORTAgent(DomainAgent):
    name = "密测智能体"
    description = "密评报告生成专家"
    capability_manifest = AgentCapabilityManifest(
        manifest_version="1.0",
        agent_version="0.1.0",
        input_types=("text", "image", "document", "report_material"),
        operations=(
            AgentOperation("manage_materials", "提取、整理、索引并确认密评报告材料"),
            AgentOperation("generate_report", "生成、审核、渲染并发布密评报告"),
            AgentOperation("report_interaction", "查询和解释已生成报告内容"),
            AgentOperation("edit_report", "修改已生成报告的指定章节"),
            AgentOperation("image_processing", "分析聊天图片或提取、归档文档图片"),
            AgentOperation("qa_problem", "检索密码测评题库、标准与规范知识"),
        ),
        permissions=(
            AgentPermission("model_access", True, "调用文本、视觉和 embedding 模型"),
            AgentPermission("report_storage", True, "读写线程隔离的报告、证据和图片产物"),
            AgentPermission("uploaded_files", True, "读取用户明确上传的报告材料"),
            AgentPermission("external_services", False, "按部署配置访问数据收集、向量库和对象存储"),
        ),
        output_types=("chat_message", "report_docx", "report_json", "evidence_manifest", "image_analysis"),
    )
    capabilities = capability_manifest.model_dump()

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
