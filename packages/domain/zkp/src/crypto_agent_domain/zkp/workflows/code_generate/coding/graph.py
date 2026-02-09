"""ZKP Coding Agent Graph。
支持：
- Rust: arkworks (Groth16, KZG, curves)
- Python: pysnark (@snark 装饰器)
"""
from typing import Any, Dict, List, Union

from langchain.agents import create_agent
from langchain_core.messages import RemoveMessage, ToolMessage, SystemMessage, HumanMessage
from langgraph.graph.message import REMOVE_ALL_MESSAGES

from crypto_agent_domain.zkp.workflows.code_generate.coding.tools import (
    skip_tool,
    finish,
    run_code,  # 统一代码执行接口（自动检测语言）
    reset_agent_state,     # 状态重置工具
)
from crypto_agent_domain.zkp.workflows.code_generate.coding.prompts import (
    SANDBOX_NOTE,
)
from crypto_agent_capabilities.code_search import (
    explore_tree_structure,
    search_code_snippets,
    get_entity_contents,
)
from crypto_agent_infra.llm.completion.qwen import qwen3_max


# 消息裁剪 Hook（备用，当前未启用）
MAX_MESSAGES_TO_KEEP = 15
TOOL_NAME_TO_CHECK = "run_python_interpreter"


def pre_model_hook_conditional_trim(state: Dict[str, Any]) -> Dict[str, Union[List[Any], Any]]:
    """
    有条件的消息裁剪 hook。
    只有当上一步是特定工具 (TOOL_NAME_TO_CHECK) 的输出时，才执行裁剪。
    同时，它仍保留第一条消息。
    
    注意：langchain.agents.create_agent 目前不支持 pre_model_hook 参数。
    此函数保留供未来使用或通过其他方式调用。
    """
    messages = state.get("messages", [])
    if not messages:
        return {}

    should_trim = False

    # 检查倒数第二条消息（Agent 的 Tool Call）
    if len(messages) >= 3:
        agent_action_message = messages[-2]
        if hasattr(agent_action_message, "tool_calls") and agent_action_message.tool_calls:
            for call in agent_action_message.tool_calls:
                if call["name"] == TOOL_NAME_TO_CHECK:
                    should_trim = True
                    break

    if not should_trim:
        return {}

    print(f"\n--- [Hook] Trimming after {TOOL_NAME_TO_CHECK} ---")

    fixed_message = messages[0]
    history_to_trim = messages[1:]

    remaining_slots = MAX_MESSAGES_TO_KEEP - 1

    if len(history_to_trim) > remaining_slots:
        if not isinstance(history_to_trim[-remaining_slots], ToolMessage):
            trimmed_history = history_to_trim[-remaining_slots:]
        else:
            trimmed_history = history_to_trim[-(remaining_slots - 1):]
    else:
        trimmed_history = history_to_trim

    trimmed_messages = [fixed_message] + trimmed_history

    print(f"--- [Hook] Original: {len(messages)}. Trimmed to {len(trimmed_messages)}. ---")

    return {"messages": [RemoveMessage(id=REMOVE_ALL_MESSAGES), *trimmed_messages]}


# LangGraph API 自动管理持久化，不要手动传入 InMemorySaver
coding_agent = create_agent(
    model=qwen3_max,
    tools=[
        # 代码搜索工具（来自 code_search capability）
        explore_tree_structure,
        search_code_snippets,
        get_entity_contents,   # 获取实体/文件完整内容
        # 流程控制工具
        skip_tool,
        finish,
        reset_agent_state,     # 状态重置
        # 代码执行工具（ZKP 支持 Python 和 Rust，自动检测语言）
        run_code,
    ],
    # 注意：create_agent 不支持 pre_model_hook，强制搜索逻辑移至 transfer_to_coding_agent
    # LangGraph API 自动处理 checkpointing，不需要手动指定
    system_prompt=f"""You are a helpful assistant that can interact with a computer to solve Zero-Knowledge Proof (ZKP) tasks.

<IMPORTANT>
* If user provides a path, you should NOT assume it's relative to the current working directory. Instead, you should explore the file system to find the file before working on it.
* You are specialized in ZKP implementations using:
  - **Rust**: Arkworks (ark-groth16, ark-relations, ark-r1cs-std)
  - **Python**: pysnark (@snark decorator for circuit definition)
* Always verify your code compiles/runs correctly before finishing.
* For Rust/Arkworks code, always search for test files first - they contain the best usage examples.
* For Python/pysnark code, search for @snark decorated functions as examples.
* Copy `use` statements (Rust) or `import` blocks (Python) exactly from search results - do not guess paths!
</IMPORTANT>

<LANGUAGE_DETECTION>
Automatically detect language from user request:
- **Rust keywords**: arkworks, ark-, groth16, r1cs, "用 Rust", "Rust 实现"
- **Python keywords**: pysnark, @snark, PrivVal, "用 Python", "Python 实现"
</LANGUAGE_DETECTION>

<CRITICAL_TOOL_OUTPUT_READING>
* When reading code search tool outputs, **ALWAYS read from the BEGINNING of the output**, not just the end!
* Tool outputs contain numbered lines (e.g., \"  1 | mod byte_mt_tests {{\") - focus on the EARLY line numbers (1-50) for `use`/`import` statements.
* The import statements are ALWAYS at the BEGINNING of the file (lines 1-30). Copy them EXACTLY.
* Do NOT skip the beginning of tool outputs - they contain CRITICAL import information!
</CRITICAL_TOOL_OUTPUT_READING>

=== 沙箱环境 ===
{SANDBOX_NOTE}
""",
)
