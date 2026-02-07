import asyncio
import base64
import difflib
import json
import logging
import os
from contextlib import asynccontextmanager
from typing import Annotated, Any, AsyncGenerator

from daytona import (
    AsyncDaytona,
    CreateSandboxFromSnapshotParams,
    DaytonaConfig,
    DaytonaNotFoundError,
)
from langchain.messages import AIMessage, AnyMessage
from langgraph.config import RunnableConfig, get_config
from langgraph.graph import StateGraph, add_messages
from langgraph.types import StateUpdate, interrupt
from opencode_ai import AsyncOpencode
from pydantic import BaseModel, Field

from crypto_agent_infra.storage.oss.minio_store import MinioStore

from ..utils import send_custom_content

logger = logging.getLogger(__name__)

# --- Constants ---

KNOWN_TOOLS = [
    "bash",
    "write",
    "edit",
    "read",
    "list",
    "glob",
    "todowrite",
    "skill",
    "invalid",
    "websearch",
    "codesearch",
    "grep",
    "webfetch",
    "question",
    "task",
    "todoread",
]

# 沙箱中报告目录（OpenCode 生成报告的位置）
SANDBOX_REPORTS_DIR = "/app/reports"


# --- Models ---


class AgentState(BaseModel):
    session_id: str = Field(default="")
    messages: Annotated[list[AnyMessage], add_messages] = Field(default_factory=list)


# --- Utilities ---


def extract_content(content: Any) -> str:
    """Helper to extract string content from message."""
    if isinstance(content, list):
        return "".join(
            block.get("text", "")
            if isinstance(block, dict) and block.get("type") == "text"
            else str(block)
            if isinstance(block, (str, int, float))
            else ""
            for block in content
        )
    return str(content) if content is not None else ""


def get_markdown_lang(path: str) -> str:
    """Detects markdown language from file extension."""
    ext = os.path.splitext(path)[1].lower().lstrip(".")
    if ext == "md":
        return "markdown"
    return {
        "py": "python",
        "sage": "python",
        "js": "javascript",
        "ts": "typescript",
        "sh": "bash",
        "yml": "yaml",
        "c": "c",
        "cpp": "cpp",
        "h": "c",
        "hpp": "cpp",
    }.get(ext, ext)


# --- Tool Formatting ---


def format_tool_input(tool_name: str, input_args: Any) -> str:
    """Format tool input based on tool name and arguments."""
    if not input_args:
        return "*(无参数)*"

    # Normalize input_args to a dict if it's a string
    if isinstance(input_args, str):
        try:
            input_args = json.loads(input_args)
        except json.JSONDecodeError:
            pass

    if not isinstance(input_args, dict):
        return f"```json\n{input_args}\n```"

    if tool_name not in KNOWN_TOOLS:
        return f"🛠️ **调用工具:** `{tool_name}`"

    match tool_name:
        case "bash":
            cmd = input_args.get("command", "")
            desc = input_args.get("description", "")
            msg = f"💻 **执行命令:** `{cmd}`"
            if desc:
                msg = f"💡 *{desc}*\n" + msg
            return msg
        case "write":
            path = input_args.get("filePath", "")
            content = input_args.get("content", "")
            lang = get_markdown_lang(path)
            if lang == "markdown":
                return f"📝 **写入文件:** `{path}`\n\n\n{content}\n\n"
            return f"📝 **写入文件:** `{path}`\n\n```{lang}\n{content}\n```"
        case "edit":
            path = input_args.get("filePath", "")
            old_str = input_args.get("oldString", "")
            new_str = input_args.get("newString", "")

            # Generate human-readable diff
            diff = difflib.unified_diff(
                old_str.splitlines(),
                new_str.splitlines(),
                fromfile="之前 (old)",
                tofile="之后 (new)",
                lineterm=""
            )
            diff_text = "\n".join(diff)
            return f"✏️ **编辑文件:** `{path}`\n\n```diff\n{diff_text}\n```"
        case "read":
            path = input_args.get("filePath", "")
            return f"📖 **读取文件:** `{path}`"
        case "list":
            path = input_args.get("directoryPath", ".")
            return f"📁 **列出目录:** `{path}`"
        case "glob":
            pattern = input_args.get("pattern", "")
            return f"🔍 **搜索模式:** `{pattern}`"
        case "grep":
            pattern = input_args.get("pattern", "")
            path = input_args.get("include", input_args.get("dir_path", "."))
            return f"🔍 **Grep 搜索:** `{pattern}` (路径: `{path}`)"
        case "websearch":
            query = input_args.get("query", "")
            return f"🌐 **网络搜索:** `{query}`"
        case "webfetch":
            url = input_args.get("url", "")
            return f"🌐 **获取网页:** `{url}`"
        case "codesearch":
            query = input_args.get("query", "")
            return f"💻 **代码搜索:** `{query}`"
        case "todowrite":
            todos = input_args.get("todos", [])
            lines = ["📋 **任务板更新:**"]
            for todo in todos:
                status = todo.get("status")
                icon = (
                    "✅"
                    if status == "completed"
                    else "⏳"
                    if status == "in_progress"
                    else "▫️"
                )
                lines.append(f"- {icon} {todo.get('content')}")
            return "\n".join(lines)
        case "todoread":
            return "📋 **读取待办事项**"
        case "skill":
            # Suppress skill content, only show name
            skill_name = input_args.get("name", "unknown")
            return f"🧰 **调用技能:** `{skill_name}`"
        case "invalid":
            tool_tried = input_args.get("tool", "unknown")
            error_msg = input_args.get("error", "unknown error")
            return f"🚫 **无效工具调用:** `{tool_tried}`\n⚠️ **错误信息:** {error_msg}"
        case "question":
            question = input_args.get("question", "")
            return f"❓ **向用户提问:** {question}"
        case "task":
            task = input_args.get("task", "")
            return f"📋 **分配任务:** {task}"
        case _:
            return f"⚙️ **参数:**\n```json\n{json.dumps(input_args, indent=2, ensure_ascii=False)}\n```"


