import asyncio
import contextvars
import difflib
import json
import logging
import os
import uuid
from contextlib import asynccontextmanager
from typing import Any, AsyncGenerator, Awaitable, Callable, Optional

from daytona import (
    AsyncDaytona,
    CreateSandboxFromSnapshotParams,
    DaytonaConfig,
    DaytonaNotFoundError,
)
from langgraph.config import RunnableConfig
from opencode_ai import AsyncOpencode

logger = logging.getLogger(__name__)

# --- Context Variables ---

content_receiver_var: contextvars.ContextVar[Callable[[str], Awaitable[None]]] = contextvars.ContextVar("content_receiver")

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
                icon = "✅" if status == "completed" else "⏳" if status == "in_progress" else "▫️"
                lines.append(f"- {icon} {todo.get('content')}")
            return "\n".join(lines)
        case "todoread":
            return "📋 **读取待办事项**"
        case "skill":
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

def format_tool_output(tool_name: str, output: str, tool_input: Any = None, user_message: str = "") -> str:
    """Format tool output."""
    if not output:
        return ""

    clean_output = output.strip()

    if tool_name == "invalid":
        return f"⚠️ **系统反馈:**\n{clean_output}"

    if tool_name not in KNOWN_TOOLS:
        return f"✅ **{tool_name} 调用成功**"

    if tool_name == "read":
        if not tool_input:
            return ""
        
        path = tool_input.get("filePath", "")
        if not path:
            return ""
            
        filename = os.path.basename(path)
        lang = get_markdown_lang(path)
        
        # Show if markdown OR filename mentioned in user message
        if lang == "markdown" or (filename and filename in user_message):
            # Cleanup logic
            if "<file>" in clean_output or "|" in clean_output:
                lines = clean_output.splitlines()
                content_lines = []
                for line in lines:
                    if line.strip() in ["<file>", "</file>"] or "(End of file" in line:
                        continue
                    if "|" in line:
                        parts = line.split("|", 1)
                        if len(parts) > 1:
                            content = parts[1]
                            if content.startswith(" "):
                                content = content[1:]
                            content_lines.append(content)
                if content_lines:
                    clean_output = "\n".join(content_lines)
            
            if lang == "markdown":
                return f"\n\n{clean_output}\n\n"
            else:
                return f"\n\n```{lang}\n{clean_output}\n```"
        else:
            return ""

    if tool_name in ["todowrite", "edit", "write", "todoread", "skill"]:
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

    if tool_name == "grep":
        return "✅ **Grep 搜索完成**"

    return f"**结果:**\n\n```\n{clean_output}\n```"

# --- Event Handlers ---

async def handle_text_part(props: Any, state: dict, user_message: str = ""):
    content_receiver = content_receiver_var.get()
    delta = getattr(props, "delta", "")
    if delta:
        await content_receiver(delta)

async def handle_tool_part(props: Any, state: dict, user_message: str = ""):
    part = getattr(props, "part", None)
    content_receiver = content_receiver_var.get()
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
            await content_receiver(msg)
        case "completed":
            output = getattr(tool_state, "output", "")
            formatted_output = format_tool_output(tool_name, output, state.get("input"), user_message)
            if formatted_output:
                msg = f"\n{formatted_output}\n\n---\n\n"
                await content_receiver(msg)
            else:
                await content_receiver("\n\n---\n\n")
        case "error":
            error = getattr(tool_state, "error", "unknown error")
            msg = f"\n❌ **{tool_name.upper()} 错误**:\n```\n{error}\n```\n\n---\n\n"
            await content_receiver(msg)

    state["status"] = status

async def handle_patch_part(props: Any, state: dict, user_message: str = ""):
    part = getattr(props, "part", None)
    content_receiver = content_receiver_var.get()
    files = getattr(part, "files", [])
    if files and state.get("files") != files:
        msg = f"\n📦 **应用补丁:** `{', '.join(files)}`\n"
        await content_receiver(msg)
        state["files"] = files

PART_HANDLERS = {
    "text": handle_text_part,
    "tool": handle_tool_part,
    "patch": handle_patch_part,
}

async def handle_message_part_updated(props: Any, part_states: dict, user_message: str = ""):
    part = getattr(props, "part", None)
    if not part:
        return

    part_id = getattr(part, "id", None)
    if not part_id:
        return

    part_type = getattr(part, "type", None)
    if part_id not in part_states:
        part_states[part_id] = {"type": part_type, "status": None}

    handler = PART_HANDLERS.get(part_type)
    if handler:
        await handler(props, part_states[part_id], user_message=user_message)

async def handle_file_edited(props: Any, part_states: dict, user_message: str = ""):
    content_receiver = content_receiver_var.get()
    file_path = getattr(props, "file", "")
    await content_receiver(f"\n✏️ **文件编辑:** `{file_path}`\n")

