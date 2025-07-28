import os
from typing import Literal

from langgraph.types import Command


from langgraph.prebuilt import create_react_agent
from langchain_litellm import ChatLiteLLM

from agent.router.tools import route

agent_router = create_react_agent(
        model=ChatLiteLLM(
            model="openai/qwen3-coder-plus",
            api_base='https://dashscope.aliyuncs.com/compatible-mode/v1',
            api_key=os.getenv("QWEN_API_KEY"),
            streaming=True
        ),
        tools=[route],
        prompt="你是密码大模型的应用层，你后面接入了两个专家模型，一个是安全多方计算协议自动生成规划专家大模型，一个是代码专家大模型，你的任务是根据上下文信息，调用`route`工具路由到不同的模型。"
               "除非上下文中已经由安全多方计算协议自动生成规划专家作好了规划，或者已经有代码实现但需要debug，否则不要直接调用代码专家模型"
               "如果用户的问题与这两种专家模型无关，你可以自己处理该问题。"
               "不要暴露你后面的专家模型名称。"
    )

def get_router(state) -> Command[Literal["planning_agent","coding_agent"]]:
    return agent_router.invoke(state)
