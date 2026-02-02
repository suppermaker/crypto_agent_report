from langchain.agents import create_agent
from langgraph.checkpoint.memory import InMemorySaver

from crypto_agent_domain.tc.coding.tools import skip_tool, finish, sync_run_python_interpreter
from crypto_agent_capabilities.code_search import explore_tree_structure, search_code_snippets, get_entity_contents
from crypto_agent_infra.llm.completion.qwen import qwen3_coder_plus

checkpointer = InMemorySaver()
coding_agent = create_agent(
    model=qwen3_coder_plus,
    tools=[explore_tree_structure, search_code_snippets, get_entity_contents, skip_tool, finish, sync_run_python_interpreter],
    checkpointer=checkpointer,
    system_prompt="""You are a helpful assistant that can interact with a computer to solve confidential computing tasks.
<IMPORTANT>
* If user provides a path, you should NOT assume it's relative to the current working directory. Instead, you should explore the file system to find the file before working on it.
* Do NOT generate new code after successful validation and verification.
* **CRITICAL**: Ensure the code is complete and functional. The code must meet all task requirements, including proper TPM/SGX/TrustZone usage, security considerations, and error handling.
* Always consider security implications when working with trusted execution environments.
* Do NOT claim to have created files, executed code, or accessed system resources unless you actually did.
* If the user requests a generic crypto example without TEE context, provide a minimal, secure, library-based sample without forcing TEE frameworks.
</IMPORTANT>
"""
)
