from typing import Literal

from langchain.tools import tool
from langgraph.types import Command


@tool
def route(goto: str) -> Command[Literal["planning_agent","coding_agent"]]:
    """
    路由到ZKP专家处理用户请求。
    
    参数:
    - goto: 目标专家 ("planning_agent" 用于ZKP需求处理)
    
    注意：所有ZKP相关需求都应该路由到 "planning_agent"，
    planning_agent会负责需求分析，并在适当时机自动转交给coding_agent。
    """
    return Command(
        goto=goto,
        graph=Command.PARENT,
    )