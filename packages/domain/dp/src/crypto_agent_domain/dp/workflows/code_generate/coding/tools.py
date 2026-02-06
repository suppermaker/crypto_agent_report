import asyncio
import json
import re
from collections import defaultdict
from copy import deepcopy
from typing import List, Any, Annotated, Coroutine

from langchain_core.tools import tool
from langgraph.prebuilt import InjectedState


from crypto_agent_domain.dp.workflows.code_generate.coding.prompts import DP_RULE, CEGIS_PROMPT


@tool
def printcode(codesnippets: str):
    """
    Print the code snippets that contained in the usermessage.

    Args:
        codesnippets (str): the code snippets that contained in the text
    Returns:
        "code has been printed"
    """
    print("用户代码:\n"+"######################################\n" +
          codesnippets+"\n#######################\n")

    return "code has been printed"

@tool
def get_cegis_prompt() -> str:
    """
    获取用于 CEGIS 差分隐私代码合成的完整提示词。

    使用方式（由编码 Agent 遵循）：
    1. 当使用CEGIS方法时，首先调用本工具一次，读取返回的长提示词；
    2. 严格按照提示词中的规则（例如 LENGTH 设置、Holes 自适应、N 约束、Numba 装饰器等）生成完整的 CEGIS Python 代码；
    3. **必须**使用 `run_cegis_interpreter` 工具在沙箱中执行这段 CEGIS 代码，等待优化结果；
    4. 从输出中提取 Proof/Holes 等优化参数，再生成不含 CEGIS 逻辑的最终差分隐私算法代码。

    如果底层 CEGIS 提示词加载失败，本工具会返回空字符串，此时编码 Agent 应当自动退回到普通 DP 代码生成流程。
    """
    return CEGIS_PROMPT+"""

═══════════════════════════════════════════════════════════════════════════════

**再次强调执行流程：**

思考并输出 CEGIS 代码 → **必须调用 run_cegis_interpreter** → 读取结果 → 生成最终代码 → 解释说明 → 调用 finish


**正确的操作：**
✅ 输出CEGIS 代码后立即调用 run_cegis_interpreter(code="生成的代码")
✅ 等待执行结果并分析输出
✅ 基于结果生成最终代码
✅ 最后调用 finish 结束任务


"""

@tool
def finish():
    """
    Finish the interaction when the task is complete OR if the assistant cannot proceed further with the task.
    """
    return "Task completed. No further action required."


@tool
def skip_tool():
    """
    This is a placeholder tool that does nothing.
    It MUST be used if no tool is needed before finish.
    """
    return (
        'Verify if the found locations contain all the necessary information to address the task, and check for any relevant references in other parts of the codebase that may not have appeared in the search results. '
        'If not, continue searching for additional locations related to the task.\n'
        # 'Verify that you have carefully analyzed the impact of the found locations on the repository, especially their dependencies. '
        'If you think you can solved the task based on the information currently obtained, please send your final answer to user through message and then call `finish` to finish.\n'
        'IMPORTANT: YOU SHOULD NEVER ASK FOR HUMAN HELP.\n'
    )


# async def run_python_interpreter(code_snippets: List[str], ports: List[int] = [5010, 5011, 5012]) -> list[Any]:
#     response = await _sync_post_requests(code_snippets, ports)
#     print("[解释器] 代码执行结果:", response)
#     if len(response) == 0:
#         return ["There is no code implementation in the recent context. Please call the interpreter after providing the code."]
#     # if len(response)==1:
#     # return ["Please provide the implementation code for differential privacy"]
#     # 移除了这个限制条件，允许执行单个代码片段
#     return [response, DP_RULE]

# def has_errors(response: list) -> bool:
#     return any(r['error'] is not None for r in response)


# def response_to_str(response: list) -> str:
#     output_lines = ['\n## [解释器] 代码执行报告\n']
#     for idx, item in enumerate(response):
#         stack_trace = item.get('stack_trace')
#         error = item.get('error')
#         output = item.get('output', '')
#         if error:
#             output_lines.append(f"## ❌ Error {idx}\n```diff\n- {error}\n{stack_trace}\n```")
#         if output:
#             output_lines.append(f"## ✅ Output {idx}\n```\n{output}\n```")

#     markdown_content = '\n\n'.join(output_lines)
#     return markdown_content


