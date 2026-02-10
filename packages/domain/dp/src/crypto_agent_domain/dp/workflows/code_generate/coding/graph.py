import pathlib
import sys

from dotenv import load_dotenv
from langchain.agents import create_agent
from langgraph.checkpoint.memory import InMemorySaver

from crypto_agent_capabilities.code_search import (
    explore_tree_structure,
    get_entity_contents,
    search_code_snippets,
)
from crypto_agent_core.tools.files import return_sandbox_file
from crypto_agent_domain.dp.utils.middleware import build_coding_middlewares
from crypto_agent_domain.dp.workflows.code_generate.coding.tools import (
    finish,
    printcode,
    skip_tool,
    create_run_python_interpreter,
)
from crypto_agent_infra.llm.completion.qwen import qwen3_coder_plus

sys.path.append(str(pathlib.Path(__file__).parent))


load_dotenv(override=True)
checkpointer = InMemorySaver()


def build_coding_agent(backend=None):
    tools = [
        explore_tree_structure,
        search_code_snippets,
        get_entity_contents,
        skip_tool,
        finish,
        printcode,
    ]
    if backend is not None:
        tools.append(return_sandbox_file(backend))
        # 添加使用 backend 的 Python 解释器工具
        tools.append(create_run_python_interpreter(backend))
    return create_agent(
        model=qwen3_coder_plus,
        # tools=[explore_tree_structure, search_code_snippets, get_entity_contents,
        #        skip_tool, finish, printcode, get_cegis_prompt, run_cegis_interpreter],
        tools=tools,
        checkpointer=checkpointer,
        system_prompt="""You are a helpful assistant that can interact with a computer to solve tasks.
    <IMPORTANT>
    * If user provides a path, you should NOT assume it's relative to the current working directory. Instead, you should explore the file system to find the file before working on it.
    * 回答尽可能详细,在用户没有明确规定使用某个语言的情况下,请使用简体中文进行回答
    </IMPORTANT>
    """,
        middleware=build_coding_middlewares(backend),
    ).with_config(tags=["internal::progress"])


coding_agent = build_coding_agent()
