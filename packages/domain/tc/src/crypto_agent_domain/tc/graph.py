from typing import Annotated, TypedDict

from langchain.agents import create_agent
from langchain.agents.middleware import ModelRequest, dynamic_prompt
from langgraph.graph import StateGraph, add_messages
from langgraph.types import Command

from crypto_agent_domain.tc.workflows.code_generate.graph import graph as code_generate_graph
from crypto_agent_domain.tc.workflows.knowledge_qa.graph import graph as knowledge_qa_graph
from crypto_agent_infra.llm.completion.qwen import qwen3_max


class State(TypedDict):
    messages: Annotated[list, add_messages]

WORKFLOW_DESCRIPTIONS = {
    "knowledge_qa": "机密计算领域知识检索与问答。",
    "code_generate": "机密计算场景的方案设计与代码生成。",
}


@dynamic_prompt
def _workflow_prompt(_: ModelRequest) -> str:
    return f"""你需要在候选工作流中挑选最贴切的一个目标，以处理当前需求。

候选工作流：
{WORKFLOW_DESCRIPTIONS}

注意事项：
- 仅输出工作流名称，禁止添加额外内容。
- 务必确保所选名称与候选字典中的 key 完全匹配。
"""


_workflow_router = create_agent(
    model=qwen3_max,
    tools=[],
    middleware=[_workflow_prompt],
)


def _route_workflow(state: State) -> Command:
    target_name = _workflow_router.invoke(input=state)["messages"][-1].content
    return Command(goto=target_name)


def build_graph(checkpointer=None):
    builder = StateGraph(State)
    builder.add_node("workflow_router", _route_workflow)
    builder.add_node("knowledge_qa", knowledge_qa_graph)
    builder.add_node("code_generate", code_generate_graph)
    builder.set_entry_point("workflow_router")
    return builder.compile(checkpointer=checkpointer, name="Confidential Computing Expert")


agent = build_graph()

description = "An AI agent specialized in confidential computing and trusted execution environments. It provides expertise in TPM (Trusted Platform Module), Intel SGX, ARM TrustZone, and other TEE technologies. Capable of answering questions about secure enclaves, attestation, and generating code for trusted computing scenarios."

capabilities = {"research", "coding"}
