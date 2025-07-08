import logging
import logging.handlers
from typing import List
from copy import deepcopy

from util.runtime.execute_ipython import execute_ipython
from util.actions.action_parser import ResponseParser
from util.actions.action import ActionType
from MPCAgent.prompts import general_prompt

from MPCAgent.prompts.pipelines import (
    auto_search_prompt as auto_search,
    simple_localize_pipeline as simple_loc
)

from util.utils import *

import litellm
from litellm import Message as LiteLLMMessage

from util.runtime.fn_call_converter import (
    convert_fncall_messages_to_non_fncall_messages,
    convert_non_fncall_messages_to_fncall_messages,
    STOP_WORDS as NON_FNCALL_STOP_WORDS
)

# litellm.set_verbose=True
# os.environ['LITELLM_LOG'] = 'DEBUG

def get_task_instruction(instance: dict, task: str = 'auto_search', include_pr=False, include_hint=False):
    output_format = None
    instruction = ""

    # for auto-search pipeline
    if task.strip() == 'auto_search':
        task_description = auto_search.TASK_INSTRUECTION.format(
            package_name=instance['instance_id'].split('_')[0]
        )

    elif task.strip() == 'simple_localize':
        task_description = simple_loc.SEARCH_LOC_TASK_INSTRUCTION
        output_format = simple_loc.OUTPUT_FORMAT_LOC

    else:
        return None

    instruction += task_description

    if include_pr:
        problem_statement = instance['problem_statement']
        instruction += general_prompt.PR_TEMPLATE.format(
            title=problem_statement.strip().split('\n')[0],
            description='\n'.join(problem_statement.strip().split('\n')[1:]).strip()
        )

    if output_format:
        instruction += output_format

    if include_hint:
        instruction += (
            'IMPORTANT: You should ONLY interact with the environment provided to you AND NEVER ASK FOR HUMAN HELP.\n'
            'Don\'t include any lambda functions!\n'
            'You should NOT modify any files!\n'
        )

    # NOTE: You can actually set slightly different instruction for different task
    # instruction += AGENT_CLS_TO_INST_SUFFIX
    return instruction


