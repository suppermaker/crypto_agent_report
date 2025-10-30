import os

# # 禁用LiteLLM的向量存储功能
# os.environ.setdefault("LITELLM_USE_VERTEXAI", "False")
# os.environ.setdefault("LITELLM_USE_AZURE", "False")
# os.environ.setdefault("LITELLM_USE_OPENAI", "False")
# os.environ.setdefault("LITELLM_DROP_PARAMS", "True")
from crypto_agent.agents.dp_agent.planning.prompts import prompt_common
from crypto_agent.agents.dp_agent.planning.tools import recall, transfer_to_coding_agent,extract_code_snippets,transfer_to_chating_agent

from langgraph.prebuilt import create_react_agent
from langchain_litellm import ChatLiteLLM

from dotenv import load_dotenv
load_dotenv(override=True)

planning_agent = create_react_agent(
        model=ChatLiteLLM(
            model="openai/qwen3-coder-plus",
            api_base='https://dashscope.aliyuncs.com/compatible-mode/v1',
            api_key=os.getenv("QWEN_API_KEY"),
            # api_base='https://open.bigmodel.cn/api/paas/v4',
            # api_key=os.getenv("GLM_API_KEY"),
            # model="openai/glm-4.5",
            streaming=True
        ),
        tools=[extract_code_snippets,recall, transfer_to_coding_agent,transfer_to_chating_agent],
        prompt=prompt_common
    )
