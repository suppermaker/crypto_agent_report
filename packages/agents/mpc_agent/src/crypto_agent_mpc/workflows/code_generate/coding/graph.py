from typing import Any, Dict, List, Union

from langchain.agents import create_agent
from langchain_core.messages import RemoveMessage, ToolMessage
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph.message import REMOVE_ALL_MESSAGES

from crypto_agent_mpc.workflows.code_generate.coding.tools import skip_tool, finish, \
    sync_run_python_interpreter
from crypto_agent_core.capabilities.code_search import explore_tree_structure, search_code_snippets, get_entity_contents
from crypto_agent_core.infra.llm.completion.qwen import qwen3_max


# os.environ["HTTPS_PROXY"] = "http://127.0.0.1:7897"
# os.environ["HTTP_PROXY"] = "http://127.0.0.1:7897"

def pre_model_hook_conditional_trim(state: Dict[str, Any]) -> Dict[str, Union[List[Any], Any]]:
    """
    有条件的消息裁剪 hook。
    只有当上一步是特定工具 (TOOL_NAME_TO_CHECK) 的输出时，才执行裁剪。
    同时，它仍保留第一条消息。
    """
    messages = state.get("messages", [])
    if not messages:
        # 如果没有消息，不需要裁剪，返回空字典
        return {}

    # --- 条件检查：判断上一步是否是目标工具的输出 ---

    # 检查最新一条消息（列表末尾）

    # 触发裁剪的条件：
    # 1. 消息类型是 ToolMessage (工具输出)
    # 2. 消息的 name 属性（或 source name）与目标工具名称匹配

    # 注意：在 LangChain/LangGraph 中，ToolMessage 通常没有 'name' 属性，但它回复的是一个 Tool Call。
    # 检查更可靠的方式是看倒数第二条消息（Agent 的 Action）是否调用了该工具。
    # **然而，在 pre_model_hook 执行时，最新的消息是工具执行的结果 (ToolMessage)，
    # 我们可以通过其 content 或上下文判断。最简单且最常用于 Agent 流的检查是：**

    should_trim = False

    # 检查倒数第二条消息（Agent 的 Tool Call）
    # 在 pre_model_hook 执行时，messages 列表的顺序通常是:
    # ... [历史] ... -> [AIMessage (Tool Call)] -> [ToolMessage (Observation)]
    if len(messages) >= 3:
        # 倒数第二条消息是 LLM 的输出 (AIMessage)，里面可能包含 tool_calls
        agent_action_message = messages[-2]

        # 检查 AIMessage 中是否有 tool_calls 且调用了目标工具
        if hasattr(agent_action_message, 'tool_calls') and agent_action_message.tool_calls:
            for call in agent_action_message.tool_calls:
                if call['name'] == TOOL_NAME_TO_CHECK:
                    should_trim = True
                    break

    if not should_trim:
        # 如果不满足条件，则不执行裁剪，直接返回空字典，状态不变
        print("\n--- [Pre-Model Hook] Condition NOT met. Skipping trimming. ---")
        return {}

    # --- 如果条件满足，执行裁剪逻辑 ---
    print(f"\n--- [Pre-Model Hook] Condition MET (Tool: {TOOL_NAME_TO_CHECK}). Executing trimming. ---")

    fixed_message = messages[0]
    history_to_trim = messages[1:]

    # 剩余可用的位置 = 总限制 - 1 (已被固定消息占据)
    remaining_slots = MAX_MESSAGES_TO_KEEP - 1

    if len(history_to_trim) > remaining_slots:
        if not isinstance(history_to_trim[-remaining_slots], ToolMessage):
            trimmed_history = history_to_trim[-remaining_slots:]
        else:
            trimmed_history = history_to_trim[-(remaining_slots - 1):]
    else:
        trimmed_history = history_to_trim

    trimmed_messages = [fixed_message] + trimmed_history

    print(f"--- [Pre-Model Hook] Original: {len(messages)}. Trimmed to {len(trimmed_messages)}. ---")

    # 返回状态更新字典，覆盖 messages 键
    # return {"llm_input_messages": trimmed_messages}
    return {"messages": [RemoveMessage(id=REMOVE_ALL_MESSAGES), *trimmed_messages]}


checkpointer = InMemorySaver()
coding_agent = create_agent(
    model=qwen3_max,
    tools=
    [
        explore_tree_structure,
        search_code_snippets,
        get_entity_contents,
        skip_tool,
        finish,
        sync_run_python_interpreter,
    ]
    ,
    checkpointer=checkpointer,
    # pre_model_hook=pre_model_hook_conditional_trim,
    system_prompt="""You are a helpful assistant that can interact with a computer to solve tasks.
<IMPORTANT>
* If user provides a path, you should NOT assume it's relative to the current working directory. Instead, you should explore the file system to find the file before working on it.
</IMPORTANT>
""",
)

MAX_MESSAGES_TO_KEEP = 15
TOOL_NAME_TO_CHECK = "run_python_interpreter"
