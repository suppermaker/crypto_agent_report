import os

from langchain_litellm import ChatLiteLLM
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.prebuilt import create_react_agent, ToolNode

from crypto_agent.agents.oe_agent.coding.tools import skip_tool, finish, sync_run_python_interpreter
from crypto_agent.toolkits.code_search import explore_tree_structure, search_code_snippets, get_entity_contents

checkpointer = InMemorySaver()
coding_agent = create_react_agent(
    model=ChatLiteLLM(
        model="openai/qwen3-coder-plus",
        api_base='https://dashscope.aliyuncs.com/compatible-mode/v1',
        api_key=os.getenv("QWEN_API_KEY"),
        temperature=0.7,
        top_p=0.8,
        top_k=20,
        streaming=True,
    ),
    tools=ToolNode([explore_tree_structure, search_code_snippets, get_entity_contents, skip_tool, finish, sync_run_python_interpreter]),
    checkpointer=checkpointer,
    prompt="""You are a helpful assistant that can interact with a computer to solve confidential computing tasks.
<IMPORTANT>
* If user provides a path, you should NOT assume it's relative to the current working directory. Instead, you should explore the file system to find the file before working on it.
* Do NOT generate new code after successful validation and verification.
* **CRITICAL**: Ensure the code is complete and functional. The code must meet all task requirements, including proper TPM/SGX/TrustZone usage, security considerations, and error handling.
* Always consider security implications when working with trusted execution environments.
</IMPORTANT>
"""
)
