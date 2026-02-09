"""ZKP Coding Agent 工具集。

遵循 v3 架构，完整迁移 v2 ZkpAgent 的 tools.py。
支持 Rust 和 Python 双语言搜索与执行。

v3.2 更新：使用 Daytona SDK 直接执行，不再使用 HTTP 端点
- Rust 执行：通过 Daytona sandbox.process.exec() 执行
- Python 执行：通过 Daytona sandbox.process.exec() 执行
- 不再依赖 localhost:5010/5011 端口
"""
import os
import re
import tempfile
from typing import Annotated, Any, List, Optional

from langchain_core.tools import tool
from langgraph.prebuilt import InjectedState

from crypto_agent_domain.zkp.workflows.code_generate.coding.prompts import (
    ZKP_RULE,
    NEXT_STEP,
    ZKP_DEBUG_GUIDE,
)

# Daytona 双沙箱管理器（Rust + Python）
_daytona_rust_sandbox = None
_daytona_python_sandbox = None
_daytona_client = None


def _get_daytona_client():
    """获取或创建 Daytona 客户端（单例）。"""
    global _daytona_client
    
    if _daytona_client is not None:
        return _daytona_client
    
    from daytona import Daytona, DaytonaConfig
    
    config = DaytonaConfig(
        api_key=os.environ.get("DAYTONA_API_KEY"),
        api_url=os.environ.get("DAYTONA_API_URL", "http://127.0.0.1:3000/api"),
        target=os.environ.get("DAYTONA_TARGET"),
    )
    _daytona_client = Daytona(config)
    return _daytona_client


def _get_daytona_sandbox(language: str):
    """获取或创建指定语言的 Daytona 沙箱实例（延迟初始化）。
    
    Args:
        language: "rust" 或 "python"
    
    Returns:
        对应语言的 Daytona 沙箱实例
    """
    global _daytona_rust_sandbox, _daytona_python_sandbox
    
    # 检查是否已有对应沙箱
    if language == "rust" and _daytona_rust_sandbox is not None:
        return _daytona_rust_sandbox
    if language == "python" and _daytona_python_sandbox is not None:
        return _daytona_python_sandbox
    
    from pathlib import Path
    import time
    from daytona import DaytonaNotFoundError, CreateSandboxFromSnapshotParams
    
    daytona = _get_daytona_client()
    
    # 根据语言选择快照名称（需要在 Daytona 控制台预先创建）
    # 快照名称对应 .env 中的环境变量或使用默认值
    if language == "rust":
        snapshot_name = os.environ.get("ZKP_RUST_SANDBOX_SNAPSHOT", "zkp-rust")
        sandbox_id_suffix = "_rust"
    else:
        snapshot_name = os.environ.get("ZKP_PYTHON_SANDBOX_SNAPSHOT", "zkp-python")
        sandbox_id_suffix = "_python"
    
    # 检查是否有已存在的沙箱 ID
    sandbox_id_file = Path(__file__).resolve().parents[6] / "temp" / f"daytona_sandbox_id{sandbox_id_suffix}.txt"
    sandbox_id = os.environ.get(f"DAYTONA_SANDBOX_ID_{language.upper()}")
    if not sandbox_id and sandbox_id_file.exists():
        sandbox_id = sandbox_id_file.read_text(encoding="utf-8").strip() or None
    
    def _ensure_sandbox_ready(sandbox):
        """确保沙箱已启动并可执行命令。"""
        state = getattr(sandbox, "state", None)
        state_str = str(state).lower().replace("sandboxstate.", "") if state else ""
        
        if state_str in ("stopped", "archived", "stopping"):
            print(f"[Daytona] {language} 沙箱 {sandbox.id} 处于 {state} 状态，正在唤醒...")
            try:
                daytona.start(sandbox)
                time.sleep(5)
            except Exception as e:
                print(f"[Daytona] 启动沙箱时出错: {e}")
        
        # 等待沙箱就绪
        for attempt in range(30):
            try:
                refreshed = daytona.get(sandbox.id)
                raw_state = getattr(refreshed, "state", None)
                current_state = str(raw_state).lower().replace("sandboxstate.", "") if raw_state else ""
                
                if current_state == "started":
                    res = refreshed.process.exec("echo ready")
                    if res.exit_code == 0:
                        print(f"[Daytona] {language} 沙箱 {sandbox.id} 已就绪")
                        return refreshed
                elif current_state in ("stopped", "archived"):
                    daytona.start(refreshed)
                
                if attempt < 29:
                    print(f"[Daytona] 等待 {language} 沙箱就绪... ({attempt + 1}/30)")
                    time.sleep(2)
            except Exception as e:
                if attempt < 29:
                    time.sleep(2)
        
        raise RuntimeError(f"{language} 沙箱在 60 秒后仍未就绪")
    
    sandbox = None
    try:
        if sandbox_id:
            sandbox = daytona.get(sandbox_id)
        else:
            raise DaytonaNotFoundError("no sandbox id")
        sandbox = _ensure_sandbox_ready(sandbox)
    except DaytonaNotFoundError:
        print(f"[Daytona] 创建新 {language} 沙箱，快照: {snapshot_name}")
        sandbox = daytona.create(
            CreateSandboxFromSnapshotParams(snapshot=snapshot_name)
        )
        sandbox_id_file.parent.mkdir(parents=True, exist_ok=True)
        sandbox_id_file.write_text(sandbox.id, encoding="utf-8")
        sandbox = _ensure_sandbox_ready(sandbox)
    
    print(f"[Daytona] {language} 沙箱已连接: {sandbox.id}")
    
    # 保存到全局变量
    if language == "rust":
        _daytona_rust_sandbox = sandbox
    else:
        _daytona_python_sandbox = sandbox
    
    return sandbox