def format_tool_output(
        tool_name: str,
        output: str,
        tool_input: Any = None,
        user_message: str = "",
) -> str:
    """Format tool output."""
    if not output:
        return ""

    clean_output = output.strip()

    # Reorganize: handle invalid and unknown tools at the top
    if tool_name == "invalid":
        return f"⚠️ **系统反馈:**\n{clean_output}"

    if tool_name not in KNOWN_TOOLS:
        return f"✅ **{tool_name} 调用成功**"

    # Special handling for read tool: if filename in user message, show content
    if tool_name == "read":
        # Parse read tool output to remove line numbers and tags
        if "<file>" in clean_output or "|" in clean_output:
            lines = clean_output.splitlines()
            content_lines = []
            for line in lines:
                if line.strip() in ["<file>", "</file>"] or "(End of file" in line:
                    continue
                if "|" in line:
                    parts = line.split("|", 1)
                    if len(parts) > 1:
                        # Remove the first space if present (tool formatting artifact)
                        content = parts[1]
                        if content.startswith(" "):
                            content = content[1:]
                        content_lines.append(content)
            if content_lines:
                clean_output = "\n".join(content_lines)

        if tool_input:
            path = tool_input.get("filePath", "")
            filename = os.path.basename(path)
            if filename and filename in user_message:
                lang = get_markdown_lang(path)
                if lang == "markdown":
                    return f"\n\n{clean_output}\n\n"
                return f"\n\n```{lang}\n{clean_output}\n```"
        else:
            return f"\n\n```\n{clean_output}\n```"

    # Suppress duplicate/noisy tool output
    if tool_name in ["todowrite", "edit", "write", "read", "todoread", "skill"]:
        return ""

    if tool_name == "glob":
        file_count = len([line for line in clean_output.splitlines() if line.strip()])
        return f"✅ **找到 {file_count} 个匹配文件**"

    if tool_name == "websearch":
        return "✅ **网络搜索完成**"

    if tool_name == "webfetch":
        return "✅ **网页获取完成**"

    if tool_name == "codesearch":
        return "✅ **代码搜索完成**"

    return f"**结果:**\n\n```\n{clean_output}\n```"


# --- Event Handlers ---


async def handle_text_part(part: Any, state: dict, user_message: str = ""):
    text = getattr(part, "text", "")
    last_len = state["last_text_len"]
    if len(text) > last_len:
        chunk = text[last_len:]
        await send_custom_content(chunk)
        state["last_text_len"] = len(text)


async def handle_tool_part(part: Any, state: dict, user_message: str = ""):
    tool_state = getattr(part, "state", None)
    status = getattr(tool_state, "status", None)
    if status == state["status"]:
        return

    tool_name = getattr(part, "tool", "unknown")
    match status:
        case "running":
            input_args = getattr(tool_state, "input", None)
            state["input"] = input_args
            msg = f"\n\n---\n\n### 🛠️ {tool_name.upper()}\n{format_tool_input(tool_name, input_args)}\n"
            await send_custom_content(msg)
        case "completed":
            output = getattr(tool_state, "output", "")
            # Only print separator if there is content to show
            formatted_output = format_tool_output(
                tool_name, output, state.get("input"), user_message
            )
            if formatted_output:
                msg = f"\n{formatted_output}\n\n---\n\n"
                await send_custom_content(msg)
            else:
                # If output suppressed (e.g. todowrite), just close the block
                await send_custom_content("\n\n---\n\n")
        case "error":
            error = getattr(tool_state, "error", "unknown error")
            msg = f"\n❌ **{tool_name.upper()} 错误**:\n```\n{error}\n```\n\n---\n\n"
            await send_custom_content(msg)

    state["status"] = status


