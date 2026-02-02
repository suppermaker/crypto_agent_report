from typing import TypedDict, Annotated, Literal
from deepagents import CompiledSubAgent

from langgraph.graph import StateGraph, add_messages
from langgraph.types import Command
from dotenv import load_dotenv
from langchain.agents import create_agent
from langgraph.checkpoint.memory import InMemorySaver
from crypto_agent_domain.abe.workflows.code_generate.coding.tools import skip_tool, finish, sync_run_python_interpreter
from crypto_agent_infra.llm.completion.qwen import qwen3_max
from crypto_agent_capabilities.code_search import (
    explore_tree_structure,
    get_entity_contents,
    search_code_snippets,
)

load_dotenv()

checkpointer = InMemorySaver()
coding_agent = create_agent(
    model=qwen3_max,
    tools=[
        explore_tree_structure,
        search_code_snippets,
        get_entity_contents,
        skip_tool,
        finish,
        sync_run_python_interpreter,
    ],
    checkpointer=checkpointer,
    system_prompt="""You are a helpful assistant that can interact with a computer to solve tasks.
<IMPORTANT>
* If user provides a path, you should NOT assume it's relative to the current working directory. Instead, you should explore the file system to find the file before working on it.
* Always follow the ABE_RULE from prompts.py when reasoning about encryption or decryption.
* You have access to a sandbox Python interpreter via the run_python_interpreter tool. Use it to test your code after generating it.
* After testing your code successfully, you MUST call the finish() tool to complete the task.
</IMPORTANT>
""",
)

coding_agents = CompiledSubAgent(
    name="code_generator",
    description="ABE requirement analysis and code generation planning.",
    runnable=coding_agent,
)




