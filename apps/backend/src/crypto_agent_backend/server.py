from typing import List

import uvicorn
from dotenv import load_dotenv
from fastapi import FastAPI
from pydantic import BaseModel

from crypto_agent_core.runtime.endpoints.xuanzhi_v3_completion import xuanzhi_v3_chat_completions


load_dotenv()


# OpenAI兼容的数据模型
class ChatCompletionMessage(BaseModel):
    role: str  # "system", "user", "assistant"
    content: str
    name: str = None


class ChatCompletionMetadata(BaseModel):
    chat_id: str = None
    user_id: str = None


class ChatCompletionRequest(BaseModel):
    model: str = "langgraph-agent"
    messages: List[ChatCompletionMessage]
    stream: bool = False
    temperature: float = 0.7
    max_tokens: int = 2000
    metadata: ChatCompletionMetadata = None


app = FastAPI(
    title="LangGraph Agent OpenAI API",
    description="LangGraph Agent的OpenAI兼容接口",
    version="1.0.0",
)


@app.post("/v1/chat/completions")
async def chat_completions(request: ChatCompletionRequest):
    """OpenAI兼容的聊天补全接口"""
    if request.model == "xuanzhi-v3":
        return await xuanzhi_v3_chat_completions(request)


@app.get("/v1/models")
async def list_models():
    """返回支持的模型列表（OpenAI兼容）"""
    return {
        "object": "list",
        "data": [
            {
                "id": "xuanzhi-v3",
                "object": "model",
                "created": 1677610602,
                "owned_by": "custom",
            }
        ],
    }


@app.get("/health")
async def health_check():
    return {"status": "healthy"}


def main():
    print("""
       ========================================
       LangGraph Agent OpenAI 兼容接口已启动！

       使用方法：
       1. 在OpenWebUI中添加自定义模型：
          - 模型ID: langgraph-agent
          - API Base URL: http://localhost:8000/v1
          - 选择 "OpenAI" 格式

       2. 直接调用API：
          curl -X POST http://localhost:8000/v1/chat/completions \\
            -H "Content-Type: application/json" \\
            -d '{
              "model": "langgraph-agent",
              "messages": [{"role": "user", "content": "你好"}],
              "stream": false
            }'

       服务器运行在: http://localhost:8000
       ========================================
       """)

    uvicorn.run(app, host="0.0.0.0", port=8000)


if __name__ == "__main__":
    main()
