import os
import re
import requests
from typing import List, Any, Annotated, Dict
import aiohttp
import nest_asyncio
from langchain_core.tools import tool
from langgraph.prebuilt import InjectedState
from agents.he_agent.coding.prompts import HOMOMORPHIC_ENCRYPTION_RULE

# Piston API配置
PISTON_API_URL = "http://localhost:2000/api/v2/execute"


@tool
def finish(successful_code: str = None):
    """
    Finish the interaction when the task is complete OR if the assistant cannot proceed further with the task.

    Args:
        successful_code: Optional. The code that has been successfully validated.
    """
    if successful_code:
        # 检查代码复杂度是否足够
        complexity_check = check_code_complexity(successful_code)
        if not complexity_check["passed"]:
            return f"代码复杂度不足，可能为了通过验证而减少了实现内容。请确保算法完整实现：\n{complexity_check['details']}"

        return f"任务完成。以下是已验证的代码：\n\n{successful_code}"
    else:
        return "任务完成。无需进一步操作。"


@tool
def skip_tool():
    """
    This is a placeholder tool that does nothing.
    It MUST be used if no tool is needed before finish.
    """
    return (
        'Verify if the found locations contain all the necessary information to address the task, and check for any relevant references in other parts of the codebase that may not have appeared in the search results. '
        'If not, continue searching for additional locations related to the task.\n'
        'If you think you can solved the task based on the information currently obtained, please send your final answer to user through message and then call `finish` to finish.\n'
        'IMPORTANT: YOU SHOULD NEVER ASK FOR HUMAN HELP.\n'
    )


def check_code_complexity(code: str) -> Dict[str, Any]:
    """
    检查代码复杂度，防止为了通过验证而减少实现内容

    Args:
        code: 要检查的代码

    Returns:
        包含通过状态和详细信息的字典
    """
    # 基本指标
    line_count = code.count('\n') + 1
    char_count = len(code)

    # 同态加密特定指标
    has_key_generation = "generate" in code.lower() and "key" in code.lower()
    has_encryption = any(word in code.lower() for word in ["encrypt", "ciphertext"])
    has_decryption = any(word in code.lower() for word in ["decrypt", "plaintext"])
    has_homomorphic_ops = any(word in code.lower() for word in ["add", "multiply", "homomorphic"])
    has_verification = any(word in code.lower() for word in ["test", "verify", "check"])

    # 计算复杂度分数
    complexity_score = 0
    if line_count > 30:
        complexity_score += 1
    if char_count > 1000:
        complexity_score += 1
    if has_key_generation:
        complexity_score += 1
    if has_encryption:
        complexity_score += 1
    if has_decryption:
        complexity_score += 1
    if has_homomorphic_ops:
        complexity_score += 1
    if has_verification:
        complexity_score += 1

    # 检查是否通过
    passed = complexity_score >= 5  # 至少满足5个条件

    return {
        "passed": passed,
        "details": {
            "line_count": line_count,
            "char_count": char_count,
            "has_key_generation": has_key_generation,
            "has_encryption": has_encryption,
            "has_decryption": has_decryption,
            "has_homomorphic_ops": has_homomorphic_ops,
            "has_verification": has_verification,
            "complexity_score": complexity_score,
            "minimum_required": 5
        }
    }


