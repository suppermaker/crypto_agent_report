import os
from langchain_litellm import ChatLiteLLM
from langgraph.prebuilt import create_react_agent
from langchain_litellm import ChatLiteLLM
from crypto_agent.agents.he_agent.searching.prompts import prompt_searching

from crypto_agent.agents.he_agent.searching.tools import search, transfer_to_planning_agent,finish


# os.environ["HTTPS_PROXY"] = "http://127.0.0.1:7897"
# os.environ["HTTP_PROXY"] = "http://127.0.0.1:7897"

searching_agent = create_react_agent(
        model=ChatLiteLLM(
            model="openai/qwen3-coder-plus",
            api_base='https://dashscope.aliyuncs.com/compatible-mode/v1',
            api_key=os.getenv("QWEN_API_KEY"),
            # api_base='https://open.bigmodel.cn/api/paas/v4',
            # api_key=os.getenv("GLM_API_KEY"),
            # model="openai/glm-4.5",
            streaming=True
        ),
        tools=[search, transfer_to_planning_agent,finish],
        prompt=prompt_searching
    )
