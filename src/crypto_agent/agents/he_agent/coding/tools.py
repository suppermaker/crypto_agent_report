import os
import re
import requests
from typing import List, Any, Annotated, Dict
import aiohttp
import nest_asyncio
from langchain_core.tools import tool
from langgraph.prebuilt import InjectedState
from crypto_agent.agents.he_agent.coding.prompts import HOMOMORPHIC_ENCRYPTION_RULE


@tool
def finish():
    """
    Finish the interaction when the task is complete OR if the assistant cannot proceed further with the task.
    """
    return "Task completed. No further action required."


@tool
def skip_tool():
    """
    This is a placeholder tool that does nothing.
    It MUST be used if no tool is needed before finish.
    """
    return (
        'Verify if the found locations contain all the necessary information to address the task, and check for any relevant references in other parts of the codebase that may not have appeared in the search results. '
        'If not, continue searching for additional locations related to the task.\n'
        'If you think you can solved the task based on the information currently obtained, please send your final answer to user through message and then call `finish` to finish.\n'
        'IMPORTANT: YOU SHOULD NEVER ASK FOR HUMAN HELP.\n'
    )