EVENT_HANDLERS = {
    "message.part.updated": handle_message_part_updated,
    "file.edited": handle_file_edited,
}

# --- Client Management ---

@asynccontextmanager
async def get_opencode_client(
    config: RunnableConfig,
    snapshot_name: Optional[str] = None
) -> AsyncGenerator[AsyncOpencode, None]:
    """Provides an AsyncOpencode client, switching between Daytona and local."""
    content_receiver = content_receiver_var.get()
    use_daytona = os.getenv("USE_DAYTONA", "true").lower() == "true"

    if use_daytona:
        async with AsyncDaytona(
            config=DaytonaConfig(api_key=os.getenv("DAYTONA_API_KEY")),
        ) as daytona:
            await content_receiver("\n🖥️ **正在准备沙箱环境...**\n")
            
            target_snapshot = snapshot_name or os.getenv("PQC_SECURITY_ANALYSIS_SANDBOX_SNAPSHOT")
            sandbox_name = (
                config.get("thread_id", "default") + "-" + (target_snapshot.replace("/", "-") if target_snapshot else "sandbox")
            )

            try:
                sandbox = await daytona.get(sandbox_name)
                if sandbox.state == "Stopped":
                    await daytona.start(sandbox)
                    sandbox = await daytona.get(sandbox_name)
            except DaytonaNotFoundError:
                if not target_snapshot:
                     raise ValueError("Snapshot name not provided and env var PQC_SECURITY_ANALYSIS_SANDBOX_SNAPSHOT not set")
                
                await content_receiver(f"\n📦 **创建新沙箱:** `{target_snapshot}`\n")
                sandbox = await daytona.create(
                    CreateSandboxFromSnapshotParams(
                        name=sandbox_name, snapshot=target_snapshot
                    )
                )

            preview_url = await sandbox.get_preview_link(4096)
            yield AsyncOpencode(
                base_url=preview_url.url,
                default_headers={"x-daytona-preview-token": preview_url.token},
                timeout=480,
                max_retries=10,
            )
    else:
        url = "http://127.0.0.1:4096"
        logger.info(f"Using local connection: {url}")
        yield AsyncOpencode(base_url=url, timeout=480, max_retries=10)

# --- Node Factory ---

def create_opencode_node(snapshot_name: str, content_receiver: Callable[[str], Awaitable[None]], directory: str = "/app"):
    async def opencode_node(state: Any): # Accepts any state that has session_id and messages
        # Set the context variable
        token = content_receiver_var.set(content_receiver)
        
        try:
            # We need to import get_config
            from langgraph.config import get_config
            config = get_config().get("configurable", {})
            
            session_id = getattr(state, "session_id", "")
            # If state is a dict
            if isinstance(state, dict):
                 session_id = state.get("session_id", "")
                 messages = state.get("messages", [])
            else:
                 session_id = state.session_id
                 messages = state.messages
    
            opencode_model = os.getenv("PQC_OPENCODE_MODEL", "qwen3-coder-plus")
            logger.info(f"using opencode model {opencode_model}")
            opencode_api_key = os.getenv("QWEN_API_KEY")
    
            async with get_opencode_client(config, snapshot_name=snapshot_name) as opencode_client:
                await content_receiver("\n🔗 **正在检查连接状态...**\n")
    
                if session_id:
                    try:
                        await opencode_client.session.messages(session_id)
                    except Exception:
                        session_id = None
    
                if not session_id:
                    auth_res = await opencode_client.put(
                        "/auth/alibaba-cn",
                        cast_to=object,
                        body={"type": "api", "key": opencode_api_key},
                    )
                    logger.info(f"Auth result: {auth_res}")
                    session = await opencode_client.session.create(extra_body={})
                    session_id = session.id
    
                await content_receiver("\n🤖 **连接成功。正在处理请求...**\n")
    
                # Event listener for real-time feedback
                part_states = {}
                user_msg = extract_content(messages[-1].content)
    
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
                    content_str = extract_content(messages[-1].content)
                    message_id = f"msg_{uuid.uuid4().hex}"
                    part_id = f"prt_{uuid.uuid4().hex}"

                    await opencode_client.post(
                        f"/session/{session_id}/message",
                        cast_to=object,
                        body={
                            "agent": "build",
                            "model": {
                                "modelID": opencode_model,
                                "providerID": "alibaba-cn",
                            },
                            "messageID": message_id,
                            "parts": [
                                {
                                    "id": part_id,
                                    "type": "text",
                                    "text": content_str,
                                }
                            ],
                        },
                        options={
                            "headers": {
                                "x-opencode-directory": directory,
                            }
                        },
                    )
                finally:
                    listener_task.cancel()
                    await asyncio.gather(listener_task, return_exceptions=True)
    
                return {"session_id": session_id}
        finally:
            content_receiver_var.reset(token)

    return opencode_node