from langchain.agents import AgentState
from langgraph.checkpoint.base import BaseCheckpointSaver
from langgraph.graph import StateGraph

from crypto_agent_core.interfaces.agents import DomainAgent
from crypto_agent_domain.he.nodes.router import router_agent
from crypto_agent_domain.he.workflows.code_generate.graph import code_generate_graph

# 导入子工作流
# from packages.domain.he.src.crypto_agent_domain.he.workflows.code_generate.graph import code_generate_workflow
# from packages.domain.he.src.crypto_agent_domain.he.workflows.knowledge_qa.graph import knowledge_qa_workflow
from crypto_agent_domain.he.workflows.knowledge_qa.graph import knowledge_qa_graph

# from crypto_agent_domain.he.workflows.code_generate.graph import code_generate_workflow
# from crypto_agent_domain.he.workflows.knowledge_qa.graph import knowledge_qa_workflow


class HEAgent(DomainAgent):
    name = "Homomorphic encryption Agent"
    description = "专注于同态加密（HE）领域的专家代理，具备规划、代码编写的能力。"

    def build_graph(self, checkpointer: BaseCheckpointSaver = None, backend=None):
        # 使用 router_agent 作为入口节点进行路由决策
        builder = StateGraph(AgentState)

        # 添加路由节点作为入口点
        builder.add_node("router", router_agent)
        # 添加两个工作流节点
        builder.add_node("code_generate_workflow", code_generate_graph)
        builder.add_node("knowledge_qa_workflow", knowledge_qa_graph)

        # 设置路由节点为入口点
        builder.set_entry_point("router")

        agent = builder.compile(checkpointer=checkpointer)

        return agent
