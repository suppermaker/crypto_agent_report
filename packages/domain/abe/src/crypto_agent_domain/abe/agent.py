from __future__ import annotations

from langgraph.checkpoint.base import BaseCheckpointSaver

from crypto_agent_domain.abe.nodes.router import router_agent
from crypto_agent_core.interfaces.agents import DomainAgent
from crypto_agent_domain.abe.workflows.code_generate.advisor.graph import code_generate_graph
from crypto_agent_domain.abe.workflows.concept_explainer.graph import concept_explainer_graph
from langchain.agents import create_agent
from langgraph.graph import StateGraph
from langchain.agents import AgentState


class ABEAgent(DomainAgent):
    name = "ABE Agent"
    description = "Attribute-Based Encryption (ABE) expert agent with advisor, planning, and coding workflows."

    def build_graph(self, checkpointer: BaseCheckpointSaver = None, backend = None):


        # 使用 router_agent 作为入口节点进行路由决策
        builder = StateGraph(AgentState)

        # 添加路由节点作为入口点
        builder.add_node("router", router_agent)
        # 添加两个工作流节点
        builder.add_node("code_generate_workflow", code_generate_graph)
        builder.add_node("common_chat_workflow", concept_explainer_graph)

        # 设置路由节点为入口点
        builder.set_entry_point("router")

        agent = builder.compile(checkpointer=checkpointer)

        return agent

