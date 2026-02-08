"""ZKP Coding Agent 工具辅助函数。
"""
import json

from crypto_agent_domain.zkp.workflows.code_generate.coding.prompts import (
    TASK_INSTRUCTION_PYTHON,
    TASK_INSTRUCTION_RUST,
    SEARCH_LOC_TASK_INSTRUCTION,
    OUTPUT_FORMAT_LOC,
    PR_TEMPLATE,
    FAKE_USER_MSG_FOR_LOC,
)


def get_task_instruction(
    instance: dict,
    task: str = "auto_search",
    include_pr: bool = False,
    include_hint: bool = False,
) -> str | None:
    """根据任务类型生成 ZKP 任务指令。

    Args:
        instance: 包含 instance_id, problem_statement 等信息的字典。
        task: 任务类型，'auto_search' 或 'simple_localize'。
        include_pr: 是否包含问题描述模板。
        include_hint: 是否包含提示信息。

    Returns:
        格式化的任务指令字符串，如果任务类型无效则返回 None。
    """
    output_format = None
    instruction = ""

    if task.strip() == "auto_search":
        # ZKP 特定：根据语言选择对应的提示词
        package_name = instance["instance_id"].split("_")[0]
        language = instance.get("language", "python").lower()  # 默认为 python
        
        if language == "rust":
            # 使用 replace 而非 format，避免 Rust 代码中的花括号被误解析
            task_description = TASK_INSTRUCTION_RUST.replace("{package_name}", package_name)
        else:  # python
            task_description = TASK_INSTRUCTION_PYTHON.replace("{package_name}", package_name)
    elif task.strip() == "simple_localize":
        task_description = SEARCH_LOC_TASK_INSTRUCTION
        output_format = OUTPUT_FORMAT_LOC
    else:
        return None

    instruction += task_description

    if include_pr:
        problem_statement = instance["problem_statement"]
        lines = problem_statement.strip().split("\n")
        instruction += PR_TEMPLATE.format(
            title=lines[0] if lines else "",
            description="\n".join(lines[1:]).strip() if len(lines) > 1 else "",
        )

    if output_format:
        instruction += output_format

    if include_hint:
        instruction += (
            "IMPORTANT: You should ONLY interact with the environment provided to you AND NEVER ASK FOR HUMAN HELP.\n"
            "Don't include any lambda functions!\n"
            "You should NOT modify any files!\n"
        )

    return instruction


def convert_to_json(obj):
    """将对象转换为 JSON 格式。"""
    if isinstance(obj, list):
        res_obj = []
        for o in obj:
            try:
                json_o = json.loads(o.model_dump_json())
            except Exception:
                json_o = o
            res_obj.append(json_o)
        return res_obj
    else:
        try:
            return json.loads(obj.model_dump_json())
        except Exception:
            print(f"{type(obj)} cannot be converted to json directly.")
            return None
