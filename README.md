pip install uv

uv sync 

uv pip install -e .

set .env

bash scripts/build_index.sh 

langgraph dev