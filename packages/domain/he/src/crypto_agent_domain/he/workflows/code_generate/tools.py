import os
import re
import tempfile
import time
from typing import Any, List, Literal

from daytona import CreateSandboxFromSnapshotParams, Daytona, DaytonaConfig
from langchain.tools import tool

from crypto_agent_capabilities.vector_search import vector_search_with_format_output
from crypto_agent_infra.storage.vector.milvus_store import MilvusVectorStore

# 1. 配置远程连接
REMOTE_MILVUS_CONFIG = {
    "uri": "https://milvus.db.cryptollm.net",
    "user": "user_crypto_he",
    "password": "xidianDBA",
    "db_name": "db_crypto_he",
}

# 2. 初始化全局 VectorStore
# ❌ 删除了 token 参数 (之前报错的原因)
# ❌ 删除了 embedding 参数 (更早之前报错的原因)
try:
    GLOBAL_VECTOR_STORE = MilvusVectorStore(
        uri=REMOTE_MILVUS_CONFIG["uri"],
        user=REMOTE_MILVUS_CONFIG["user"],
        pwd=REMOTE_MILVUS_CONFIG["password"],
        db_name=REMOTE_MILVUS_CONFIG["db_name"],
        # ⚠️ 这里没有任何其他参数了，绝对纯净！
    )
    print("✅ 远程向量数据库连接初始化成功。")
except Exception as e:
    print(f"❌ 向量数据库连接失败: {e}")
    GLOBAL_VECTOR_STORE = None


@tool
def recall(
    keywords: str,
    target_library: Literal[
        "seal", "openfhe", "tfhe", "tenseal", "default"
    ] = "default",
    user_persona: Literal["Developer", "Researcher"] = "Developer",
):
    """
    Search for relevant documents based on user intent and persona.

    Args:
        keywords: The search queries.
        target_library: The specific HE library to search (e.g., 'seal'). This determines which knowledge base collection is queried.
        user_persona: The identified role of the user.
                          'Developer' focuses on high-level APIs and examples.
                          'Researcher' focuses on internal implementation and algorithms.
    """
    # 1. 动态决定集合名称
    # 规则：default -> 查 "HE" 表；其他 -> 查对应库名表 (如 "seal")
    real_collection_name = "HE" if target_library == "default" else target_library

    if GLOBAL_VECTOR_STORE is None:
        return "Error: Vector database connection is not available."

    # 2. 执行搜索
    # 关键点：我们在搜索时才传入 collection_name，这与 DP 智能体的用法一致
    return vector_search_with_format_output(
        keywords,
        vector_store=GLOBAL_VECTOR_STORE,
        collection_name=real_collection_name,
        prompt_after="",
    )


# ----------------- 初始化设置 -----------------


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
        "Verify if the found locations contain all the necessary information to address the task, and check for any relevant references in other parts of the codebase that may not have appeared in the search results. "
        "If not, continue searching for additional locations related to the task.\n"
        "If you think you can solved the task based on the information currently obtained, please send your final answer to user through message and then call `finish` to finish.\n"
        "IMPORTANT: YOU SHOULD NEVER ASK FOR HUMAN HELP.\n"
    )


# ----------------- 代码执行工具 -----------------
def detect_language(code: str) -> str:
    """简单的启发式语言检测"""
    if re.search(r"#include\s+<.*>", code) or re.search(r"int\s+main\s*\(", code):
        return "cpp"
    if re.search(r"fn\s+main\s*\(", code) or re.search(r"println!", code):
        return "rust"
    return "python"


def _get_compile_command(
    language: str, file_path: str, output_path: str, code_content: str
) -> str:
    """
    根据语言和代码内容智能生成编译命令。
    [重点] 已集成环境探测结果，自动应用正确的 SEAL 链接参数。
    """
    if language == "cpp":
        # 基础命令: C++17, O2优化, 启用 pthread 和 openmp
        cmd = f"g++ {file_path} -o {output_path} -std=c++17 -O2 -pthread -fopenmp"

        # === 智能链接配置 ===
        content_lower = code_content.lower()

        # 1. Microsoft SEAL 配置 (基于之前的测试结果)
        # 路径: /usr/local/include/SEAL-4.1
        # 库名: libseal-4.1.a
        if "seal" in content_lower:
            cmd += " -I/usr/local/include/SEAL-4.1 -L/usr/local/lib -lseal-4.1"

        # 2. OpenFHE 配置 (预设通用配置，可根据需要调整)
        if "openfhe" in content_lower or "lbcrypto" in content_lower:
            # 常见组件链接
            cmd += " -lOPENFHEpke -lOPENFHEbinfhe -lOPENFHEcore"

        return cmd

    elif language == "rust":
        # Rust 简单编译
        return f"rustc {file_path} -o {output_path}"

    return ""


