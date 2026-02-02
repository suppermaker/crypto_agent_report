from langchain.tools import tool
from langchain_core.messages import RemoveMessage
from langgraph.graph.message import REMOVE_ALL_MESSAGES
from langgraph.prebuilt import InjectedState
from langgraph.types import Command
from typing import Literal, Annotated
import re


_NEGATIVE_CONFIRM_PATTERN = re.compile(
    r"(不|别|不要|暂不|先不|不必|无需|不需要|不想).{0,6}(确认|继续|进入|生成|规划|代码|实现)"
)
_PLANNING_CONFIRM_PATTERNS = (
    re.compile(r"(确认|请|开始|进入|继续|同意).{0,6}(规划|下一步)"),
    re.compile(r"进入规划"),
    re.compile(r"开始规划"),
    re.compile(r"继续规划"),
    re.compile(r"确认进入规划"),
    re.compile(r"确认下一步"),
    re.compile(r"生成代码"),
    re.compile(r"开始生成"),
    re.compile(r"进入实现"),
)


def _is_user_message(message) -> bool:
    if isinstance(message, dict):
        return message.get("role") in {"user", "human"}
    if getattr(message, "type", None) == "human":
        return True
    return getattr(message, "role", None) == "user"


def _latest_user_text(messages: list) -> str:
    for message in reversed(messages or []):
        if _is_user_message(message):
            if isinstance(message, dict):
                return message.get("content", "") or ""
            return getattr(message, "content", "") or ""
    return ""


def _sanitize_messages(raw_messages: list) -> list:
    filtered_messages = []
    for msg in raw_messages:
        if isinstance(msg, dict) and msg.get("role") == "tool":
            continue
        if getattr(msg, "type", None) == "tool" or getattr(msg, "role", None) == "tool":
            continue
        if hasattr(msg, "tool_calls") and msg.tool_calls:
            content = getattr(msg, "content", "") or ""
            if content:
                filtered_messages.append({"role": "assistant", "content": content})
            continue
        if isinstance(msg, dict) and msg.get("tool_calls"):
            content = msg.get("content", "") or ""
            role = msg.get("role", "assistant")
            if content:
                filtered_messages.append({"role": role, "content": content})
            continue
        filtered_messages.append(msg)
    return filtered_messages


def _is_explicit_planning_confirmation(text: str) -> bool:
    if not text:
        return False
    if _NEGATIVE_CONFIRM_PATTERN.search(text):
        return False
    return any(pattern.search(text) for pattern in _PLANNING_CONFIRM_PATTERNS)


@tool
def transfer_to_planning_agent(
    state: Annotated[dict, InjectedState],
) -> Command[Literal["pre_planning_recall", "advisor_agent"]]:
    """Transfer control to the planning agent after advisor has given suggestions.
    The advisor should collect user's confirmation and any additional details, then invoke this tool.
    """

    raw_messages = state.get("messages", []) if state else []
    user_text = _latest_user_text(raw_messages)
    filtered_messages = _sanitize_messages(raw_messages)

    if not _is_explicit_planning_confirmation(user_text):
        guard_message = {
            "role": "system",
            "content": "用户尚未明确确认进入规划阶段，请继续在顾问阶段沟通并征询确认。",
        }
        return Command(
            goto="advisor",
            update={
                "messages": [RemoveMessage(id=REMOVE_ALL_MESSAGES), *filtered_messages, guard_message],
                "phase": "advisor",
            },
            graph=Command.PARENT,
        )

    return Command(
        goto="planning",
        update={
            "messages": [RemoveMessage(id=REMOVE_ALL_MESSAGES), *filtered_messages],
            "phase": "planning",
        },
        graph=Command.PARENT,
    )
