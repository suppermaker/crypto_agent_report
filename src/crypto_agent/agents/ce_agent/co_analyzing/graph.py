import os

from langchain_litellm import ChatLiteLLM
from langgraph.prebuilt import create_react_agent

from crypto_agent.agents.ce_agent.co_analyzing.prompts import prompt_common
from crypto_agent.agents.ce_agent.co_analyzing.tools import recall, transfer_to_er_analyzing_agent

co_analyzing_agent = create_react_agent(
        model=ChatLiteLLM(
            model="openai/qwen3-max",
            api_base='https://dashscope.aliyuncs.com/compatible-mode/v1',
            api_key=os.getenv("QWEN_API_KEY"),
            streaming=True
        ),
        tools=[recall, transfer_to_er_analyzing_agent],
        prompt=prompt_common
    )
