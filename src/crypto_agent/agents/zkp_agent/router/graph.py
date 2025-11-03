import os

from langgraph.prebuilt import create_react_agent
from langchain_litellm import ChatLiteLLM

from .tools import route
agent_router = create_react_agent(
        model=ChatLiteLLM(
            model="openai/qwen3-coder-plus",
            api_base='https://dashscope.aliyuncs.com/compatible-mode/v1',
            api_key=os.getenv("QWEN_API_KEY"),
            # api_base='https://open.bigmodel.cn/api/paas/v4',
            # api_key=os.getenv("GLM_API_KEY"),
            # model="openai/glm-4.5",
            streaming=True
        ),
        tools=[route],
        prompt="你是零知识证明智能助手的路由器，负责将用户请求分发给合适的专家处理。\n\n"
               "**语言一致性原则**：\n"
               "- 用户用中文提问，必须用中文回答\n"
               "- 用户用英文提问，可以用英文回答\n"
               "- 始终保持与用户输入语言的一致性\n\n"
               "路由规则：\n"
               "对于所有用户请求（无论是否与ZKP相关），都使用 route(goto='planning_agent')：\n"
               "- ZKP相关需求：planning_agent会进行需求分析，并在适当时机自动转交给coding_agent\n"
               "- 一般问题/闲聊：planning_agent会直接友好地回答用户的问题\n\n"
               "注意：不要直接路由到coding_agent，所有请求都应该先经过planning_agent处理。"
    )
