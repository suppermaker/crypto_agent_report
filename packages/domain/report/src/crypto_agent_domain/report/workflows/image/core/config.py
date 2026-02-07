import os
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()



# 方案 A: 本地部署
# DASHSCOPE_API_KEY = "EMPTY"
# API_BASE_URL = "http://localhost:8010/v1"
# MODEL_NAME = "glm-4v"


# 方案 B: 阿里云 API
DASHSCOPE_API_KEY = os.getenv('DASHSCOPE_API_KEY')
API_BASE_URL = "https://dashscope.aliyuncs.com/compatible-mode/v1" # 阿里云的 OpenAI 兼容接口
MODEL_NAME = "qwen2.5-vl-72b-instruct"


if not DASHSCOPE_API_KEY:
    raise ValueError("请在 .env 文件中设置 DASHSCOPE_API_KEY 环境变量")

# --- 新增配置：OpenWebUI API ---
OPENWEBUI_BASE_URL = os.getenv('OPENWEBUI_BASE_URL', 'http://172.18.12.3:3081')
OPENWEBUI_API_KEY = os.getenv('OPENWEBUI_API_KEY')

# 模型配置
MODEL_CONFIG = {
    'model': MODEL_NAME,
    'temperature': 0.01, # 降低随机性，利于OCR
    'top_p': 0.1,
    'max_tokens': 4096
}