async def _sync_post_requests(code_snippets: List[str], ports: List[int]) -> List[Any]:
    async with aiohttp.ClientSession() as session:
        tasks = []
        for i, code in enumerate(code_snippets):
            url = f'http://localhost:{ports[i]}/exec'
            # url = f'http://10.147.20.102:{ports[i]}/exec'
            tasks.append(session.post(url, data=code))

        responses = await asyncio.gather(*tasks)
        return [await r.json() for r in responses]


# @tool("run_python_interpreter", parse_docstring=True)
# def sync_run_python_interpreter(state: Annotated[dict, InjectedState], ports: List[int] = [5010, 5011, 5012]):
#     """
#     Executes complete Python file codes in a sandboxed environment and returns the results or error information.
#     This tool can run complete Python programs and provide output, including successful execution results or detailed error traces.
#     要使用这个工具，确保你当前输出的回答中**已经**包含多个用```python ```包裹的代码块，且不要包含不需要执行的多余代码块。对于多个代码块，此工具只需调用一次。


#     **Output Format:**
#     Each Python program execution returns a JSON response with the following structure:
#     ```json
#     {
#         "output": "Standard output content from the program",
#         "error": "Error message if execution failed, empty string if successful",
#         "stack_trace": "Complete stack trace if error occurred, empty string if successful"
#     }
#     ```

#     Args:
#         ports (List[int]): List of ports for the interpreter servers, default is [5010, 5011, 5012].
#     """
#     def code_block_extraction(answer: str) -> List[str]:
#         return re.findall(r"```python\n(.*?)\n```", answer, re.DOTALL)
#     codes = code_block_extraction(state["messages"][-1].content)

#     # 使用 nest_asyncio 允许在已有事件循环中运行异步代码
#     nest_asyncio.apply()

#     # 获取或创建事件循环
#     try:
#         loop = asyncio.get_event_loop()
#     except RuntimeError:
#         loop = asyncio.new_event_loop()
#         asyncio.set_event_loop(loop)

#     return loop.run_until_complete(run_python_interpreter(codes, ports))

def create_run_python_interpreter(backend):
    """
    工厂函数：创建一个绑定了 DaytonaBackend 的 run_python_interpreter 工具。
    
    Args:
        backend: DaytonaBackend 实例，用于在沙箱中执行代码
    
    Returns:
        绑定了 backend 的 run_python_interpreter 工具
    """
    
    @tool
    def run_python_interpreter(state: Annotated[dict, InjectedState]) -> str:
        """
        在 Daytona 沙箱中执行 Agent 生成的 CEGIS Python 代码。
        
        **返回值格式：**
        工具返回一个格式化的字符串，包含：
        - 执行状态（成功/失败）
        - 标准输出（stdout）
        - 返回码（exit_code）
        
        
        **执行结果处理：**
        - 如果执行成功，从 stdout 中提取 Proof/Holes 等优化参数
        - 如果执行失败，检查输出中的错误信息并修复代码
        - 只有当 CEGIS 循环收敛（failures=0）且隐私成本不超过 ε 时，才能进入下一步生成最终代码
        """

        # 从最后一条assistant消息里抽取CEGIS代码块
        m = re.findall(r"```python\n(.*?)\n```", state["messages"][-1].content, re.DOTALL)
        code = m[-1] if m else ""
        
        if not code:
            return str({
                "status": "error",
                "error": "No Python code block found in the last message."
            })

        # 将代码写入临时文件并在沙箱中执行
        import tempfile
        import os
        
        # 创建临时 Python 脚本路径
        script_path = "/tmp/cegis_script.py"
        
        # 【关键修复】兼容处理：如果 backend 是工厂函数（Callable），则实例化它。
        # 必须这样做，因为 agent.py 传入的是 init_sandbox_backend 函数而非实例。
        # 如果不加上这一步，会报 AttributeError: 'function' object has no attribute 'upload_files'
        sandbox = backend() if callable(backend) else backend

        # 使用 backend 上传代码文件到沙箱
        try:
            sandbox.upload_files([(script_path, code.encode("utf-8"))])
            
            # 在沙箱中执行 Python 脚本
            exec_result = sandbox.execute(f"python {script_path}")
            
            if exec_result.exit_code == 0:
                result = {
                    "status": "ok",
                    "stdout": exec_result.output,
                    "exit_code": exec_result.exit_code
                }
            else:
                result = {
                    "status": "error",
                    "output": exec_result.output,
                    "exit_code": exec_result.exit_code
                }
        except Exception as e:
            result = {
                "status": "error",
                "error": str(e)
            }
        
        return str(result)
    
    return run_python_interpreter
