from crypto_agent_infra.llm.completion.qwen import qwen3_coder_plus
from crypto_agent_capabilities.code_search import explore_tree_structure, search_code_snippets, get_entity_contents
from crypto_agent_domain.dp.workflows.code_generate.coding.tools import skip_tool, finish, \
    printcode, get_cegis_prompt, run_python_interpreter
import os
from dotenv import load_dotenv

from langchain.agents import create_agent
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.prebuilt import ToolNode

import pathlib
import sys
sys.path.append(str(pathlib.Path(__file__).parent))


load_dotenv(override=True)
checkpointer = InMemorySaver()
coding_agent = create_agent(
    model=qwen3_coder_plus,
    # tools=[explore_tree_structure, search_code_snippets, get_entity_contents,
    #        skip_tool, finish, printcode, get_cegis_prompt, run_cegis_interpreter],
    tools=[explore_tree_structure, search_code_snippets, get_entity_contents,
            skip_tool, finish, printcode ],
    checkpointer=checkpointer,
    system_prompt="""You are a helpful assistant that can interact with a computer to solve tasks.
    <IMPORTANT>
    * If user provides a path, you should NOT assume it's relative to the current working directory. Instead, you should explore the file system to find the file before working on it.
    * 回答尽可能详细,在用户没有明确规定使用某个语言的情况下,请使用简体中文进行回答
    </IMPORTANT>
    """
    )
