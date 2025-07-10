import os

from langgraph.graph import StateGraph, END
from langgraph.graph.state import CompiledStateGraph
from agent.utils.utils import get_task_instruction, convert_to_json
from plugins.location_tools.repo_ops.repo_ops import set_current_issue
from util.runtime import function_calling
import logging
from typing import Dict, List, Optional, Any, Literal, TypedDict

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

class AgentState(TypedDict):
    messages: List[Dict[str, Any]]
    iteration: int
    final_output: Optional[str]
    prompt_tokens: int
    completion_tokens: int
    repo_name: str
    model_name: str
    max_iterations: int
    tools: Optional[List[Dict[str, Any]]]
    last_response: Optional[Any]
    error: Optional[str]
    temperature: float

def initialize_agent_state(
        repo_name: str,
        query: str,
        model_name: str = 'azure/gpt-4o',
        max_iterations: int = 20,
        temperature: float = 1.0
) -> AgentState:
    """Initialize state with identical setup to original interactive_query"""
    script_dir = os.path.dirname(os.path.abspath(__file__))
    os.environ['GRAPH_INDEX_DIR'] = os.path.join(script_dir, f'../index_instance/{repo_name}/graph_index_v2.3')
    os.environ['BM25_INDEX_DIR'] = os.path.join(script_dir, f'../index_instance/{repo_name}/BM25_index')

    custom_instance = {
        'instance_id': repo_name,
        'repo': repo_name,
        'base_commit': 'main',
        'problem_statement': query,
        'patch': ''
    }

    logger.info(f"正在初始化仓库上下文: {repo_name}")
    set_current_issue(instance_data=custom_instance)

    tools = function_calling.get_tools(
        codeact_enable_search_keyword=True,
        codeact_enable_search_entity=True,
        codeact_enable_tree_structure_traverser=True,
        simple_desc=False
    )

    return AgentState(
        messages=[
            {
                "role": "system",
                "content": function_calling.SYSTEM_PROMPT
            },
            {
                "role": "user",
                "content": get_task_instruction(custom_instance, include_pr=True, include_hint=True),
            }
        ],
        iteration=0,
        final_output=None,
        prompt_tokens=0,
        completion_tokens=0,
        repo_name=repo_name,
        model_name=model_name,
        max_iterations=max_iterations,
        tools=[dict(tool) for tool in tools],
        last_response=None,
        error=None,
        temperature=temperature
    )

def model_node(state: AgentState) -> AgentState:
    """Model node that replicates original auto_search_process logic"""
    if state.get("error"):
        return state

    state["iteration"] += 1

    if state["iteration"] == state["max_iterations"]:
        state["messages"].append({
            'role': 'user',
            'content': 'The Maximum number of interation has been reached, please generate your final output with required format and use <finish></finish> to exit.'
        })
    try:
        params = {
            "model": state["model_name"],
            "messages": state["messages"],
            "temperature": state["temperature"],
        }

        if state["tools"]:
            params["tools"] = state["tools"]

        response = litellm.completion(**params)
        state["last_response"] = response
        state["prompt_tokens"] += response.usage.prompt_tokens
        state["completion_tokens"] += response.usage.completion_tokens
        assistant_message = convert_to_json(response.choices[0].message)
        state["messages"].append(assistant_message)
        print(assistant_message)

    except litellm.BadRequestError as e:
        error_msg = f"API请求错误: {str(e)}"
        logger.error(error_msg)
        state["error"] = error_msg
        state["messages"].append({"role": "user", "content": f"API错误: {str(e)}"})
    except Exception as e:
        error_msg = f"未知错误: {str(e)}"
        logger.exception(error_msg)
        state["error"] = error_msg

    return state

def action_parser_node(state: AgentState) -> AgentState:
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
                state["final_output"] = action.thought
                logger.info('=' * 15)
                logger.info(f"\n最终输出:\n{state['final_output']}")
                return state
            elif action.action_type == ActionType.MESSAGE:
                logger.debug(f"思考内容:\n{action.content}")
                state["messages"].append({
                    "role": "user",
                    "content": auto_search.FAKE_USER_MSG_FOR_LOC
                })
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
                        state["messages"].append({
                            "role": "user",
                            "content": "OBSERVATION:\n" + function_response,
                        })
                    else:
                        state["messages"].append({
                            "role": "tool",
                            "tool_call_id": action.tool_call_id,
                            "name": action.function_name,
                            "content": "OBSERVATION:\n" + function_response,
                        })
                except Exception as e:
                    logger.error(f"代码执行错误: {str(e)}")
                    error_content = f"OBSERVATION:\n代码执行错误: {str(e)}"
                    state["messages"].append({"role": "user", "content": error_content})

    except Exception as e:
        error_msg = f"动作解析错误: {str(e)}"
        logger.exception(error_msg)
        state["error"] = error_msg
        state["messages"].append({"role": "user", "content": error_msg})
    return state


def create_workflow() -> CompiledStateGraph[Any, Any, Any]:
    workflow = StateGraph(AgentState)
    workflow.add_node("model", model_node)
    workflow.add_node("parse_actions", action_parser_node)
    workflow.set_entry_point("model")
    workflow.add_edge("model", "parse_actions")

    def should_continue(state: AgentState) -> Literal["parse_actions", "end"]:
        if state.get("error"):
            state["final_output"] = f"任务因错误终止: {state['error']}"
            return "end"
        if state.get("final_output"):
            return "end"
        if state["iteration"] >= state["max_iterations"]:
            state["final_output"] = "达到最大迭代次数，任务终止"
            return "end"
        return "parse_actions"

    workflow.add_conditional_edges(
        "parse_actions",
        should_continue,
        {
            "parse_actions": "model",
            "end": END,
        }
    )
    graph = workflow.compile()
    with open("mermaid_graph.png", "wb") as f:
        f.write(graph.get_graph().draw_mermaid_png())
    return graph

WORKFLOW = create_workflow()
