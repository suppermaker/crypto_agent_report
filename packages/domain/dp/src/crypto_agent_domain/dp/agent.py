from __future__ import annotations

from deepagents import create_deep_agent
from deepagents.middleware import SkillsMiddleware
from langgraph.checkpoint.base import BaseCheckpointSaver
from langchain.agents import create_agent
from langgraph.graph import StateGraph
from langchain.agents import AgentState


from crypto_agent_core.interfaces.agents import DomainAgent
from crypto_agent_infra.llm.completion.qwen import qwen3_max
from crypto_agent_domain.dp.workflows.code_generate.graph import code_generate_graph
from crypto_agent_domain.dp.workflows.common_chat.graph import common_chat_graph
from crypto_agent_domain.dp.nodes.router import router_agent



class DPAgent(DomainAgent):
    name = "Differential Privacy Agent"
    description = "专注于差分隐私（DP）领域的专家代理，具备规划、代码编写及利用CEGIS验证DP算法的能力。"

    def build_graph(self, checkpointer: BaseCheckpointSaver = None, backend = None):


        # 使用 router_agent 作为入口节点进行路由决策
        builder = StateGraph(AgentState)

        # 添加路由节点作为入口点
        builder.add_node("router", router_agent)
        # 添加两个工作流节点
        builder.add_node("code_generate_workflow", code_generate_graph)
        builder.add_node("common_chat_workflow", common_chat_graph)

        # 设置路由节点为入口点
        builder.set_entry_point("router")

        agent = builder.compile(checkpointer=checkpointer)

        return agent
        