@tool
def finish():
    """
    Finish the interaction when the task is complete OR if the assistant cannot proceed further with the task.
    """
    return "The task is complete. Please provide the final answer to the user and end the conversation."


@tool
def skip_tool():
    """
    This is a placeholder tool that does nothing.
    It MUST be used if no tool is needed before finish.
    """
    return (
        "Verify if the found locations contain all the necessary information to address the task and check for any relevant references in other parts of the codebase that may not have appeared in the search results. "
        "If not, continue searching for additional locations related to the task."
        "If they do, start generating the code implementation. "
        "Call `run_python_interpreter` or `run_rust_interpreter` after providing the code. "
    )


# Python 代码执行（使用 Daytona SDK）
def _run_python_in_sandbox(code_snippets: List[str]) -> List[Any]:
    """通过 Daytona SDK 执行 Python 代码（使用 Python 沙箱）。"""
    if len(code_snippets) == 0:
        return ["There is no code implementation in the recent context. Please call the interpreter after providing the code."]
    
    sandbox = _get_daytona_sandbox("python")
    combined_code = "\n\n".join(code_snippets) if len(code_snippets) > 1 else code_snippets[0]
    
    try:
        # 将代码写入沙箱临时文件
        escaped_code = combined_code.replace("'", "'\\''")
        write_cmd = f"cat > /tmp/zkp_code.py << 'PYTHON_CODE_EOF'\n{combined_code}\nPYTHON_CODE_EOF"
        sandbox.process.exec(write_cmd, timeout=30)
        
        # 执行 Python 代码
        result = sandbox.process.exec("cd /tmp && python3 zkp_code.py 2>&1", timeout=300)
        
        output = result.result.strip() if result.result else ""
        error = "" if result.exit_code == 0 else output
        
        response = {
            "output": output if result.exit_code == 0 else "",
            "error": error,
            "stack_trace": error if result.exit_code != 0 else "",
            "exit_code": result.exit_code
        }
        print(f"[ZKP 解释器] Python 执行结果 (Daytona SDK): exit_code={result.exit_code}")
        return [response, NEXT_STEP]
        
    except Exception as e:
        error_msg = f"Python execution failed: {str(e)}"
        print(f"[ZKP 解释器] {error_msg}")
        return [{"error": error_msg, "output": "", "stack_trace": ""}, NEXT_STEP]


