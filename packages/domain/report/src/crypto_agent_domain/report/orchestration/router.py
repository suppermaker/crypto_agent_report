import re
from typing import Any, Literal

from langchain.tools import tool
from langchain_core.messages import AIMessage, SystemMessage
from langgraph.types import Command

from crypto_agent_infra.llm.completion.qwen import qwen3_8_flash as qwen3_max

from crypto_agent_domain.report.state import ReportState
from crypto_agent_domain.report.integrations.decision_models.jev import (
    JevRouteObservation,
    JevRouteState,
    jev_shadow_enabled,
    observe_route,
)
from crypto_agent_domain.report.orchestration.report_status import (
    has_generated_report as _report_status_has_generated_report,
    has_pending_report_material_source as _report_status_has_pending_report_material_source,
    material_snapshot_ready as _report_status_material_snapshot_ready,
)


def _message_role_and_content(message: object) -> tuple[str | None, Any]:
    if isinstance(message, dict):
        return message.get("type") or message.get("role"), message.get("content", "")
    return getattr(message, "type", None) or getattr(message, "role", None), getattr(message, "content", "")


def _last_user_message(messages: list[object]) -> object | None:
    """提取最后一条用户消息，供确定性路由和文本路由共用。"""
    for message in reversed(messages or []):
        role, _ = _message_role_and_content(message)
        if role in {"human", "user"}:
            return message
    return None


def _message_content_text(content: Any) -> str:
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        texts: list[str] = []
        for item in content:
            if isinstance(item, dict):
                if isinstance(item.get("text"), str):
                    texts.append(item["text"])
                elif item.get("type") == "text" and isinstance(item.get("content"), str):
                    texts.append(item["content"])
            elif isinstance(item, str):
                texts.append(item)
        return "\n".join(texts) if texts else str(content)
    if isinstance(content, dict):
        if isinstance(content.get("text"), str):
            return content["text"]
        if isinstance(content.get("content"), str):
            return content["content"]
    return str(content)


def _last_user_text(messages: list[object]) -> str:
    """提取最后一条用户文本，供路由模型只关注当前请求。"""
    message = _last_user_message(messages)
    if message is None:
        return ""
    _, content = _message_role_and_content(message)
    return _message_content_text(content)


def _message_content_has_image(content: Any) -> bool:
    """只识别真实图片载荷，避免纯文本“图片/图”等词误触发图片路由。"""
    if isinstance(content, str):
        return content.startswith("data:image")
    if isinstance(content, dict):
        if content.get("image"):
            return True
        if content.get("type") == "image_url":
            image_url = content.get("image_url")
            if isinstance(image_url, dict):
                return isinstance(image_url.get("url"), str) and bool(image_url.get("url"))
            return isinstance(image_url, str) and bool(image_url)
        return False
    if isinstance(content, list):
        return any(_message_content_has_image(item) for item in content)
    return False


OPENWEBUI_FILES_PATTERN = re.compile(
    r"<openwebui_files>\s*(.*?)\s*</openwebui_files>",
    re.DOTALL | re.IGNORECASE,
)


def _message_content_has_file(content: Any) -> bool:
    if isinstance(content, str):
        return bool(OPENWEBUI_FILES_PATTERN.search(content))
    if isinstance(content, dict):
        return content.get("type") == "file" or bool(content.get("file"))
    if isinstance(content, list):
        return any(_message_content_has_file(item) for item in content)
    return False


