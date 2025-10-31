import os
from langchain_litellm import ChatLiteLLM
from langgraph.prebuilt import create_react_agent

from crypto_agent.agents.oe_agent.searching.prompts import prompt_searching
from crypto_agent.agents.oe_agent.searching.tools import search, transfer_to_planning_agent, finish

searching_agent = create_react_agent(
    model=ChatLiteLLM(
        model="openai/qwen3-coder-plus",
        api_base='https://dashscope.aliyuncs.com/compatible-mode/v1',
        api_key=os.getenv("QWEN_API_KEY"),
        streaming=True
    ),
    tools=[search, transfer_to_planning_agent, finish],
    prompt=prompt_searching
)