@tool("run_python_interpreter")
def sync_run_python_interpreter(
    state: Annotated[dict, InjectedState],
):
    """
    Executes complete Python file codes in a Daytona sandboxed environment and returns the results or error information.
    This tool can run complete Python programs and provide output, including successful execution results or detailed error traces.

    要使用这个工具，确保你当前输出的回答中**已经**包含用```python```包裹的代码块。

    **Sandbox**: Daytona zkp-python-sandbox (通过 SDK 直接执行)

    **Output Format:**
    Each Python program execution returns a JSON response with the following structure:
    ```json
    {
        "output": "Standard output content from the program",
        "error": "Error message if execution failed, empty string if successful",
        "stack_trace": "Complete stack trace if error occurred, empty string if successful"
    }
    ```
    """

    def code_block_extraction(answer: str) -> List[str]:
        return re.findall(r"```python\n(.*?)\n```", answer, re.DOTALL)

    codes = code_block_extraction(state["messages"][-1].content)
    return _run_python_in_sandbox(codes)


# Rust 代码执行（使用 Daytona SDK）
def _run_rust_in_sandbox(code: str) -> dict:
    """通过 Daytona SDK 执行 Rust 代码（使用 Rust 沙箱）。"""
    sandbox = _get_daytona_sandbox("rust")
    
    try:
        # 创建临时项目目录
        sandbox.process.exec("rm -rf /tmp/zkp_rust && mkdir -p /tmp/zkp_rust/src", timeout=30)
        
        # 写入 Cargo.toml（使用完整的 arkworks 依赖，与 daytona_images/zkp-rust/Cargo.toml 保持一致）
        cargo_toml = '''[package]
name = "zkp_temp"
version = "0.1.0"
edition = "2021"

[dependencies]
# ==================== 核心代数库 ====================
ark-std = { version = "0.4", default-features = false, features = ["std", "parallel"] }
ark-serialize = { version = "0.4", default-features = false, features = ["std", "derive"] }
ark-ff = { version = "0.4", default-features = false, features = ["std", "parallel"] }
ark-ec = { version = "0.4", default-features = false, features = ["std", "parallel"] }
ark-poly = { version = "0.4", default-features = false, features = ["std", "parallel"] }

# ==================== SNARK/R1CS 系统 ====================
ark-relations = { version = "0.4", default-features = false, features = ["std"] }
ark-snark = "0.4"
ark-groth16 = { version = "0.4", default-features = false, features = ["std", "parallel", "r1cs"] }
ark-r1cs-std = { version = "0.4", default-features = false, features = ["std", "parallel"] }

# ==================== 密码学原语 (完整 features) ====================
ark-crypto-primitives = { version = "0.4", default-features = false, features = [
    "std", "parallel", "r1cs",
    "crh", "sponge", "merkle_tree", "commitment", "signature", "snark", "prf", "encryption"
] }
ark-poly-commit = { version = "0.4", default-features = false, features = ["std", "parallel", "r1cs"] }

# ==================== Pairing-friendly 曲线 ====================
ark-bls12-381 = { version = "0.4", default-features = false, features = ["std", "curve"] }
ark-bn254 = { version = "0.4", default-features = false, features = ["std", "curve"] }
ark-bls12-377 = { version = "0.4", default-features = false, features = ["std", "curve", "r1cs"] }

# ==================== 嵌入曲线 (用于电路内签名验证) ====================
ark-ed-on-bls12-381 = { version = "0.4", default-features = false, features = ["std", "r1cs"] }
ark-ed-on-bls12-377 = { version = "0.4", default-features = false, features = ["std", "r1cs"] }
ark-ed-on-bn254 = { version = "0.4", default-features = false, features = ["std", "r1cs"] }

# ==================== 工具库 ====================
rand = "0.8"
sha2 = "0.10"
blake2 = "0.10"
hex = "0.4"
digest = "0.10"
'''
        write_cargo = f"cat > /tmp/zkp_rust/Cargo.toml << 'CARGO_EOF'\n{cargo_toml}\nCARGO_EOF"
        sandbox.process.exec(write_cargo, timeout=30)
        
        # 写入 Rust 代码
        write_code = f"cat > /tmp/zkp_rust/src/main.rs << 'RUST_CODE_EOF'\n{code}\nRUST_CODE_EOF"
        sandbox.process.exec(write_code, timeout=30)
        
        # 编译 Rust 代码
        print("[ZKP 解释器] 正在编译 Rust 代码...")
        compile_result = sandbox.process.exec(
            "cd /tmp/zkp_rust && cargo build --release 2>&1",
            timeout=300
        )
        
        if compile_result.exit_code != 0:
            error_output = compile_result.result.strip() if compile_result.result else "Unknown compilation error"
            print(f"[ZKP 解释器] Rust 编译失败: {error_output[:200]}")
            return {
                "output": "",
                "error": "Compilation failed",
                "stack_trace": error_output,
                "exit_code": compile_result.exit_code
            }
        
        # 运行编译后的程序
        print("[ZKP 解释器] 正在运行 Rust 程序...")
        run_result = sandbox.process.exec(
            "cd /tmp/zkp_rust && cargo run --release 2>&1",
            timeout=120
        )
        
        output = run_result.result.strip() if run_result.result else ""
        
        response = {
            "output": output if run_result.exit_code == 0 else "",
            "error": "" if run_result.exit_code == 0 else "Runtime error",
            "stack_trace": output if run_result.exit_code != 0 else "",
            "exit_code": run_result.exit_code
        }
        print(f"[ZKP 解释器] Rust 执行结果 (Daytona SDK): exit_code={run_result.exit_code}")
        return response
        
    except Exception as e:
        error_msg = f"Rust execution failed: {str(e)}"
        print(f"[ZKP 解释器] {error_msg}")
        return {"error": error_msg, "output": "", "stack_trace": ""}


