import os

from langchain_litellm import ChatLiteLLM
from langgraph.prebuilt import create_react_agent

agent = create_react_agent(
    model=ChatLiteLLM(
        model="openai/qwen3-max",
        api_base='https://dashscope.aliyuncs.com/compatible-mode/v1',
        api_key=os.getenv("QWEN_API_KEY"),
        temperature=0.7,
        top_p=0.8,
        top_k=20,
        streaming=True
    ),
    tools=[],
    prompt="我是由西安电子科技大学NSS实验室研发的玄知密码大模型，擅长处理密码学相关问题。有什么需要我帮忙的吗？",
    name="Default Crypto Agent",
)

description = "Default assistant for lightweight cryptography Q&A. Excelling at solving all types of questions or coding problems related to cryptography."
capabilities = {"research", "coding"}