def _message_file_fields(message: object) -> list[dict[str, Any]]:
    fields: list[Any] = []
    if isinstance(message, dict):
        fields.extend([message.get("files"), message.get("attachments"), message.get("uploaded_files")])
        metadata = message.get("metadata")
        additional_kwargs = message.get("additional_kwargs")
        if isinstance(metadata, dict):
            fields.extend([metadata.get("files"), metadata.get("attachments"), metadata.get("uploaded_files")])
        if isinstance(additional_kwargs, dict):
            fields.extend([additional_kwargs.get("files"), additional_kwargs.get("attachments")])
    else:
        fields.extend([getattr(message, "files", None), getattr(message, "attachments", None)])
        metadata = getattr(message, "metadata", None)
        additional_kwargs = getattr(message, "additional_kwargs", None)
        if isinstance(metadata, dict):
            fields.extend([metadata.get("files"), metadata.get("attachments"), metadata.get("uploaded_files")])
        if isinstance(additional_kwargs, dict):
            fields.extend([additional_kwargs.get("files"), additional_kwargs.get("attachments")])
    files: list[dict[str, Any]] = []
    for field in fields:
        if isinstance(field, dict) and isinstance(field.get("files"), list):
            field = field.get("files")
        if not isinstance(field, list):
            continue
        files.extend(item for item in field if isinstance(item, dict))
    return files


def _state_file_items(state: ReportState | dict) -> list[dict[str, Any]]:
    files: list[dict[str, Any]] = []
    current_files = state.get("current_files") or state.get("uploaded_files")
    if current_files is not None:
        if isinstance(current_files, dict) and isinstance(current_files.get("files"), list):
            current_files = current_files.get("files")
        if isinstance(current_files, list):
            files.extend(item for item in current_files if isinstance(item, dict))
        return files
    file_list = state.get("file_list")
    if isinstance(file_list, dict) and isinstance(file_list.get("files"), list):
        file_list = file_list.get("files")
    if isinstance(file_list, list):
        files.extend(item for item in file_list if isinstance(item, dict))
    return files


def _has_file_items(items: list[dict[str, Any]]) -> bool:
    return any(item.get("id") or item.get("filename") or item.get("name") or item.get("file") for item in items)


def _state_or_message_has_files(state: ReportState | dict, message: object | None) -> bool:
    if _has_file_items(_state_file_items(state)):
        return True
    if message is None:
        return False
    _, content = _message_role_and_content(message)
    return _message_content_has_file(content) or _has_file_items(_message_file_fields(message))


def _has_pending_report_material_source(state: ReportState | dict) -> bool:
    return _report_status_has_pending_report_material_source(dict(state))


def _has_generated_report(state: ReportState | dict) -> bool:
    """全局报告生成状态：用于控制报告编辑/报告问答是否开放普通编排。"""
    return _report_status_has_generated_report(dict(state))


def _report_not_generated_message() -> str:
    return "当前会话还没有生成报告，不能进入报告编辑或报告问答流程。请先提供报告材料完成信息提取，再回复“确认生成密测报告正文”或“报告生成”。"



