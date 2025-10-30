import os
from typing import TypedDict, Annotated, Literal
from langgraph.prebuilt import create_react_agent
from langchain_litellm import  ChatLiteLLM
from langgraph.graph import StateGraph, add_messages
from langgraph.checkpoint.memory import MemorySaver
from langchain.tools import tool
from langgraph.types import Command
from langgraph.constants import END
from langchain_core.messages import AnyMessage

from crypto_agent.agents.bc_agent.coding.graph import coding_agent
from crypto_agent.agents.bc_agent.planning.graph import planning_agent
from crypto_agent.agents.bc_agent.research.graph import research_planning_agent, executor_agent
from crypto_agent.agents.bc_agent.prompt import ROUTE_PROMPT
from crypto_agent.types import AgentCapability

from dotenv import load_dotenv
load_dotenv()

# 定义状态
class State(TypedDict):
    messages: Annotated[list, add_messages]

# 定义Supervisor监管者
@tool(description="""
    根据用户当前意图移交控制权至区块链子智能体。 
    Args:
        expert_names (str): Expert model to transfer to. Optional values:[planning_agent, research_planning_agent]
    """)
def route_internal(expert_names: Literal["planning_agent", "research_planning_agent"]) -> Command[Literal["planning_agent, research_planning_agent"]]:
    return Command(goto=expert_names, graph=Command.PARENT)

supervisor = create_react_agent(
    model=ChatLiteLLM(
            model="openai/qwen3-coder-plus",
            api_base='https://dashscope.aliyuncs.com/compatible-mode/v1',
            api_key=os.getenv("QWEN_API_KEY"),
            streaming=True,
            temperature=0.0,
        ),
    tools=[route_internal],
    prompt=ROUTE_PROMPT
)

# 定义图
builder = StateGraph(State)
# 子智能体节点
builder.add_node("supervisor", supervisor)  # 主管节点
# 代码生成节点
builder.add_node("planning_agent", planning_agent)
builder.add_node("coding_agent", coding_agent)
# research节点
builder.add_node("research_planning_agent", research_planning_agent)
builder.add_node("executor_agent", executor_agent)

builder.set_entry_point("supervisor")

builder.add_edge("research_planning_agent", "executor_agent")
builder.add_edge("executor_agent", END)

agent = builder.compile(name="Block chain expert")

description = "An expert in the blockchain field, proficient in explaining public chains and consortium chains, Fabric, consensus mechanisms, account models, UTXO vs. Account, EVM and Solidity, smart contract security, DeFi, cross-chain technologies, Layer 2 solutions, MEV, gas fees and optimization, wallet signatures and key management, NFTs, and governance, with expertise in performing smart contract vulnerability detection."
capabilities: set[AgentCapability] = {"research", "coding"}

    