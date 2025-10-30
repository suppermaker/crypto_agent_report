import os

from langgraph.prebuilt import create_react_agent, ToolNode
from langchain_litellm import ChatLiteLLM
from langgraph.checkpoint.memory import InMemorySaver
from langchain_tavily import TavilyExtract, TavilySearch

from crypto_agent.agents.bc_agent.research.prompts import PLANNING_PROMPT, EXECUTION_PROMPT, SUMMARY_PROMPT
from crypto_agent.agents.bc_agent.research.tools import retrieve_documents
from dotenv import load_dotenv
load_dotenv()

research_planning_agent = create_react_agent(
    model=ChatLiteLLM(
        model="openai/qwen3-max",
        api_base='https://dashscope.aliyuncs.com/compatible-mode/v1',
        api_key=os.getenv("QWEN_API_KEY"),
        streaming=True
    ),
    tools=[],
    prompt=PLANNING_PROMPT
)

# executor_tools = [
#     retrieve_documents,
#     # TavilySearch(max_results=5, include_answer=True, tavily_api_key=os.getenv("TAVILY_API_KEY")),
#     # TavilyExtract(tavily_api_key=os.getenv("TAVILY_API_KEY")),
# ]
executor_agent = create_react_agent(
    model=ChatLiteLLM(
        model="openai/qwen3-max",
        api_base='https://dashscope.aliyuncs.com/compatible-mode/v1',
        api_key=os.getenv("QWEN_API_KEY"),
        temperature=0,
        streaming=True
    ),
    tools=[],
    prompt=EXECUTION_PROMPT
)

# summary_agent = create_react_agent(
#     model=ChatLiteLLM(
#         model="openai/qwen3-max",
#         api_base='https://dashscope.aliyuncs.com/compatible-mode/v1',
#         api_key=os.getenv("QWEN_API_KEY"),
#         temperature=0,
#         streaming=True
#     ),
#     tools=[],
#     prompt=SUMMARY_PROMPT
# )