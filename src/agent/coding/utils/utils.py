import json
import logging

from util.prompts.pipelines import auto_search_prompt as auto_search, simple_localize_pipeline as simple_loc
from util.prompts import general_prompt

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.handlers.RotatingFileHandler('agent.log', maxBytes=10*1024*1024, backupCount=5)
    ]
)
logger = logging.getLogger(__name__)

def get_task_instruction(instance: dict, task: str = 'auto_search', include_pr=False, include_hint=False):
    """Identical implementation to original"""
    output_format = None
    instruction = ""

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

    return instruction


def convert_to_json(obj):
    if isinstance(obj, list):
        res_obj = []
        for o in obj:
            try:
                json_o = json.loads(o.model_dump_json())
            except:
                json_o = o
            res_obj.append(json_o)
        return res_obj
    else:
        try:
            return json.loads(obj.model_dump_json())
        except:
            print(f'{type(obj)} cannot be converted to json directly.')
            return None