async def handle_patch_part(part: Any, state: dict, user_message: str = ""):
    files = getattr(part, "files", [])
    if files and state.get("files") != files:
        msg = f"\n📦 **应用补丁:** `{', '.join(files)}`\n"
        await send_custom_content(msg)
        state["files"] = files


PART_HANDLERS = {
    "text": handle_text_part,
    "tool": handle_tool_part,
    "patch": handle_patch_part,
}


async def handle_message_part_updated(
        props: Any,
        part_states: dict,
        user_message: str = "",
):
    part = getattr(props, "part", None)
    if not part:
        return

    part_id = getattr(part, "id", None)
    if not part_id:
        return

    part_type = getattr(part, "type", None)
    if part_id not in part_states:
        part_states[part_id] = {"type": part_type, "last_text_len": 0, "status": None}

    handler = PART_HANDLERS.get(part_type)
    if handler:
        await handler(part, part_states[part_id], user_message=user_message)


async def handle_file_edited(props: Any, part_states: dict, user_message: str = ""):
    file_path = getattr(props, "file", "")
    await send_custom_content(f"\n✏️ **文件编辑:** `{file_path}`\n")


EVENT_HANDLERS = {
    "message.part.updated": handle_message_part_updated,
    "file.edited": handle_file_edited,
}


# --- MinIO Storage ---


def get_minio_store() -> MinioStore:
    """获取 MinIO 存储实例"""
    return MinioStore(
        endpoint=os.getenv("S3_ENDPOINT", "s3.cryptollm.net"),
        access_key=os.getenv("S3_ACCESS_KEY"),
        secret_key=os.getenv("S3_SECRET_KEY"),
        bucket_name="ca-reports",
        secure=True,
    )


async def download_reports_from_sandbox(sandbox, config: RunnableConfig) -> list[dict]:
    """
    从沙箱下载最新生成的一对报告文件（.md 和 .docx），上传到 MinIO，返回下载链接。

    Returns:
        list[dict]: 包含文件名和下载链接的列表，如 [{"filename": "xxx.md", "url": "https://..."}]
    """
    if sandbox is None:
        return []

    download_links = []

    try:
        # 找到最新的 .md 文件
        result = await sandbox.process.exec(
            f"ls -t {SANDBOX_REPORTS_DIR}/*.md 2>/dev/null | head -1 || true"
        )
        output = result.result if hasattr(result, 'result') else str(result)

        if not output or not output.strip():
            logger.info("No report files found in sandbox")
            return []

        latest_md = output.strip()
        # 根据 .md 文件名推导 .docx 文件名
        base_name = latest_md.rsplit('.', 1)[0]
        latest_docx = f"{base_name}.docx"

        # 检查 .docx 文件是否存在
        check_result = await sandbox.process.exec(f"test -f {latest_docx} && echo 'exists' || echo 'not_found'")
        check_output = check_result.result if hasattr(check_result, 'result') else str(check_result)

        # 准备要下载的文件列表
        files_to_download = [latest_md]
        if 'exists' in check_output.strip():
            files_to_download.append(latest_docx)

        # 获取 MinIO 存储实例
        minio_store = get_minio_store()
        thread_id = config.get("thread_id", "default")

        for remote_path in files_to_download:
            filename = remote_path.split('/')[-1]

            await send_custom_content(f"\n📥 **下载报告:** `{filename}`\n")

            # 使用 base64 编码读取文件内容（支持二进制文件）
            cat_result = await sandbox.process.exec(f"base64 {remote_path}")
            base64_content = cat_result.result if hasattr(cat_result, 'result') else str(cat_result)

            if base64_content and base64_content.strip():
                # 解码文件内容
                content = base64.b64decode(base64_content.strip())

                # 上传到 MinIO
                object_name = f"{thread_id}/{filename}"
                minio_store.put_object(object_name, content)

                # 生成预签名下载链接（有效期 7 天）
                download_url = minio_store.get_presigned_url(
                    object_name,
                    download_filename=filename,
                    expiry=7 * 24 * 3600  # 7天
                )

                download_links.append({
                    "filename": filename,
                    "url": download_url
                })

                logger.info(f"Uploaded report to MinIO: {object_name}")

    except Exception as e:
        logger.error(f"Error downloading reports: {e}")
        await send_custom_content(f"\n⚠️ **下载报告时出错:** {str(e)}\n")

    return download_links


# --- Main Workflow Logic ---


