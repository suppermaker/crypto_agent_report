from __future__ import annotations

from langchain.agents import AgentState
from langgraph.checkpoint.base import BaseCheckpointSaver
from langgraph.graph import StateGraph

from crypto_agent_core.interfaces.agents import DomainAgent
from crypto_agent_domain.dp.nodes.router import build_router_agent
from crypto_agent_domain.dp.utils.sandbox import apply_dp_sandbox_snapshot
from crypto_agent_domain.dp.workflows.code_generate.graph import build_code_generate_graph
from crypto_agent_domain.dp.workflows.common_chat.graph import build_common_chat_graph



class DPAgent(DomainAgent):
    name = "Differential Privacy Agent"
    description = "专注于差分隐私（DP）领域的专家代理，具备规划、代码编写及利用CEGIS验证DP算法的能力。"

    def build_graph(self, checkpointer: BaseCheckpointSaver = None, backend = None):
        backend = apply_dp_sandbox_snapshot(backend)
        router_agent = build_router_agent(backend=backend)
        common_chat_graph = build_common_chat_graph(backend=backend)
        code_generate_graph = build_code_generate_graph(backend=backend)

        builder = StateGraph(AgentState)
        builder.add_node("router", router_agent)
        builder.add_node("code_generate_workflow", code_generate_graph)
        builder.add_node("common_chat_workflow", common_chat_graph)
        builder.set_entry_point("router")

        return builder.compile(checkpointer=checkpointer)
        
