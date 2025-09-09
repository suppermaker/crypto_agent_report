import os

from langchain_litellm import ChatLiteLLM
from langgraph.prebuilt import create_react_agent

from agents.security_proof_agent import prompt

agent = create_react_agent(
    model=ChatLiteLLM(
        api_base='https://api.moonshot.cn/v1',
        api_key=os.getenv("MOONSHOT_API_KEY"),
        model="openai/kimi-k2-turbo-preview",
        max_tokens=8192,
        streaming=True
    ),
    tools=[],
    prompt=prompt.system_prompt,
    name="Security Proof Expert"
)

