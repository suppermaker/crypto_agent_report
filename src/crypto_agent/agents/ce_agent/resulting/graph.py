import os

from langchain_litellm import ChatLiteLLM
from langgraph.prebuilt import create_react_agent

from crypto_agent.agents.ce_agent.resulting.prompts import prompt_common
from crypto_agent.agents.ce_agent.resulting.tools import recall, finish

resulting_agent = create_react_agent(
        model=ChatLiteLLM(
            model="openai/qwen3-max",
            api_base='https://dashscope.aliyuncs.com/compatible-mode/v1',
            api_key=os.getenv("QWEN_API_KEY"),
            streaming=True
        ),
        tools=[recall, finish],
        prompt=prompt_common
    )