@tool("run_rust_interpreter")
def sync_run_rust_interpreter(
    state: Annotated[dict, InjectedState],
):
    """
    Executes Rust code in a Daytona sandboxed environment and returns the results or error information.
    This tool is specifically designed for ZKP implementations using Arkworks and similar Rust libraries.

    要使用这个工具，确保你当前输出的回答中**已经**包含用```rust```包裹的代码块。

    **Sandbox**: Daytona zkp-rust-sandbox (通过 SDK 直接执行)
    **Arkworks Version**: 0.4.x (全部兼容，无冲突)

    **Output Format:**
    ```json
    {
        "output": "Compilation and execution output",
        "error": "Error message if failed, empty string if successful",
        "stack_trace": "Compiler error details if compilation failed"
    }
    ```

    **Supported Libraries in Sandbox:**
    - ark-groth16, ark-gm17, ark-relations, ark-snark, ark-r1cs-std
    - ark-crypto-primitives (merkle_tree, poseidon, signature, commitment)
    - ark-bls12-381, ark-bn254, ark-pallas, ark-vesta, ark-ed-on-bls12-377
    - ark-poly-commit, ark-linear-sumcheck
    - rand, sha2, hex, serde, serde_json
    """

    def code_block_extraction(answer: str) -> str:
        matches = re.findall(r"```rust\n(.*?)\n```", answer, re.DOTALL)
        return matches[-1] if matches else ""

    code = code_block_extraction(state["messages"][-1].content)

    if not code:
        return {
            "error": "No Rust code block found in the message.",
            "output": "",
            "stack_trace": "",
        }

    result = _run_rust_in_sandbox(code)
    return [result, ZKP_RULE, NEXT_STEP]


# 统一代码执行接口（自动检测语言）
def _detect_language_from_code(code: str) -> str:
    """根据代码内容自动检测编程语言。

    检测逻辑（与 tools.py 中的 _detect_language 保持一致）：
    - Rust 特征: fn, struct, impl, use xxx::, mod, pub, let mut
    - Python 特征: def, class, import, from x import, self.

    Args:
        code: 要分析的代码内容

    Returns:
        str: "rust" 或 "python"
    """
    rust_indicators = [
        r"\bfn\s+\w+",
        r"\bstruct\s+\w+",
        r"\bimpl\s+",
        r"\buse\s+\w+::",
        r"\bmod\s+\w+",
        r"\bpub\s+",
        r"\blet\s+mut\b",
        r"::<[^>]+>",
        r"\.unwrap\(\)",
        r"#\[",
    ]

    python_indicators = [
        r"\bdef\s+\w+\s*\(",
        r"\bclass\s+\w+[:\(]",
        r"\bimport\s+\w+",
        r"\bfrom\s+\w+\s+import",
        r"\bself\.",
        r"__init__",
    ]

    rust_score = sum(1 for p in rust_indicators if re.search(p, code))
    python_score = sum(1 for p in python_indicators if re.search(p, code))

    return "rust" if rust_score > python_score else "python"


