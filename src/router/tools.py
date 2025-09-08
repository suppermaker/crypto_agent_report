from typing import Literal

from langchain.tools import tool
from langgraph.types import Command

route_table={
    "Cryptology Basics QA Expert":"QA_expert",
    "Secure Multi-Party Computation Code Implementation Expert":"planning_agent",
    "Security Proof Expert":"security_proofer",
}

@tool
def route(goto:str) -> Command[Literal["planning_agent","QA_expert"]]:
    """
    根据用户当前输入移交控制权：
     Args:
        expert_names (str): Expert model to transfer to. Optional values:[`Cryptology Basics QA Expert`,`Secure Multi-Party Computation Code Implementation Expert`,`Security Proof Expert`]
    """
    return Command(
        goto=route_table[goto],
        graph=Command.PARENT,
    )