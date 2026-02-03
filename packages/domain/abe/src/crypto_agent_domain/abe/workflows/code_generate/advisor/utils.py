from typing import TypedDict, Annotated, Literal
from langgraph.types import Command

_PLANNING_MARKERS = (
    "默认配置模板",
    "是否需要对该模板进行调整",
    "输入格式",
    "输出格式",
)


def _message_text(message) -> str:
    if isinstance(message, dict):
        return message.get("content", "") or ""
    return getattr(message, "content", "") or ""


def _latest_user_text(messages: list) -> str:
    for message in reversed(messages or []):
        if isinstance(message, dict):
            role = message.get("role")
            if role in {"user", "human"}:
                return message.get("content", "") or ""
        message_type = getattr(message, "type", None)
        if message_type == "human":
            return getattr(message, "content", "") or ""
        message_role = getattr(message, "role", None)
        if message_role == "user":
            return getattr(message, "content", "") or ""
    return ""


def _is_user_message(message) -> bool:
    if isinstance(message, dict):
        return message.get("role") in {"user", "human"}
    if getattr(message, "type", None) == "human":
        return True
    return getattr(message, "role", None) == "user"


def _has_recall_context(messages: list) -> bool:
    last_user_index = -1
    for index in range(len(messages) - 1, -1, -1):
        if _is_user_message(messages[index]):
            last_user_index = index
            break
    if last_user_index == -1:
        return False
    for message in messages[last_user_index + 1:]:
        if "RECALL_CONTEXT:" in _message_text(message):
            return True
    return False


def _infer_phase_from_messages(messages: list) -> str | None:
    if not messages:
        return None
    recent_text = " ".join(_message_text(msg) for msg in messages[-6:])
    if not recent_text:
        return None
    if any(marker in recent_text for marker in _PLANNING_MARKERS):
        return "planning"
    if ("CP-ABE" in recent_text or "KP-ABE" in recent_text or "Multi-Authority" in recent_text) and (
        "输入格式" in recent_text or "输出格式" in recent_text
    ):
        return "planning"
    return None


def pre_planning_recall(state: State) -> Command[Literal["planning_agent"]]:
    messages = state.get("messages", [])
    if _has_recall_context(messages):
        return Command(goto="planning_agent")

    keywords = _latest_user_text(messages)
    if not keywords:
        recent_text = " ".join(_message_text(msg) for msg in messages[-3:])
        keywords = recent_text.strip()

    if not keywords:
        return Command(goto="planning_agent")

    recall_result = recall.invoke({"keywords": keywords})
    recall_message = {
        "role": "system",
        "content": f"RECALL_CONTEXT:\n{recall_result}",
    }
    return Command(
        goto="planning_agent",
        update={
            "messages": [recall_message],
            "phase": "planning",
        },
    )


def phase_router(state: State) -> Command[Literal["advisor_agent", "planning_agent", "coding_agent"]]:
    phase = state.get("phase")
    if phase == "planning":
        return Command(goto="pre_planning_recall")
    if phase == "coding":
        return Command(goto="coding_agent")

    inferred_phase = _infer_phase_from_messages(state.get("messages", []))
    if inferred_phase == "planning":
        return Command(goto="pre_planning_recall", update={"phase": "planning"})
    return Command(goto="advisor_agent")