def _build_router_prompt(*, report_generated: bool, material_snapshot_ready: bool, last_user_text: str) -> str:
    report_state = "已生成报告" if report_generated else "尚未生成报告"
    material_state = "材料已提取并等待用户确认生成正文" if material_snapshot_ready else "尚未完成材料确认"
    return f"""你是密测智能体的顶层路由器。你必须结合当前状态和最后一条用户消息选择一个工具，不要回答业务内容。

当前全局报告状态：{report_state}
当前报告材料状态：{material_state}

路由规则：
1. route_to_manage_materials
   当最后一条用户消息是在提供、补充或更新密测/密评报告材料时调用。
   只要当前消息包含真实报告材料或用户要求提取/整理上传材料，就优先调用本工具。
   材料包括但不限于：测评基本信息、测评过程信息、被测单位、被测信息系统、系统服务情况、密码产品、密码算法、联系人、测评机构、批准人、审核人等。
   关键优先级：只要消息中包含实际报告材料，就先调用 route_to_manage_materials；即使用户在同一条消息里写了“报告生成”“开始生成”“渲染到模板”，也必须先提取并进入数据收集。

2. route_to_generate_report
   当最后一条用户消息是在已提交或已确认材料之后，明确要求开始生成、确认生成、输出、导出或渲染正式报告时调用。
   如果“当前报告材料状态”为“材料已提取并等待用户确认生成正文”，用户的短回复需要按上一轮确认生成提示理解；只要语义是在继续、确认或启动正文生成，就调用本工具。
   例如：“报告生成”“生成报告”“确认生成密测报告正文”“开始生成正式报告”“用这个 docx 模板生成报告”。

3. route_to_report_interaction
   当最后一条用户消息是在询问、解释或查看已生成报告内容时调用。
   例如：“这份报告里系统边界是什么”“第四章主要写了什么”。
   严禁用于修改、重写、替换或编辑报告内容。
   这个工具是否真正进入普通编排，由代码根据当前全局报告状态决定；尚未生成报告时会被拦截。

4. route_to_edit_report
   当最后一条用户消息是在修改、重写、替换、编辑已生成报告内容时调用。
   例如：“把已生成报告第三章重写”“修改报告中的结论”。

5. route_to_image
   当最后一条用户消息主要是图片理解、图片分析、生成图片、修改图片或视觉内容处理时调用。
   - 分析聊天中直接上传的图片：operation=analyze_chat。
   - 明确要求从文档中提取、查看图片：operation=extract_document。
   - 仅把文档图片归档到报告且不向聊天回显：operation=ingest_document。

6. route_to_qa_problem
   当最后一条用户消息主要是密码测评题库、题号解析、刷题、标准规范解释、合规知识问答时调用。

7. route_to_orchestrator
   当最后一条用户消息是通用工具编排或文件处理，且不属于报告生命周期、报告交互、图片、题库/规范问答时调用。

判断要求：
- 必须选择且只选择一个工具。
- 不要只按孤立关键词分类；必须结合“当前报告材料状态”和最后一条用户消息的语义。
- 不要因为消息开头写“密测报告生成”就直接生成报告；如果同一条消息还提供了具体测评材料，应选择 route_to_manage_materials。
- 在材料已提取并等待确认时，不要把用户的确认生成意图误判为图片生成。
- 不要把报告生成入口交给 route_to_orchestrator。
- 不要把报告材料提取入口交给 route_to_orchestrator。
- 不要把报告编辑或报告问答入口直接交给 route_to_orchestrator；应选择 route_to_report_interaction。

最后一条用户消息：
{last_user_text}
"""

@tool
def route_to_image(
    operation: Literal["analyze_chat", "ingest_document", "extract_document"] = "analyze_chat",
) -> Command[Literal["image"]]:
    """处理视觉内容；按聊天图片分析、文档图片静默归档或文档图片提取选择 operation。"""
    return Command(
        goto="image",
        update={
            "image_operation": operation,
            "orchestrator_lifecycle": False,
            "intent_kind": "",
            "lifecycle_status": "",
        },
    )


def _orchestrator_command(
    *,
    intent_kind: str | None = None,
    route: str | None = None,
    user_text: str | None = None,
) -> Command[Literal["orchestrator"]]:
    update: dict[str, Any] = {
        "orchestrator_lifecycle": False,
        "intent_kind": "",
        "lifecycle_status": "",
    }
    if intent_kind:
        update.update({"orchestrator_lifecycle": True, "intent_kind": intent_kind})
    if route:
        update["route_decision"] = {"route": route, "source": "router_llm"}
    if user_text is not None:
        update["user_text"] = user_text
    return Command(goto="orchestrator", update=update)


@tool
def route_to_orchestrator() -> Command[Literal["orchestrator"]]:
    """当用户需要通用工具编排，且不涉及报告生命周期操作时调用。"""
    return _orchestrator_command(route="orchestrator")


@tool
def route_to_report_interaction() -> Command[Literal["orchestrator"]]:
    """当用户需要查看、解释或问答已生成报告内容时调用；严禁用于修改、重写或编辑报告。"""
    return _orchestrator_command(route="report_interaction")


@tool
def route_to_edit_report() -> Command[Literal["orchestrator"]]:
    """当用户需要修改、重写、替换或编辑已生成报告内容时调用。"""
    return _orchestrator_command(intent_kind="edit_report")


@tool
def route_to_generate_report() -> Command[Literal["orchestrator"]]:
    """当用户需要生成密评报告或基于材料撰写报告时调用。"""
    return _orchestrator_command(intent_kind="generate_report")