@asynccontextmanager
async def get_opencode_client(
        config: RunnableConfig,
) -> AsyncGenerator[tuple[AsyncOpencode, any], None]:
    """Provides an AsyncOpencode client and sandbox, switching between Daytona and local."""
    use_daytona = os.getenv("USE_DAYTONA", "true").lower() == "true"

    if use_daytona:
        async with AsyncDaytona(
                config=DaytonaConfig(api_key=os.getenv("DAYTONA_API_KEY")),
        ) as daytona:
            await send_custom_content("\n🖥️ **正在准备沙箱环境...**\n")
            sandbox_name = (
                    config.get("thread_id", "default") + "-ca-security-analysis-sandbox"
            )

            try:
                sandbox = await daytona.get(sandbox_name)
                if sandbox.state == "Stopped":
                    await daytona.start(sandbox)
                    sandbox = await daytona.get(sandbox_name)
            except DaytonaNotFoundError:
                snapshot_name = os.getenv("CA_SECURITY_ANALYSIS_SANDBOX_SNAPSHOT")
                sandbox = await daytona.create(
                    CreateSandboxFromSnapshotParams(
                        name=sandbox_name, snapshot=snapshot_name
                    )
                )

            preview_url = await sandbox.get_preview_link(4096)
            opencode_client = AsyncOpencode(
                base_url=preview_url.url,
                default_headers={"x-daytona-preview-token": preview_url.token},
                timeout=480,
                max_retries=10,
            )
            yield opencode_client, sandbox
    else:
        url = "http://127.0.0.1:4096"
        logger.info(f"Using local connection: {url}")
        yield AsyncOpencode(base_url=url, timeout=480, max_retries=10), None


async def opencode_node(state: AgentState):
    config = get_config()["configurable"]
    session_id = state.session_id

    opencode_model = "kimi-k2.5"
    opencode_api_base = os.getenv("QWEN_BASE_URL")
    opencode_api_key = os.getenv("QWEN_API_KEY")

    async with get_opencode_client(config) as (opencode_client, sandbox):
        await send_custom_content("\n🔗 **正在检查连接状态...**\n")

        if session_id:
            try:
                await opencode_client.session.messages(session_id)
            except Exception:
                session_id = None

        if not session_id:
            session = await opencode_client.session.create(extra_body={})
            session_id = session.id

        await send_custom_content("\n🤖 **连接成功。正在处理请求...**\n")

        # Event listener for real-time feedback
        part_states = {}
        user_msg = extract_content(state.messages[-1].content)

        async def event_listener():
            try:
                stream = await opencode_client.event.list()
                async for event in stream:
                    props = getattr(event, "properties", None)
                    # Filter for relevant events
                    e_session_id = getattr(props, "session_id", None)
                    if not e_session_id or e_session_id == session_id:
                        handler = EVENT_HANDLERS.get(event.type)
                        if handler:
                            await handler(props, part_states, user_message=user_msg)
            except asyncio.CancelledError:
                pass
            except Exception as e:
                logger.error(f"Event listener error: {e}")

        listener_task = asyncio.create_task(event_listener())

        try:
            content_str = extract_content(state.messages[-1].content)
            # Pass the model and provider from env if available
            response = await opencode_client.session.chat(
                id=session_id,
                model_id=opencode_model,
                provider_id="openai",
                parts=[{"type": "text", "text": content_str}],
                extra_body={
                    "provider_config": {
                        "openai": {
                            "base_url": opencode_api_base,
                            "api_key": opencode_api_key,
                        }
                    }
                },
            )
        finally:
            listener_task.cancel()
            await asyncio.gather(listener_task, return_exceptions=True)

        # Collect final text response
        final_text = "".join(
            getattr(p, "text", "") if getattr(p, "type", None) == "text" else ""
            for p in response.parts
        )

        # 从沙箱下载报告文件到 MinIO 并生成下载链接
        download_links = await download_reports_from_sandbox(sandbox, config)
        if download_links:
            await send_custom_content(f"\n✅ **已生成 {len(download_links)} 个报告文件**\n")
            await send_custom_content("\n---\n\n## 📥 报告下载链接\n\n")

            for item in download_links:
                filename = item["filename"]
                url = item["url"]
                # 使用尖括号包裹 URL，避免 Markdown 解析问题
                await send_custom_content(f"- [{filename}](<{url}>)\n")

        return {
            "session_id": session_id,
            "messages": [AIMessage(content=final_text)],
        }


def human_in_the_loop_node(state) -> StateUpdate:
    answer = interrupt("")
    return {"messages": answer}


def create_security_analysis_workflow():
    builder = StateGraph(AgentState)
    builder.add_node("opencode", opencode_node)
    builder.add_node("hitl", human_in_the_loop_node)
    builder.add_edge("opencode", "hitl")
    builder.add_edge("hitl", "opencode")
    builder.set_entry_point("opencode")
    return builder.compile()