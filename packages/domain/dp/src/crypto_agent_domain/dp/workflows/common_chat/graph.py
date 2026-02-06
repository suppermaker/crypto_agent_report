"""Common Chat Workflow - 差分隐私领域知识问答工作流

这个工作流专注于回答用户关于差分隐私领域的知识问题，包括：
- 差分隐私的基础概念和理论
- 隐私保护机制和算法
- 应用场景和最佳实践
- 开源工具和库的使用
"""

from deepagents import CompiledSubAgent
from langchain.agents import create_agent

from crypto_agent_core.tools.files import return_sandbox_file
from crypto_agent_domain.dp.utils.middleware import build_chat_middlewares
from crypto_agent_domain.dp.workflows.common_chat.prompts import prompt_common
from crypto_agent_domain.dp.workflows.common_chat.tools import recall

from crypto_agent_infra.llm.completion.qwen import qwen3_max

# from langgraph.checkpoint.memory import InMemorySaver
# from langgraph.prebuilt import create_react_agent, ToolNode

# import pathlib
# import sys
# sys.path.append(str(pathlib.Path(__file__).parent))

# from crypto_agent.agents.dp_agent.coding.tools import skip_tool, finish, \
#     sync_run_python_interpreter,printcode
# from crypto_agent.toolkits.code_search import explore_tree_structure, search_code_snippets, get_entity_contents

# ========== 当前使用的工作流实现 ==========
def build_common_chat_graph(backend=None):
    tools = [recall]
    if backend is not None:
        tools.append(return_sandbox_file(backend))
    return create_agent(
        model=qwen3_max,
        tools=tools,
        system_prompt=prompt_common,
        middleware=build_chat_middlewares(backend),
    ).with_config(tags=["internal::progress"])


def build_common_chat(backend=None):
    return CompiledSubAgent(
        name="common_chat",
        description="差分隐私领域专家助手，专注于回答DP相关理论和知识问题",
        runnable=build_common_chat_graph(backend=backend),
    )


common_chat_graph = build_common_chat_graph()
common_chat = build_common_chat()


# checkpointer = InMemorySaver()
# chating_agent = create_react_agent(
#         model=qwen3_max,
#         tools=ToolNode([recall]),
#         checkpointer=checkpointer,
#         prompt=prompt_common
#     )
