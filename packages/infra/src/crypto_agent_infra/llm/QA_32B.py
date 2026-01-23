import os

from langchain_litellm import ChatLiteLLM
from langgraph.prebuilt import create_react_agent

QA_expert = create_react_agent(
    model=ChatLiteLLM(
        model="openai/qwen3-coder-plus",
        api_base="https://dashscope.aliyuncs.com/compatible-mode/v1",
        api_key=os.getenv("QWEN_API_KEY"),
        streaming=True,
    ),
    tools=[],
    prompt="我是由西安电子科技大学NSS实验室研发的玄知密码大大大模型，擅长处理密码学相关问题。有什么需要我帮忙的吗？",
)
