import os
from typing import Literal

from langchain_litellm import ChatLiteLLM

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.prebuilt import create_react_agent, ToolNode
from langgraph.types import Command

from agent.coding.tools import explore_tree_structure, search_code_snippets, get_entity_contents, skip_tool, finish, \
    sync_run_python_interpreter

checkpointer = InMemorySaver()
coding_agent = create_react_agent(
        model=ChatLiteLLM(
            model="openai/qwen3-coder-plus",
            api_base='https://dashscope.aliyuncs.com/compatible-mode/v1',
            api_key=os.getenv("QWEN_API_KEY"),
            streaming=False,
            temperature=0.7,
            top_p=0.8,
            top_k=20
        ),
        tools=ToolNode([explore_tree_structure,search_code_snippets,get_entity_contents, skip_tool, finish, sync_run_python_interpreter]),
        checkpointer=checkpointer,
        prompt="""You are a helpful assistant that can interact with a computer to solve tasks.
<IMPORTANT>
* If user provides a path, you should NOT assume it's relative to the current working directory. Instead, you should explore the file system to find the file before working on it.
</IMPORTANT>
"""
    )

def get_coding_agent(state) -> Command[Literal["coding_agent"]]:
    return coding_agent.invoke(state)

# def init(
#         state: MessagesState,
#         config: RunnableConfig,
# ):
#     """Initialize state with identical setup to original interactive_query"""
#     INDEX_PATH = os.environ.get("INDEX_PATH")
#     repo_name = config.get("configurable", {}).get("repo_name", "NssMPClib")
#     os.environ['GRAPH_INDEX_DIR'] = f'{INDEX_PATH}/{repo_name}/graph_index_v2.3'
#     os.environ['BM25_INDEX_DIR'] = f'{INDEX_PATH}/{repo_name}/BM25_index'
#
#     custom_instance = {
#         'instance_id': repo_name,
#         'repo': repo_name,
#         'base_commit': 'main',
#         'problem_statement': state["messages"][-1].content,
#         'patch': ''
#     }
#
#     logger.info(f"正在初始化仓库上下文: {repo_name}")
#     set_current_issue(instance_data=custom_instance)
#
#     messages=[
#             {
#                 "role": "system",
#                 "content": get_task_instruction(custom_instance, include_pr=True, include_hint=True),
#             }
#         ]
#
#     state["messages"] = state["messages"][:-1]  # Remove the last message
#     return {
#         "messages":messages,
#     }

# def my_parse_tool_call(
#     raw_tool_call: dict[str, Any],
#     *,
#     partial: bool = False,
#     strict: bool = False,
#     return_id: bool = True,
# ) -> Optional[dict[str, Any]]:
#     """Parse a single tool call.
#
#     Args:
#         raw_tool_call: The raw tool call to parse.
#         partial: Whether to parse partial JSON. Default is False.
#         strict: Whether to allow non-JSON-compliant strings.
#             Default is False.
#         return_id: Whether to return the tool call id. Default is True.
#
#     Returns:
#         The parsed tool call.
#
#     Raises:
#         OutputParserException: If the tool call is not valid JSON.
#     """
#     if "function" not in raw_tool_call:
#         return None
#     if partial:
#         try:
#             function_args = parse_partial_json(
#                 raw_tool_call["function"]["arguments"], strict=strict
#             )
#         except (JSONDecodeError, TypeError):  # None args raise TypeError
#             return None
#     else:
#         try:
#             function_args = json.loads(
#                 raw_tool_call["function"]["arguments"], strict=strict
#             )
#         except JSONDecodeError as e:
#             msg = (
#                 f"Function {raw_tool_call['function']['name']} arguments:\n\n"
#                 f"{raw_tool_call['function']['arguments']}\n\nare not valid JSON. "
#                 f"Received JSONDecodeError {e}"
#             )
#             raise OutputParserException(msg) from e
#     parsed = {
#         "name": raw_tool_call["function"]["name"] or "",
#         "args": function_args or {},
#     }
#     if return_id:
#         parsed["id"] = raw_tool_call.get("id")
#         parsed = create_tool_call(**parsed)  # type: ignore[assignment,arg-type]
#     return parsed
# import langchain_core.output_parsers.openai_tools as openai_tools_module
# openai_tools_module.parse_tool_call=my_parse_tool_call

# def custom_tool_parser(raw_tool_calls: list[dict]) -> tuple[list[ToolCall], list[InvalidToolCall]]:
#     tool_calls = []
#     invalid_tool_calls = []

#     for raw_tool_call in raw_tool_calls:
#         if "function" not in raw_tool_call:
#             continue
#         function_name = raw_tool_call["function"]["name"]
#         try:
#             function_args = json.loads(raw_tool_call["function"]["arguments"])
#             parsed = tool_call(
#                 name=function_name or "",
#                 args=function_args or {},
#                 id=raw_tool_call.get("id"),
#             )
#             tool_calls.append(parsed)
#         except json.JSONDecodeError:
#             # 在这里添加您的修复逻辑
#             corrected_args = fix_json_arguments(raw_tool_call["function"]["arguments"])
#             if corrected_args is not None:
#                 parsed = tool_call(
#                     name=function_name,
#                     args=corrected_args,
#                     id=raw_tool_call.get("id"),
#                 )
#                 tool_calls.append(parsed)
#             else:
#                 invalid_tool_calls.append(
#                     invalid_tool_call(
#                         name=function_name,
#                         args=raw_tool_call["function"]["arguments"],
#                         id=raw_tool_call.get("id"),
#                         error=None,
#                     )
#                 )
#     return tool_calls, invalid_tool_calls

# import langchain_core.messages.ai as ai_module
# ai_module.default_tool_parser = custom_tool_parser
# import langchain_core.messages.tool as tool_module
# tool_module.default_tool_parser = custom_tool_parser
# print(f"AI module parser: {ai_module.default_tool_parser}")
# print(f"Tool module parser: {tool_module.default_tool_parser}")

# JsonOutputToolsParser(strict=False)