
import os
from dotenv import load_dotenv
from fastapi.staticfiles import StaticFiles

load_dotenv()

script_path = os.path.abspath(__file__)

# 获取脚本所在目录
script_dir = os.path.dirname(script_path)
print(f"脚本所在目录: {script_dir}")

STATIC_DIR = os.path.join(script_dir, "../../../../static/report_agent_static")


app = FastAPI(
    title="LangGraph Agent OpenAI API",
    description="LangGraph Agent的OpenAI兼容接口",
    version="1.0.0",
)
