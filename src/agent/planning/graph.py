import os
from typing import Literal

from langgraph.types import Command

from agent.planning.prompts import prompt_common
from agent.planning.tools import recall, transfer_to_coding_agent

from langgraph.prebuilt import create_react_agent
from langchain_litellm import ChatLiteLLM

from agent.schema import ConfigSchema

planning_agent = create_react_agent(
        model=ChatLiteLLM(
            model="openai/qwen3-coder-plus",
            api_base='https://dashscope.aliyuncs.com/compatible-mode/v1',
            api_key=os.environ.get("QWEN_API_KEY"),
            streaming=True
        ),
        tools=[recall, transfer_to_coding_agent],
        config_schema=ConfigSchema,
        prompt=prompt_common
    )

def get_planning_agent(state) -> Command[Literal["planning_agent","coding_agent"]]:
    return planning_agent.invoke(state)