@tool("run_code", parse_docstring=True)
def run_code(
    state: Annotated[dict, InjectedState],
    code: Optional[str] = None,
    language: Optional[str] = None,
):
    """
    Unified code execution interface that automatically detects the programming language.
    This tool supports both Rust and Python code execution in sandboxed environments.

    **Usage:**
    直接传入代码字符串:
    ```
    run_code(code="fn main() { println!(\"Hello\"); }", language="rust")
    ```

    Args:
        code: The code string to execute. DO NOT wrap in markdown code blocks.
        language: Language hint ('rust' or 'python'). If not provided, will auto-detect.

    Returns:
        Execution result with output, error, and next step guidance.
    """
    code_to_execute = None
    detected_language = None
    
    # 优先使用传入的 code 参数
    if code:
        code_to_execute = code.strip()
        # 清理可能的 markdown 包装
        if code_to_execute.startswith("```"):
            rust_matches = re.findall(r"```rust\n?(.*?)\n?```", code_to_execute, re.DOTALL)
            python_matches = re.findall(r"```python\n?(.*?)\n?```", code_to_execute, re.DOTALL)
            if rust_matches:
                code_to_execute = rust_matches[-1].strip()
                detected_language = "rust"
            elif python_matches:
                code_to_execute = python_matches[-1].strip()
                detected_language = "python"
        
        # 自动检测语言
        if not detected_language:
            detected_language = language.lower() if language else _detect_language_from_code(code_to_execute)
    else:
        # 回退：从最后一条消息中提取代码块
        last_message = state["messages"][-1].content if state["messages"] else ""
        rust_matches = re.findall(r"```rust\n(.*?)\n```", last_message, re.DOTALL)
        python_matches = re.findall(r"```python\n(.*?)\n```", last_message, re.DOTALL)
        
        if language:
            detected_language = language.lower()
        elif rust_matches and not python_matches:
            detected_language = "rust"
        elif python_matches and not rust_matches:
            detected_language = "python"
        elif rust_matches and python_matches:
            combined = rust_matches[-1] + python_matches[-1]
            detected_language = _detect_language_from_code(combined)
        else:
            detected_language = _detect_language_from_code(last_message)
        
        if detected_language == "rust":
            code_to_execute = rust_matches[-1] if rust_matches else None
        else:
            code_to_execute = python_matches if python_matches else None

    # 检查是否有代码可执行
    if not code_to_execute:
        return {
            "error": f"No {detected_language or 'code'} found. Either pass code parameter or include ```rust``` or ```python``` code block in your message.",
            "output": "",
            "language": detected_language or "unknown",
        }

    if detected_language == "rust":
        result = _run_rust_in_sandbox(code_to_execute)
        return [result, f"[Language: Rust]", ZKP_RULE, NEXT_STEP]
    else:
        # Python 可能是多个代码块
        codes = code_to_execute if isinstance(code_to_execute, list) else [code_to_execute]
        result = _run_python_in_sandbox(codes)
        return [result, f"[Language: Python]", NEXT_STEP]


# Agent 状态重置工具
@tool("reset_agent_state")
def reset_agent_state():
    """
    Reset the agent's internal state for a fresh start.

    Use this tool when:
    - The current approach is not working after multiple attempts
    - You want to try a completely different implementation strategy
    - The conversation context has become too cluttered

    This will NOT clear the original task description, but will allow you to
    start fresh with the code search and implementation process.
    """
    return (
        "Agent state has been reset. You can now start fresh.\n\n"
        "**Recommended next steps:**\n"
        "1. Re-read the original task description\n"
        "2. Use `search_code_snippets` with `search_terms=[]` to explore benches/\n"
        "3. Study the example code patterns before implementing\n\n"
        f"{ZKP_DEBUG_GUIDE}"
    )


# 注意：get_complete_code 已合并到 get_entity_contents，使用 get_entity_contents(['path']) 获取文件内容
