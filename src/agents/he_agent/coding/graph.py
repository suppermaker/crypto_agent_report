import os

from langchain_litellm import ChatLiteLLM
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.prebuilt import create_react_agent, ToolNode

from agents.he_agent.coding.tools import skip_tool, finish, \
    sync_run_python_interpreter,validate_homomorphic_encryption_with_piston
from toolkits.code_search import explore_tree_structure, search_code_snippets, get_entity_contents

# os.environ["HTTPS_PROXY"] = "http://127.0.0.1:7897"
# os.environ["HTTP_PROXY"] = "http://127.0.0.1:7897"

checkpointer = InMemorySaver()
coding_agent = create_react_agent(
        model=ChatLiteLLM(
            # model = "anthropic/claude-sonnet-4-20250514",
            # anthropic_api_key=os.environ["ANTHROPIC_API_KEY"],
            model="openai/qwen3-coder-plus",
            api_base='https://dashscope.aliyuncs.com/compatible-mode/v1',
            api_key=os.getenv("QWEN_API_KEY"),
            temperature=0.7,
            top_p=0.8,
            top_k=20,
            # api_base='https://api.moonshot.cn/v1',
            # api_key=os.getenv("MOONSHOT_API_KEY"),
            # model="openai/kimi-k2-turbo-preview",
            # temperature=0.6,
            # max_tokens=16384,
            # api_base='https://open.bigmodel.cn/api/paas/v4',
            # api_key=os.getenv("GLM_API_KEY"),
            # model="openai/glm-4.5",
            streaming=True,
        ),
        tools=ToolNode([explore_tree_structure,search_code_snippets,get_entity_contents, skip_tool, finish, sync_run_python_interpreter,validate_homomorphic_encryption_with_piston]),
        checkpointer=checkpointer,
        prompt="""You are a helpful assistant that can interact with a computer to solve tasks.
<IMPORTANT>
* If user provides a path, you should NOT assume it's relative to the current working directory. Instead, you should explore the file system to find the file before working on it.
* After successful validation with piston, you MUST perform algorithm principle verification before calling 'finish'.
* Algorithm principle verification MUST include:
  - Mathematical correctness of homomorphic operations
  - Key consistency across all operations  
  - Encoding/decoding consistency with proper scaling factors
  - Homomorphic property validation (addition/multiplication as per algorithm)
* If validation fails, you MUST debug and regenerate the code, then validate again.
* Do NOT generate new code after successful validation and principle verification.
* **CRITICAL**: Ensure the code is complete and functional. Do not sacrifice code completeness for validation. The code must meet all task requirements, including correct algorithms, key consistency, and proper encoding for homomorphic encryption.
* **NEVER** reduce code volume just to pass sandbox validation - maintain full algorithm implementation.
</IMPORTANT>
"""

    )
