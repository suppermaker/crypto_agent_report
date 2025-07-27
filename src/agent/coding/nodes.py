import json
import os
from typing import List

import litellm
from langchain_core.messages import convert_to_openai_messages, BaseMessage

from langchain_core.runnables import RunnableConfig
from langgraph.graph import MessagesState
from litellm.utils import convert_to_dict

from agent.coding.states import AgentState
from agent.coding.utils.utils import get_task_instruction
from agent.coding.utils.utils import logger
from plugins.location_tools.repo_ops.repo_ops import set_current_issue
from util.actions.action import ActionType
from util.actions.action_parser import ResponseParser
from util.prompts.pipelines import auto_search_prompt as auto_search
from util.runtime import function_calling
from util.runtime.execute_ipython import execute_ipython


def initialize_agent_state(
        state: MessagesState,
        config: RunnableConfig,
):
    """Initialize state with identical setup to original interactive_query"""
    INDEX_PATH = os.environ.get("INDEX_PATH")
    repo_name = config.get("configurable", {}).get("repo_name")
    os.environ['GRAPH_INDEX_DIR'] = f'{INDEX_PATH}/{repo_name}/graph_index_v2.3'
    os.environ['BM25_INDEX_DIR'] = f'{INDEX_PATH}/{repo_name}/BM25_index'

    custom_instance = {
        'instance_id': repo_name,
        'repo': repo_name,
        'base_commit': 'main',
        'problem_statement': state["messages"][-1].content,
        'patch': ''
    }

    logger.info(f"正在初始化仓库上下文: {repo_name}")
    set_current_issue(instance_data=custom_instance)

    messages=[
            {
                "role": "system",
                "content": function_calling.SYSTEM_PROMPT
            },
            {
                "role": "system",
                "content": get_task_instruction(custom_instance, include_pr=True, include_hint=True),
            }
        ]

    tools = function_calling.get_tools(
    codeact_enable_search_keyword=True,
    codeact_enable_search_entity=True,
    codeact_enable_tree_structure_traverser=True,
    simple_desc=False,
    codeact_enable_interpreter=True
    )
    state["messages"] = state["messages"][:-1]  # Remove the last message
    return {
        "messages":messages,
        "tools":[dict(tool) for tool in tools],
        "iteration":0,
        "final_output":None,
        "prompt_tokens":0,
        "completion_tokens":0,
        'last_response':None,
        "error":None,
    }


def model_node(state: AgentState, config: RunnableConfig):
    """Model node that replicates original auto_search_process logic"""
    if state.get("error"):
        return state


    if state["iteration"] == config["configurable"]["max_iterations"]:
        state["messages"].append({
            'role': 'system',
            'content': 'The Maximum number of interation has been reached, please generate your final output with required format and use <finish></finish> to exit.'
        })
    try:
        params = {
            "model": config["configurable"]["coding_model_name"],
            "messages": [convert_to_openai_messages(msg) if isinstance(msg,BaseMessage) else msg for msg in state["messages"]],
            "temperature": config["configurable"]["temperature"],
        }

        if state["tools"]:
            params["tools"] = state["tools"]

        response = litellm.completion(**params)

        if response.choices[0].message.tool_calls:
            for tool_call in response.choices[0].message.tool_calls:
                if isinstance(tool_call.function.arguments,str):
                    tool_call.function.arguments=json.loads(tool_call.function.arguments.replace("'", '"'), strict=False)
        assistant_message = convert_to_dict(response.choices[0].message)

        print(assistant_message)
        return {
            "messages": [assistant_message],
            "iteration": state["iteration"] + 1,
            "last_response":response,
            "prompt_tokens": state["prompt_tokens"]+ response.usage.prompt_tokens,
            "completion_tokens": state["completion_tokens"]+ response.usage.completion_tokens,
        }

    except Exception as e:
        error_msg = f"未知错误: {str(e)}"
        logger.exception(error_msg)
        state["error"] = error_msg
        return state


def action_parser_node(state: AgentState, config: RunnableConfig):
    """Action parser that replicates original processing logic"""
    if state.get("error"):
        return state

    parser = ResponseParser()
    response = state["last_response"]

    try:
        actions = parser.parse(response)
        if not isinstance(actions, List):
            actions = [actions]
        for action in actions:
            logger.debug(f"检测到动作类型: {action.action_type}")
            if action.action_type == ActionType.FINISH:
                tool_message = [{
                    "role": "tool",
                    "tool_call_id": action.tool_call_id,
                    "name": action.function_name,
                    "content": action.thought
                }]
                logger.info('=' * 15)
                logger.info(f"\n最终输出:\n{state['final_output']}")
                return {
                    "messages": tool_message,
                    "content": action.thought,
                }
            elif action.action_type == ActionType.MESSAGE:
                logger.debug(f"思考内容:\n{action.content}")
                tool_message=[{
                    "role": "system",
                    "content": auto_search.FAKE_USER_MSG_FOR_LOC
                }]
            elif action.action_type == ActionType.RUN_IPYTHON:
                ipython_code = action.code.strip('`')
                logger.info(f"执行代码:\n```\n{ipython_code}\n```")

                try:
                    function_response = execute_ipython(ipython_code)
                    try:
                        function_response = eval(function_response)
                    except SyntaxError:
                        function_response = function_response
                    if not isinstance(function_response, str):
                        function_response = str(function_response)

                    logger.info("OBSERVATION:\n" + function_response)
                    if not state["tools"]:
                        tool_message=[{
                            "role": "tool",
                            "content": "OBSERVATION:\n" + function_response,
                        }]
                    else:
                        tool_message=[{
                            "role": "tool",
                            "tool_call_id": action.tool_call_id,
                            "name": action.function_name,
                            "content": "OBSERVATION:\n" + function_response,
                        }]
                except Exception as e:
                    logger.error(f"代码执行错误: {str(e)}")
                    error_content = f"OBSERVATION:\n代码执行错误: {str(e)}"
                    state["messages"].append({"role": "system", "content": error_content})
        return {
            "messages": tool_message,
        }
    except Exception as e:
        error_msg = f"动作解析错误: {str(e)}"
        logger.exception(error_msg)
        state["error"] = error_msg
        state["messages"].append({"role": "system", "content": error_msg})
    return state