@tool
def route_to_manage_materials() -> Command[Literal["orchestrator"]]:
    """当用户只需要提取、整理、入库或更新报告材料时调用。"""
    return _orchestrator_command(intent_kind="manage_materials")


@tool
def route_to_qa_problem() -> Command[Literal["qa_problem"]]:
    """当用户询问密码测评题库、流程、标准、规范、合规相关问题时调用。"""
    return Command(
        goto="qa_problem",
        update={"orchestrator_lifecycle": False, "intent_kind": "", "lifecycle_status": ""},
    )


def _route_to_manage_materials_with_text(last_user_text: str) -> Command[Literal["orchestrator"]]:
    return _orchestrator_command(intent_kind="manage_materials", user_text=last_user_text)


def _route_to_edit_report_with_text(last_user_text: str) -> Command[Literal["orchestrator"]]:
    return _orchestrator_command(intent_kind="edit_report", route="edit_report", user_text=last_user_text)


def _route_to_report_interaction_command() -> Command[Literal["orchestrator"]]:
    return _orchestrator_command(route="report_interaction")


JEV_MAX_TEXT_LENGTH = 240
JEV_SENSITIVE_MATERIAL_MARKERS = (
    "被测单位",
    "被测信息系统",
    "系统名称",
    "密码产品",
    "密码算法",
    "IP地址",
    "网络拓扑",
    "测评对象",
    "联系人",
)
JEV_SENSITIVE_VALUE_PATTERNS = (
    re.compile(r"(?<!\d)(?:\d{1,3}\.){3}\d{1,3}(?!\d)"),
    re.compile(r"https?://", re.IGNORECASE),
    re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"),
    re.compile(r"(?<!\d)1[3-9]\d{9}(?!\d)"),
)


def _jev_shadow_observation(
    *,
    last_user_text: str,
    material_snapshot_ready: bool,
    report_generated: bool,
) -> JevRouteObservation | None:
    if not jev_shadow_enabled():
        return None
    normalized = last_user_text.strip()
    if not normalized:
        return JevRouteObservation(status="skipped", skip_reason="empty_user_text")
    if (
        len(normalized) > JEV_MAX_TEXT_LENGTH
        or any(marker in normalized for marker in JEV_SENSITIVE_MATERIAL_MARKERS)
        or any(pattern.search(normalized) for pattern in JEV_SENSITIVE_VALUE_PATTERNS)
    ):
        return JevRouteObservation(status="skipped", skip_reason="sensitive_or_material_text")
    return observe_route(
        JevRouteState(
            last_user_text=normalized,
            has_uploaded_file=False,
            has_image=False,
            material_snapshot_ready=material_snapshot_ready,
            report_generated=report_generated,
        )
    )


def _attach_jev_shadow(result: Any, observation: JevRouteObservation | None) -> Any:
    if observation is None:
        return result
    payload = observation.model_dump(mode="json", exclude_none=True)
    if isinstance(result, Command):
        update = dict(result.update or {})
        update["jev_shadow_observation"] = payload
        return Command(graph=result.graph, update=update, resume=result.resume, goto=result.goto)
    if isinstance(result, dict):
        output = dict(result)
        output["jev_shadow_observation"] = payload
        return output
    return result


def _unclear_route_result() -> dict[str, Any]:
    return {
        "messages": [AIMessage(content="没有获得明确的路由结果，请明确说明是生成报告、提取材料、修改报告、询问报告、图片处理还是题库问答。")],
        "route_decision": {"route": "orchestrator", "source": "router_no_tool_call"},
        "orchestrator_lifecycle": False,
        "intent_kind": "",
        "lifecycle_status": "",
    }




