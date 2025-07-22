import os


from langchain_core.messages import BaseMessage
from langchain_core.messages.utils import convert_to_openai_messages
from langchain_core.runnables import RunnableConfig
from langgraph.graph import StateGraph, END, MessagesState
from langgraph.graph.state import CompiledStateGraph

from agent.coding.utils.utils import get_task_instruction, convert_to_json
from agent.schema import ConfigSchema
from plugins.location_tools.repo_ops.repo_ops import set_current_issue
from util.runtime import function_calling
import logging
from typing import Dict, List, Optional, Any, Literal, TypedDict, final

import litellm

from util.runtime.execute_ipython import execute_ipython
from util.actions.action_parser import ResponseParser
from util.actions.action import ActionType
from util.prompts.pipelines import auto_search_prompt as auto_search

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.handlers.RotatingFileHandler('agent.log', maxBytes=10*1024*1024, backupCount=5)
    ]
)
logger = logging.getLogger(__name__)



class AgentState(MessagesState):
    tools: Optional[List[Dict[str, Any]]]
    final_output: Optional[str]
    prompt_tokens: int
    completion_tokens: int
    iteration: int
    last_response: Optional[Any]
    error: Optional[str]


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
                "role": "user",
                "content": get_task_instruction(custom_instance, include_pr=True, include_hint=True),
            }
        ]

    tools = function_calling.get_tools(
    codeact_enable_search_keyword=True,
    codeact_enable_search_entity=True,
    codeact_enable_tree_structure_traverser=True,
    simple_desc=False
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
            'role': 'user',
            'content': 'The Maximum number of interation has been reached, please generate your final output with required format and use <finish></finish> to exit.'
        })
    try:
        params = {
            "model": config["configurable"]["model_name"],
            "messages": [convert_to_openai_messages(msg) if isinstance(msg,BaseMessage) else msg for msg in state["messages"]],
            "temperature": config["configurable"]["temperature"],
        }

        if state["tools"]:
            params["tools"] = state["tools"]

        response = litellm.completion(**params)
        assistant_message = convert_to_json(response.choices[0].message)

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
                    "role": "assistant",
                    "content": action.thought
                }]
                logger.info('=' * 15)
                logger.info(f"\n最终输出:\n{state['final_output']}")
                return {
                    "messages": tool_message,
                    "final_output": action.thought,
                }
            elif action.action_type == ActionType.MESSAGE:
                logger.debug(f"思考内容:\n{action.content}")
                tool_message=[{
                    "role": "user",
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
                    state["messages"].append({"role": "user", "content": error_content})
        return {
            "messages": tool_message,
        }
    except Exception as e:
        error_msg = f"动作解析错误: {str(e)}"
        logger.exception(error_msg)
        state["error"] = error_msg
        state["messages"].append({"role": "user", "content": error_msg})
    return state


def create_workflow(
    model_name: str,
    repo_name: str,
    temperature: float=1.0,
    max_iterations: int=20
) -> CompiledStateGraph[Any, Any, Any]:
    workflow = StateGraph(AgentState, config_schema=ConfigSchema,input_schema=MessagesState,output_schema=AgentState)
    workflow.add_node("init", initialize_agent_state)
    workflow.add_node("agent", model_node)
    workflow.add_node("tools", action_parser_node)
    workflow.set_entry_point("init")
    workflow.add_edge("init", "agent")
    workflow.add_edge("agent", "tools")

    def should_continue(state: AgentState) -> Literal["tools", "end"]:
        if state.get("error"):
            state["final_output"] = f"任务因错误终止: {state['error']}"
            return "end"
        if state.get("final_output"):
            return "end"
        if state["iteration"] >= max_iterations:
            state["final_output"] = "达到最大迭代次数，任务终止"
            return "end"
        return "tools"

    workflow.add_conditional_edges(
        "tools",
        should_continue,
        {
            "tools": "agent",
            "end": END,
        }
    )

    config=RunnableConfig(configurable={
        "model_name": model_name,
        "repo_name": repo_name,
        "temperature": temperature,
        "max_iterations": max_iterations,
    })

    graph = workflow.compile()
    return graph.with_config(config)

MODEL_NAME = "openai/qwen-max-latest"
REPO_NAME = "NssMPClib"
litellm.api_base = 'https://dashscope.aliyuncs.com/compatible-mode/v1'
litellm.api_key = 'sk-a628de6cb26f4fc08f173b87702c9009'

coding_agent = create_workflow(MODEL_NAME, REPO_NAME)
