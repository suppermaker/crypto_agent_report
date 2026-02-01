import logging
import os

import uvicorn
from dotenv import load_dotenv
from fastapi import FastAPI

from crypto_agent_backend.api.endpoints import router
from crypto_agent_backend.api.report_config import STATIC_DIR, ForceDownloadStaticFiles
load_dotenv()
log_level = os.getenv("LOG_LEVEL", "INFO").upper()
logging.basicConfig(level=log_level)



app = FastAPI(
    title="LangGraph Agent OpenAI API",
    description="LangGraph Agent的OpenAI兼容接口",
    version="1.0.0",
)
app.include_router(router)

#挂载报告文件静态目录
print(f"静态文件目录: {STATIC_DIR}")
app.mount("/static", ForceDownloadStaticFiles(directory=STATIC_DIR), name="static")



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