def auto_search_process(result_queue,
                        model_name, messages, fake_user_msg,
                        tools=None,
                        traj_data=None,
                        temp=1.0,
                        max_iteration_num=20,
                        use_function_calling=True):
    # if tools and ('hosted_vllm' in model_name or 'qwen' in model_name.lower()
    #         #             #   or model_name=='azure/gpt-4o'
    #         #             #   or model_name == 'litellm_proxy/o3-mini-2025-01-31'
    # ):
    #     use_function_calling = False

    # for LLM which do not support function calling
    if not use_function_calling:
        # 转换message
        messages = convert_fncall_messages_to_non_fncall_messages(messages, tools,
                                                                  add_in_context_learning_example=False)

    # code_history = []
    parser = ResponseParser()
    if not traj_data:
        traj_msgs = messages.copy()
        prompt_tokens = 0
        completion_tokens = 0
    else:
        # continue from last traj
        traj_msgs = traj_data['messages']
        prompt_tokens = traj_data['usage']['prompt_tokens']
        completion_tokens = traj_data['usage']['completion_tokens']

    cur_interation_num = 0
    last_message = None
    finish = False
    while not finish:
        import time
        time.sleep(30)
        cur_interation_num += 1
        if cur_interation_num == max_iteration_num:
            messages.append({
                'role': 'user',
                'content': 'The Maximum number of interation has been reached, please generate your final output with required format and use <finish></finish> to exit.'
            })
            traj_msgs.append({
                'role': 'user',
                'content': 'The Maximum number of interation has been reached, please generate your final output with required format and use <finish></finish> to exit.'
            })

        try:
            # new conversation
            # if tools and ('hosted_vllm' in model_name or 'qwen' in model_name.lower()):
            #     messages = convert_fncall_messages_to_non_fncall_messages(messages, tools,
            #                                                               add_in_context_learning_example=False)
            #     response = litellm.completion(
            #         model=model_name,
            #         temperature=temp, top_p=0.8, repetition_penalty=1.05,
            #         messages=messages,
            #         stop=NON_FNCALL_STOP_WORDS
            #     )
            if tools:
                response = litellm.completion(
                    model=model_name,
                    tools=tools,
                    messages=messages,
                    temperature=temp,
                    # stop=['</execute_ipython>'], #</finish>',
                )
            else:
                response = litellm.completion(
                    model=model_name,
                    messages=messages,
                    temperature=temp,
                    stop=['</execute_ipython>'],  # </finish>',
                )
        except litellm.BadRequestError as e:
            # If there's an error, send the error info back to the parent process
            result_queue.put({'error': str(e), 'type': 'BadRequestError'})
            return

        if last_message and response.choices[0].message.content == last_message:
            messages.append({
                "role": "user",
                "content": "OBSERVATION:\n" + "Don't repeat your response.\n" + fake_user_msg,
            })
            traj_msgs.append({
                "role": "user",
                "content": "OBSERVATION:\n" + "Don't repeat your response.\n" + fake_user_msg,
            })
            continue

        raw_response = deepcopy(response)
        # logging.info('response.choices[0].message')
        # if tools and ('hosted_vllm' in model_name or 'qwen' in model_name.lower()
        #               # or 'deepseek' in model_name
        # ):
        #     try:
        #         non_fncall_response_message = response.choices[0].message
        #         fn_call_messages_with_response = (
        #             convert_non_fncall_messages_to_fncall_messages(
        #                 [non_fncall_response_message], tools  # messages +
        #             )
        #         )
        #         fn_call_response_message = fn_call_messages_with_response[-1]
        #         if not isinstance(fn_call_response_message, LiteLLMMessage):
        #             fn_call_response_message = LiteLLMMessage(
        #                 **fn_call_response_message
        #             )
        #         response.choices[0].message = fn_call_response_message
        #     except:
        #         logging.info('convert none fncall messages failed.')
        #         continue

        last_message = response.choices[0].message.content
        print(response.choices[0].message)
        messages.append(convert_to_json(raw_response.choices[0].message))
        traj_msgs.append(convert_to_json(raw_response.choices[0].message))
        prompt_tokens += response.usage.prompt_tokens
        completion_tokens += response.usage.completion_tokens

        actions = parser.parse(response)
        if not isinstance(actions, List):
            actions = [actions]
        for action in actions:
            logging.debug(action.action_type)
            if action.action_type == ActionType.FINISH:
                final_output = action.thought
                logging.info('=' * 15)
                logging.info("\nFinal Response:=\n" + final_output)
                finish = True  # break
            elif action.action_type == ActionType.MESSAGE:
                logging.debug("thought:\n" + action.content)
                # check if enough
                messages.append({"role": "user", "content": fake_user_msg})
                traj_msgs.append({"role": "user", "content": fake_user_msg})
                # continue
            elif action.action_type == ActionType.RUN_IPYTHON:
                ipython_code = action.code.strip('`')
                logging.info(f"Executing code:\n```\n{ipython_code}\n```")
                function_response = execute_ipython(ipython_code)
                try:
                    function_response = eval(function_response)
                except SyntaxError:
                    function_response = function_response
                if not isinstance(function_response, str):
                    function_response = str(function_response)

                logging.info("OBSERVATION:\n" + function_response)
                if not tools:
                    messages.append({
                        "role": "user",
                        "content": "OBSERVATION:\n" + function_response,
                    })
                    traj_msgs.append({
                        "role": "user",
                        "content": "OBSERVATION:\n" + function_response,
                    })
                else:
                    messages.append({
                        "role": "tool",
                        "tool_call_id": action.tool_call_id,
                        "name": action.function_name,
                        "content": "OBSERVATION:\n" + function_response,
                    })
                    traj_msgs.append({
                        "role": "tool",
                        "tool_call_id": action.tool_call_id,
                        "name": action.function_name,
                        "content": "OBSERVATION:\n" + function_response,
                    })
            else:
                logging.warning('Error Action!')
                # return

    # save traj
    traj_data = {
        'messages': traj_msgs,
        'tools': tools,
        'usage': {
            'prompt_tokens': prompt_tokens,
            'completion_tokens': completion_tokens
        }
    }
    # return final_output, messages, traj_data
    result_queue.put((final_output, messages, traj_data))
