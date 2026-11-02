import os

from langchain_litellm import ChatLiteLLM

qwen3_max = ChatLiteLLM(
    model="openai/qwen3-max",
    api_base="https://dashscope.aliyuncs.com/compatible-mode/v1",
    api_key=os.getenv("QWEN_API_KEY"),
    # temperature=0.7,
    # top_p=0.8,
    # top_k=20,
    streaming=True,
)

qwen3_8_flash = ChatLiteLLM(
    model="openai/qwen3.8-flash",
    api_base="https://dashscope.aliyuncs.com/compatible-mode/v1",
    api_key=os.getenv("QWEN_API_KEY"),
    streaming=True,
)

qwen3_coder_plus = ChatLiteLLM(
    model="openai/qwen3-coder-plus",
    api_base="https://dashscope.aliyuncs.com/compatible-mode/v1",
    api_key=os.getenv("QWEN_API_KEY"),
    # temperature=0.7,
    streaming=True,
)

qwen3_next_80b_a3b_instruct = ChatLiteLLM(
    model="openai/qwen3-next-80b-a3b-instruct",
    api_base="https://dashscope.aliyuncs.com/compatible-mode/v1",
    api_key=os.getenv("QWEN_API_KEY"),
    streaming=True,
)
