import os
from .prompts import prompt_common
from .tools import recall, transfer_to_coding_agent

from langgraph.prebuilt import create_react_agent
from langchain_litellm import ChatLiteLLM

planning_agent = create_react_agent(
        model=ChatLiteLLM(
            model="openai/qwen3-coder-plus",
            api_base=os.getenv("QWEN_BASE_URL"),
            api_key=os.getenv("QWEN_API_KEY"),
            streaming=True
        ),
        tools=[recall, transfer_to_coding_agent],
        prompt=prompt_common
    )