@tool("run_python_interpreter", parse_docstring=True)
def sync_run_python_interpreter(state: Annotated[dict, InjectedState]):
    """Executes complete Python file codes using Piston sandbox and returns the results or error information.

    This tool can run complete Python programs and provide output, including successful execution results
    or detailed error traces. To use this tool, ensure your response contains multiple code blocks wrapped
    in ```python ``` and does not contain unnecessary code blocks. For multiple code blocks, this tool
    only needs to be called once.

    The tool sends code to the Piston sandbox execution environment for security testing.

    Args:
        state: The state containing the messages with Python code.

    Returns:
        A string containing execution results and action instructions.
    """

    def code_block_extraction(answer: str) -> List[str]:
        return re.findall(r"```python\n(.*?)\n```", answer, re.DOTALL)

    # 添加检查：确保消息中有代码块
    messages = state.get("messages", [])
    if not messages:
        return "No messages found in state."

    last_message = messages[-1]
    codes = code_block_extraction(last_message.content)

    if not codes:
        return "没有找到Python代码块。请先生成代码，然后调用 'run_python_interpreter' 工具进行验证。"

    # 检查代码复杂度
    for i, code in enumerate(codes):
        complexity_check = check_code_complexity(code)
        if not complexity_check["passed"]:
            return f"代码块 {i + 1} 复杂度不足，可能为了通过验证而减少了实现内容。请确保算法完整实现：\n{complexity_check['details']}"

    results = []
    for i, code in enumerate(codes):
        # 构造Piston API请求
        payload = {
            "language": "python",
            "version": "3.12.0",
            "files": [
                {
                    "content": code
                }
            ],
            "stdin": "",
            "args": [],
            "compile_timeout": 6000,
            "run_timeout": 6000,
            "compile_memory_limit": -1,
            "run_memory_limit": -1
        }

        try:
            # 发送请求到Piston API
            response = requests.post(PISTON_API_URL, json=payload, timeout=30)
            result = response.json()

            # 分析执行结果
            execution_result = analyze_execution_result(result, i + 1, code)
            results.append(execution_result)

        except requests.exceptions.ConnectionError:
            results.append({
                "code_block": i + 1,
                "status": "piston_unavailable",
                "error": "无法连接到Piston服务，请确保Piston正在运行",
                "suggestion": "运行: docker-compose up -d api"
            })
        except requests.exceptions.Timeout:
            results.append({
                "code_block": i + 1,
                "status": "timeout",
                "error": "Piston请求超时",
                "suggestion": "检查网络连接或增加超时时间"
            })
        except Exception as e:
            results.append({
                "code_block": i + 1,
                "status": "error",
                "error": f"执行请求失败: {str(e)}"
            })

    # 检查所有代码块的执行状态
    all_success = True
    for res in results:
        status = res.get('status', 'unknown')
        if status not in ['success', 'success_with_warnings']:
            all_success = False
            break

    # 构建返回消息
    if all_success:
        # 提取成功的代码
        successful_code = "\n\n".join([f"代码块 {i + 1}:\n```python\n{code}\n```" for i, code in enumerate(codes)])

        # 检查算法原理验证结果
        principle_verification_passed = all(
            res.get('principle_verification_passed', False)
            for res in results
            if 'principle_verification_passed' in res
        )

        if principle_verification_passed:
            message = f"所有代码块执行成功且通过算法原理验证！以下是已验证的代码：\n\n{successful_code}\n\n执行结果详情:\n{results}\n\n请调用 'finish' 工具来结束任务。"
        else:
            message = f"代码执行成功但算法原理验证未通过！请检查以下问题：\n\n{results}\n\n需要修复算法实现问题，确保包含完整的密钥生成、加密解密和同态操作验证，然后重新验证。\n\n{HOMOMORPHIC_ENCRYPTION_RULE}"
    else:
        # 构建详细的错误报告
        detailed_report = []
        for res in results:
            if res.get('status') not in ['success', 'success_with_warnings']:
                detailed_report.append(format_error_details(res))

        message = f"""代码执行失败。详细错误分析：

{chr(10).join(detailed_report)}

**调试建议：**
1. 检查算法复杂度，避免无限循环
2. 优化内存使用，避免大数据结构
3. 减少不必要的输出信息
4. 分步验证代码逻辑

{HOMOMORPHIC_ENCRYPTION_RULE}"""

    return message


