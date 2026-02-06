from __future__ import annotations

import os
from langchain_litellm import ChatLiteLLM


qwen3_max = ChatLiteLLM(
    model="openai/qwen3-max",
    api_base="https://dashscope.aliyuncs.com/compatible-mode/v1",
    api_key=os.getenv("QWEN_API_KEY"),
    streaming=False,
)
default_model = qwen3_max
