from langchain_core.runnables import RunnableConfig
from langgraph.graph import StateGraph, END, MessagesState
from langgraph.graph.state import CompiledStateGraph
from langgraph.types import Command

from agent.coding.nodes import initialize_agent_state, model_node, action_parser_node
from agent.coding.states import AgentState
from agent.schema import ConfigSchema
from typing import Any, Literal

import litellm

def create_workflow(
    model_name: str,
    repo_name: str,
    temperature: float=1.0,
    max_iterations: int=20
) -> CompiledStateGraph[Any, Any, Any]:
    workflow = StateGraph(AgentState, config_schema=ConfigSchema, input_schema=MessagesState, output_schema=AgentState)
    workflow.add_node("init", initialize_agent_state)
    workflow.add_node("agent", model_node)
    workflow.add_node("tools", action_parser_node)
    workflow.set_entry_point("init")
    workflow.add_edge("init", "agent")
    workflow.add_edge("tools", "agent")

    def should_continue(state: AgentState) -> Literal["tools", "end"]:
        if state.get("error"):
            state["final_output"] = f"任务因错误终止: {state['error']}"
            return "end"
        if state.get("final_output"):
            return "end"
        if state["iteration"] >= max_iterations:
            state["final_output"] = "达到最大迭代次数，任务终止"
            return "end"
        return "tools"

    workflow.add_conditional_edges(
        "agent",
        should_continue,
        {
            "tools": "tools",
            "end": END,
        }
    )

    config=RunnableConfig(configurable={
        "model_name": model_name,
        "repo_name": repo_name,
        "temperature": temperature,
        "max_iterations": max_iterations,
    })

    graph = workflow.compile()
    return graph.with_config(config)

MODEL_NAME = "openai/qwen3-coder-480b-a35b-instruct"
REPO_NAME = "NssMPClib"
litellm.api_base = 'https://dashscope.aliyuncs.com/compatible-mode/v1'
litellm.api_key = 'sk-a628de6cb26f4fc08f173b87702c9009'

coding_agent = create_workflow(MODEL_NAME, REPO_NAME)
def get_coding_agent(state) -> Command[Literal["coding_agent"]]:
    return coding_agent.invoke(state,stream_mode="messages")