def analyze_execution_result(result, code_block_index, code_content):
    """分析Piston执行结果 - 增强版本"""
    analysis = {
        "code_block": code_block_index,
        "code_length": len(code_content),
        "line_count": code_content.count('\n') + 1,
        "status": "unknown",
        "detailed_error": ""  # 新增详细错误信息字段
    }

    # 检查编译阶段
    if "compile" in result:
        compile_result = result["compile"]
        compile_analysis = analyze_stage_result(compile_result, "compile")
        analysis["compile"] = compile_analysis

        # 如果编译失败，整个执行就失败了
        if compile_result.get("code", 0) != 0:
            analysis["status"] = "compile_failed"
            analysis["message"] = "编译阶段失败"
            analysis["detailed_error"] = f"编译错误: {compile_result.get('stderr', '')}"
            return analysis

    if "run" in result:
        run_result = result["run"]
        stdout = run_result.get("stdout", "")
        stderr = run_result.get("stderr", "")
        exit_code = run_result.get("code", -1)
        cpu_time = run_result.get("cpu_time", 0)
        wall_time = run_result.get("wall_time", 0)
        status = run_result.get("status")
        signal = run_result.get("signal")
        message = run_result.get("message", "")

        analysis.update({
            "exit_code": exit_code,
            "stdout": stdout,
            "stderr": stderr,
            "cpu_time_ms": cpu_time,
            "wall_time_ms": wall_time,
            "memory_used": run_result.get("memory", 0),
            "piston_status": status,
            "signal": signal,
            "piston_message": message
        })

        # 详细的超时和错误分析
        error_analysis = analyze_detailed_errors(status, signal, message, cpu_time, wall_time)
        analysis.update(error_analysis)
        analysis["detailed_error"] = generate_detailed_error_message(error_analysis)

        # 判断执行状态
        if exit_code == 0 and status is None:
            if stderr:
                analysis["status"] = "success_with_warnings"
                analysis["message"] = "执行成功但有警告信息"
            else:
                analysis["status"] = "success"
                analysis["message"] = "执行成功"

            # 检查同态加密特定模式
            homomorphic_analysis = analyze_homomorphic_encryption_specific(stdout, stderr, code_content)
            analysis.update(homomorphic_analysis)

        else:
            analysis["status"] = "failed"
            analysis["message"] = f"执行失败 - {analysis['detailed_error']}"

    elif "message" in result:
        analysis.update({
            "status": "api_error",
            "error": result["message"],
            "message": "Piston API返回错误",
            "detailed_error": f"API错误: {result['message']}"
        })
    else:
        analysis.update({
            "status": "invalid_response",
            "error": "无效的Piston响应格式",
            "message": "无法解析执行结果",
            "detailed_error": "Piston返回了无法解析的响应格式"
        })

    return analysis


def analyze_stage_result(stage_result, stage_name):
    """分析单个阶段（编译或运行）的结果"""
    analysis = {}

    status = stage_result.get("status")
    signal = stage_result.get("signal")
    message = stage_result.get("message", "")

    # 详细的错误分析
    error_info = analyze_detailed_errors(status, signal, message,
                                         stage_result.get("cpu_time", 0),
                                         stage_result.get("wall_time", 0))

    analysis.update({
        f"{stage_name}_status": status,
        f"{stage_name}_signal": signal,
        f"{stage_name}_message": message,
        f"{stage_name}_error_analysis": error_info
    })

    return analysis


def analyze_detailed_errors(status, signal, message, cpu_time, wall_time):
    """详细分析错误类型"""
    analysis = {
        "error_type": "unknown",
        "timeout_type": None,
        "resource_issue": None,
        "suggested_fix": ""
    }

    # 超时分析
    if status == "TO":
        if cpu_time > 0:
            analysis["error_type"] = "cpu_timeout"
            analysis["timeout_type"] = "CPU时间超限"
            analysis["suggested_fix"] = f"代码使用了 {cpu_time}ms CPU时间，建议优化算法复杂度或减少计算量"
        else:
            analysis["error_type"] = "wall_timeout"
            analysis["timeout_type"] = "执行时间超限"
            analysis["suggested_fix"] = f"代码运行了 {wall_time}ms，建议检查是否有无限循环或优化执行效率"

    # 内存问题
    elif status == "ML":
        analysis["error_type"] = "memory_limit"
        analysis["resource_issue"] = "内存使用超限"
        analysis["suggested_fix"] = "代码使用内存过多，建议优化数据结构或减少内存分配"

    # 输出长度限制
    elif status == "OL":
        analysis["error_type"] = "output_limit"
        analysis["resource_issue"] = "输出内容过长"
        analysis["suggested_fix"] = "标准输出内容超过限制，建议减少打印信息或分批输出"

    # 信号终止
    elif status == "SG" and signal:
        signal_map = {
            "SIGKILL": "进程被强制终止（可能由于资源超限）",
            "SIGSEGV": "段错误（内存访问违规）",
            "SIGFPE": "浮点异常",
            "SIGILL": "非法指令"
        }
        analysis["error_type"] = "signal_terminated"
        analysis["signal_description"] = signal_map.get(signal, f"信号 {signal}")
        analysis["suggested_fix"] = f"进程被信号 {signal} 终止，建议检查内存管理和算法逻辑"

    # 运行时错误
    elif status == "RE":
        analysis["error_type"] = "runtime_error"
        analysis["suggested_fix"] = "代码运行时出现错误，请检查Python语法和逻辑错误"

    # 内部错误
    elif status == "XX":
        analysis["error_type"] = "internal_error"
        analysis["suggested_fix"] = "Piston内部错误，请稍后重试"

    return analysis


