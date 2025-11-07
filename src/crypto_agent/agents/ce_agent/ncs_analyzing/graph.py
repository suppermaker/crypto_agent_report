import os

from langchain_litellm import ChatLiteLLM
from langgraph.prebuilt import create_react_agent

from crypto_agent.agents.ce_agent.ncs_analyzing.prompts import prompt_common
from crypto_agent.agents.ce_agent.ncs_analyzing.tools import recall, transfer_to_ecs_analyzing_agent

ncs_analyzing_agent = create_react_agent(
        model=ChatLiteLLM(
            model="openai/qwen3-max",
            api_base='https://dashscope.aliyuncs.com/compatible-mode/v1',
            api_key=os.getenv("QWEN_API_KEY"),
            # api_base='https://open.bigmodel.cn/api/paas/v4',
            # api_key=os.getenv("GLM_API_KEY"),
            # model="openai/glm-4.5",
            streaming=True
        ),
        tools=[recall, transfer_to_ecs_analyzing_agent],
        prompt=prompt_common
    )