def run_polyglot_interpreter(code_snippets: List[str]) -> List[Any]:
    """
    [Daytona SDK 版] 在沙箱中执行代码并返回结果。
    同步阻塞执行，无需 async/await。
    """
    # 1. 初始化 Daytona
    api_key = os.getenv("DAYTONA_API_KEY")
    if not api_key:
        return ["Error: DAYTONA_API_KEY not set in environment variables."]

    sandbox = None
    try:
        config = DaytonaConfig(api_key=api_key)
        daytona = Daytona(config=config)

        # 2. 创建沙箱 - 使用快照而不是镜像
        # 生成唯一的沙箱名称
        sandbox_name = f"fhe-execution-sandbox-{int(time.time())}"

        # 从环境变量获取快照名称
        snapshot_name = os.getenv("FHE_ENV_SNAPSHOT", "dcims/fhe-env:v1")

        # 使用快照创建沙箱
        sandbox_params = CreateSandboxFromSnapshotParams(
            name=sandbox_name,
            snapshot=snapshot_name
        )
        sandbox = daytona.create(sandbox_params)

    except Exception as e:
        return [f"System Error: Failed to initialize Daytona sandbox: {str(e)}"]

    results = []

    try:
        for code in code_snippets:
            lang = detect_language(code)
            # print(f"🔌 [Daytona] Executing {lang} code...")

            try:
                # === Python 直接运行 ===
                if lang == "python":
                    response = sandbox.process.code_run(code)
                    if response.exit_code == 0:
                        results.append({"output": response.result})
                    else:
                        results.append(
                            {
                                "error": f"Exit Code {response.exit_code}\n{response.result}"
                            }
                        )

                # === C++ / Rust 编译运行 ===
                elif lang in ["cpp", "rust"]:
                    # 1. 写入临时文件 (使用 tempfile 避免路径问题)
                    ext = "cpp" if lang == "cpp" else "rs"
                    # 使用时间戳防止文件名冲突
                    filename = f"main_{int(time.time())}.{ext}"
                    remote_src_path = f"/home/daytona/{filename}"
                    remote_bin_path = f"/home/daytona/{filename}.out"

                    # 本地创建 -> 上传 -> 删除本地
                    with tempfile.NamedTemporaryFile(
                        mode="w+", suffix=f".{ext}", delete=False
                    ) as tmp:
                        tmp.write(code)
                        local_tmp_path = tmp.name

                    try:
                        sandbox.fs.upload_file(local_tmp_path, remote_src_path)
                    finally:
                        if os.path.exists(local_tmp_path):
                            os.remove(local_tmp_path)

                    # 2. 编译
                    compile_cmd = _get_compile_command(
                        lang, remote_src_path, remote_bin_path, code
                    )
                    # print(f"   Compile: {compile_cmd}")
                    compile_res = sandbox.process.exec(compile_cmd)

                    if compile_res.exit_code != 0:
                        results.append(
                            {"error": f"Compilation Failed:\n{compile_res.result}"}
                        )
                        continue

                    # 3. 运行
                    run_res = sandbox.process.exec(remote_bin_path)

                    # 4. (可选) 动态库补救逻辑
                    # 如果运行报错找不到 .so，尝试设置 LD_LIBRARY_PATH
                    if (
                        run_res.exit_code != 0
                        and "loading shared libraries" in run_res.result
                    ):
                        retry_cmd = f"export LD_LIBRARY_PATH=/usr/local/lib:$LD_LIBRARY_PATH && {remote_bin_path}"
                        run_res = sandbox.process.exec(retry_cmd)

                    if run_res.exit_code == 0:
                        results.append({"output": run_res.result})
                    else:
                        results.append(
                            {
                                "error": f"Runtime Error (Exit {run_res.exit_code}):\n{run_res.result}"
                            }
                        )

                else:
                    results.append({"error": f"Unsupported language: {lang}"})

            except Exception as e:
                results.append({"error": f"Execution Exception: {str(e)}"})

    finally:
        # 清理沙箱资源
        if sandbox:
            try:
                # print("🔌 [Daytona] Cleaning up sandbox...")
                if hasattr(daytona, "remove"):
                    daytona.remove(sandbox.id)
                elif hasattr(daytona, "remove_sandbox"):
                    daytona.remove_sandbox(sandbox.id)
            except Exception as e:
                print(f"Warning: Failed to cleanup sandbox: {e}")

    return results


@tool
def set_planning_result(
    target_library: Literal["seal", "openfhe", "tfhe", "tenseal", "default"],
    final_plan: str,
):
    """
    Call this tool when you have determined the target library and generated a plan.
    This tools can only be used after the plan is completed.
    This will initialize the coding environment and proceed to the coding phase.

    Args:
        target_library: The specific HE library decided for this task (e.g., 'seal', 'openfhe').
        final_plan: The detailed navigation plan and technical advice for the coding agent.
    """
    return f"Plan confirmed for library: {target_library}"