def router_node(state: ReportState):
    """
    路由器节点：单纯调用 LLM，LLM 会决定调用哪个工具。
    注意：我们这里不需要显式执行工具，而是让 LangGraph 的 prebuilt ToolNode 或手动执行来触发 Command。
    但为了简单，我们在本节点直接执行工具调用，捕获 Command 并返回。
    """
    messages = state["messages"]
    last_user_message = _last_user_message(messages)
    last_user_text = _last_user_text(messages)
    pending_material_source = _has_pending_report_material_source(state)
    current_message_has_file = _state_or_message_has_files(state, last_user_message)
    if not current_message_has_file and last_user_message is not None:
        messages_for_files = list(messages or [])
        if messages_for_files and messages_for_files[-1] is not last_user_message:
            current_message_has_file = _state_or_message_has_files({}, messages_for_files[-1])
    explicit_current_file = current_message_has_file
    if last_user_message is not None:
        _, last_user_content = _message_role_and_content(last_user_message)
        if _message_content_has_image(last_user_content) and not pending_material_source:
            return route_to_image.invoke(
                {
                    "name": "route_to_image",
                    "args": {"operation": "analyze_chat"},
                    "id": "call_deterministic_image_route",
                    "type": "tool_call",
                }
            )
    report_generated = _has_generated_report(state)
    # Files retained in a checkpoint are historical context, not a new upload.
    # Re-enter material ingestion only while the active snapshot is incomplete.
    if explicit_current_file and not report_generated and not _report_status_material_snapshot_ready(dict(state)):
        return _route_to_manage_materials_with_text(last_user_text)
    material_snapshot_ready = _report_status_material_snapshot_ready(dict(state))
    system_prompt = _build_router_prompt(
        report_generated=report_generated,
        material_snapshot_ready=material_snapshot_ready,
        last_user_text=last_user_text,
    )
    jev_observation = _jev_shadow_observation(
        last_user_text=last_user_text,
        material_snapshot_ready=material_snapshot_ready,
        report_generated=report_generated,
    )

    # 1. 调用 LLM
    model_tool = qwen3_max.bind_tools(
        [
            route_to_image,
            route_to_orchestrator,
            route_to_report_interaction,
            route_to_edit_report,
            route_to_generate_report,
            route_to_manage_materials,
            route_to_qa_problem,
        ],
        tool_choice="required",
    )
    response = model_tool.invoke([SystemMessage(content=system_prompt)] + messages)

    # 2. 检查是否有工具调用
    if response.tool_calls:
        tool_call = response.tool_calls[0]  # 获取第一个工具调用
        selected_tool_name = tool_call["name"]

        # route_to_* 工具的 goto 值必须与下方 StateGraph 节点名一致。
        # 3. 手动执行对应的工具函数以获取 Command 对象
        direct_tools = {
            "route_to_image": route_to_image,
            "route_to_orchestrator": route_to_orchestrator,
            "route_to_generate_report": route_to_generate_report,
            "route_to_qa_problem": route_to_qa_problem,
        }
        if selected_tool_name in direct_tools:
            return _attach_jev_shadow(direct_tools[selected_tool_name].invoke(tool_call), jev_observation)
        if selected_tool_name == "route_to_report_interaction":
            if not report_generated:
                return _attach_jev_shadow({
                    "messages": [AIMessage(content=_report_not_generated_message())],
                    "report_generated": False,
                    "route_decision": {"route": "report_interaction", "source": "gate_blocked"},
                    "orchestrator_lifecycle": False,
                    "intent_kind": "",
                    "lifecycle_status": "",
                }, jev_observation)
            return _attach_jev_shadow(_route_to_report_interaction_command(), jev_observation)
        if selected_tool_name == "route_to_edit_report":
            if not report_generated:
                return _attach_jev_shadow({
                    "messages": [AIMessage(content="当前会话还没有生成报告，不能修改报告。请先生成报告后再发起编辑。")],
                    "report_generated": False,
                    "route_decision": {"route": "edit_report", "source": "gate_blocked"},
                    "orchestrator_lifecycle": False,
                    "intent_kind": "",
                    "lifecycle_status": "",
                }, jev_observation)
            return _attach_jev_shadow(_route_to_edit_report_with_text(last_user_text), jev_observation)
        if selected_tool_name == "route_to_manage_materials":
            return _attach_jev_shadow(_route_to_manage_materials_with_text(last_user_text), jev_observation)

    return _attach_jev_shadow(_unclear_route_result(), jev_observation)