def generate_detailed_error_message(error_analysis):
    """生成详细的错误提示信息"""
    error_type = error_analysis.get("error_type", "unknown")

    messages = {
        "cpu_timeout": f"❌ CPU时间超限：{error_analysis.get('suggested_fix', '')}",
        "wall_timeout": f"⏰ 执行时间超限：{error_analysis.get('suggested_fix', '')}",
        "memory_limit": f"💾 内存使用超限：{error_analysis.get('suggested_fix', '')}",
        "output_limit": f"📄 输出内容过长：{error_analysis.get('suggested_fix', '')}",
        "signal_terminated": f"🚨 进程信号终止：{error_analysis.get('signal_description', '')} - {error_analysis.get('suggested_fix', '')}",
        "runtime_error": f"🐍 运行时错误：{error_analysis.get('suggested_fix', '')}",
        "compile_timeout": f"🔨 编译超时：{error_analysis.get('suggested_fix', '')}",
        "internal_error": f"⚙️ 内部错误：{error_analysis.get('suggested_fix', '')}",
        "unknown": "❓ 未知错误，请检查代码逻辑"
    }

    return messages.get(error_type, messages["unknown"])


def format_error_details(error_result):
    """格式化错误详情"""
    code_block = error_result.get("code_block", "?")
    status = error_result.get("status", "unknown")
    detailed_error = error_result.get("detailed_error", "无详细错误信息")
    stdout_preview = error_result.get("stdout", "")[:200] + "..." if len(
        error_result.get("stdout", "")) > 200 else error_result.get("stdout", "")
    stderr_preview = error_result.get("stderr", "")[:200] + "..." if len(
        error_result.get("stderr", "")) > 200 else error_result.get("stderr", "")

    return f"""
📁 代码块 {code_block}:
🔄 状态: {status}
❌ 错误: {detailed_error}
📊 输出预览: {stdout_preview}
⚠️  错误输出: {stderr_preview}
"""


def analyze_homomorphic_encryption_specific(stdout, stderr, code_content):
    """专门分析同态加密算法相关的执行结果，专注于算法原理验证"""
    analysis = {}
    combined_output = stdout + "\n" + stderr
    combined_lower = combined_output.lower()

    # 简化的算法原理验证
    principle_checks = {
        "has_key_generation": any(keyword in combined_lower for keyword in ["key", "generate", "public", "private"]),
        "has_encryption": any(keyword in combined_lower for keyword in ["encrypt", "ciphertext"]),
        "has_decryption": any(keyword in combined_lower for keyword in ["decrypt", "plaintext"]),
        "has_homomorphic_operations": any(keyword in combined_lower for keyword in ["add", "multiply", "homomorphic"]),
        "has_verification": any(
            keyword in combined_lower for keyword in ["test", "verify", "check", "success", "passed"]),
    }

    # 算法特定检查
    algorithm_specific = {
        "paillier": any(keyword in combined_lower for keyword in ["paillier", "additive"]),
        "tfhe": any(keyword in combined_lower for keyword in ["tfhe", "boolean", "gate"]),
        "ckks": any(keyword in combined_lower for keyword in ["ckks", "approximate", "noise"])
    }

    # 确定主要算法
    detected_algorithm = None
    for algo, detected in algorithm_specific.items():
        if detected:
            detected_algorithm = algo
            break

    # 原理验证通过标准：至少包含密钥生成、加密、解密和验证
    principle_passed = (
            principle_checks["has_key_generation"] and
            principle_checks["has_encryption"] and
            principle_checks["has_decryption"] and
            principle_checks["has_verification"]
    )

    analysis.update({
        "principle_checks": principle_checks,
        "detected_algorithm": detected_algorithm,
        "principle_verification_passed": principle_passed,
        "message": f"算法原理验证: {'通过' if principle_passed else '未通过'}"
    })

    return analysis


@tool("validate_homomorphic_encryption_with_piston")
def validate_homomorphic_encryption_with_piston(state: Annotated[dict, InjectedState]):
    """专门使用Piston沙箱验证同态加密代码的正确性。

    Args:
        state: The state containing the messages with Python code.

    Returns:
        A list containing validation results.
    """
    # 重用主要的执行函数
    return sync_run_python_interpreter(state)