from typing import Literal

from langchain.tools import tool
from langgraph.types import Command

from agents import subagent_registry


@tool(description=f"""
    根据用户当前输入移交控制权：
     Args:
        expert_names (str): Expert model to transfer to. Optional values:{subagent_registry.keys()}
    """)
def route(goto:str) -> Command[Literal["planning_agent","QA_expert"]]:
    return Command(
        goto=goto,
        graph=Command.PARENT,
    )