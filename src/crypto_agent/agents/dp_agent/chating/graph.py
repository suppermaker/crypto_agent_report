import os



from dotenv import load_dotenv
from langchain_litellm import ChatLiteLLM
from crypto_agent.agents.dp_agent.chating.prompts import prompt_common
from crypto_agent.agents.dp_agent.chating.tools import recall
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.prebuilt import create_react_agent, ToolNode

import pathlib
import sys
sys.path.append(str(pathlib.Path(__file__).parent))

from crypto_agent.agents.dp_agent.coding.tools import skip_tool, finish, \
    sync_run_python_interpreter,printcode
from crypto_agent.toolkits.code_search import explore_tree_structure, search_code_snippets, get_entity_contents


load_dotenv(override=True)
checkpointer = InMemorySaver()
chating_agent = create_react_agent(
        model=ChatLiteLLM(
            model="openai/qwen3-coder-plus",
            api_base='https://dashscope.aliyuncs.com/compatible-mode/v1',
            api_key=os.getenv("QWEN_API_KEY"),              
            streaming=True,
        ),
        tools=ToolNode([recall]),
        checkpointer=checkpointer,
        prompt=prompt_common
    )


