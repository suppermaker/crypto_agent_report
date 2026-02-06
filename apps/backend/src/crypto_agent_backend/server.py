import logging
import os

import uvicorn
from dotenv import load_dotenv
from fastapi import FastAPI
from starlette.middleware.cors import CORSMiddleware

from crypto_agent_backend.api.endpoints import router
from crypto_agent_core.runtime.registry.registry import get_agent_registry

load_dotenv()
log_level = os.getenv("LOG_LEVEL", "INFO").upper()
logging.basicConfig(level=log_level)

app = FastAPI(title="玄知 Agent API", version="3.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(router)

get_agent_registry()  # Preload the agent registry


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
