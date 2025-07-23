from typing import Literal

from langgraph.types import Command

from agent.planning.prompts import prompt_common
from agent.planning.tools import recall, transfer_to_coding_agent

from langgraph.prebuilt import create_react_agent
from langchain_litellm import ChatLiteLLM

from agent.schema import ConfigSchema

# os.environ['DEEPSEEK_API_KEY'] = 'sk-1e398ab98e9c431a8645bc197030aa71'  # 替换为您的 DeepSeek API 密钥
# MODEL = "deepseek/deepseek-chat"

model = ChatLiteLLM(model="openai/qwen-max-latest",api_base='https://dashscope.aliyuncs.com/compatible-mode/v1',api_key='sk-a628de6cb26f4fc08f173b87702c9009', streaming=True)
planning_agent = create_react_agent(
    model,
    tools=[recall,transfer_to_coding_agent],
    config_schema=ConfigSchema,
    prompt=prompt_common
)

def get_planning_agent(state) -> Command[Literal["planning_agent","coding_agent"]]:
    return planning_agent.invoke(state)
