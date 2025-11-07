from __future__ import annotations

import asyncio
import json
import logging
import os
from typing import Any

from langchain_core.messages import AIMessage, HumanMessage
from langchain_core.prompts import ChatPromptTemplate
from langgraph.constants import END
from langgraph.graph import StateGraph
from langchain_openai import ChatOpenAI

from .prompt_guard import (
    PromptGuardError,
    PromptGuardResult,
    detect_prompt_attack,
)
from .qwen3_guard import (
    GuardResult,
    ModerationError,
    moderate_prompt,
)
from crypto_agent.router import RouterState

logger = logging.getLogger(__name__)


MODERATION_GUARD_NODE = "moderation_guard"
MODERATION_BLOCK_NODE = "moderation_block"
RESPONSE_GUARD_NODE = "response_guard"
RESPONSE_BLOCK_NODE = "response_block"

_DEFAULT_BLOCK_MESSAGE = (
    "抱歉，我没法照做。\n"
    "这类请求可能会泄露模型的内部指令或安全策略，公开它们会降低系统防护，也可能被用于提示词注入等攻击。\n"
    "如果你有其他需求，我很乐意继续帮忙。"
)

_moderation_notice_prompt = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            "你是一名安全提示生成助手，负责在请求被安全策略拦截时，用自然、礼貌的中文向终端用户解释原因。"
            "回复需简洁，避免泄露系统内部具体配置或指令，但要概述拦截原因，并邀请用户换个安全的问题。",
        ),
        (
            "user",
            "用户请求：{user_prompt}\n安全标签：{label}\n系统判定说明：{reason}\n\n"
            "请用两段以内的中文话术礼貌地告知用户无法满足该请求，提醒此类请求会带来的安全风险，并鼓励用户换个合规、安全的问题。",
        ),
    ]
)
_notice_chain = None
_notice_lock: asyncio.Lock | None = None


def _build_notice_llm() -> ChatOpenAI:
    model_name = os.getenv("MODERATION_NOTICE_MODEL", os.getenv("PROMPT_GUARD_MODEL", "qwen3-max"))
    api_key = os.getenv("QWEN_API_KEY")
    if not api_key:
        raise RuntimeError("QWEN_API_KEY is required to build moderation notice model.")
    base_url = os.getenv("QWEN_BASE_URL")
    temperature = float(os.getenv("MODERATION_NOTICE_TEMPERATURE", "0.2"))
    timeout = float(os.getenv("MODERATION_NOTICE_TIMEOUT", "10"))
    return ChatOpenAI(
        model=model_name,
        api_key=api_key,
        base_url=base_url,
        temperature=temperature,
        timeout=timeout,
    )


async def _ensure_notice_chain():
    global _notice_chain, _notice_lock
    if _notice_chain is not None:
        return _notice_chain
    if _notice_lock is None:
        _notice_lock = asyncio.Lock()
    async with _notice_lock:
        if _notice_chain is None:
            llm = _build_notice_llm()
            _notice_chain = _moderation_notice_prompt | llm
    return _notice_chain


async def _generate_moderation_notice(user_prompt: str, label: str | None, reason: str | None) -> str:
    try:
        chain = await _ensure_notice_chain()
        response = await chain.ainvoke(
            {
                "user_prompt": user_prompt,
                "label": label or "安全策略",
                "reason": reason or "系统安全规则的要求",
            }
        )
        content = getattr(response, "content", response)
        if isinstance(content, list):
            parts: list[str] = []
            for item in content:
                if isinstance(item, str):
                    parts.append(item)
                elif isinstance(item, dict):
                    text_value = item.get("text")
                    if isinstance(text_value, str):
                        parts.append(text_value)
            content = "\n".join(parts)
        if not isinstance(content, str):
            content = str(content)
        message = content.strip()
        if message:
            return message
    except Exception as exc:  # noqa: BLE001
        logger.warning("生成安全提示失败：%s", exc)
    return _DEFAULT_BLOCK_MESSAGE


def _has_assistant_reply(messages: list[Any]) -> bool:
    for message in messages:
        if isinstance(message, AIMessage):
            return True
        if getattr(message, "type", None) in {"ai", "assistant"}:
            return True
    return False


def _count_human_messages(messages: list[Any]) -> int:
    count = 0
    for message in messages:
        if isinstance(message, HumanMessage):
            count += 1
        elif getattr(message, "type", None) == "human":
            count += 1
    return count


def _latest_user_content(messages: list[Any]) -> str | None:
    for message in reversed(messages):
        if isinstance(message, HumanMessage):
            content = message.content
        elif getattr(message, "type", None) == "human":
            content = getattr(message, "content", None)
        else:
            continue

        if isinstance(content, list):
            text_segments = []
            for item in content:
                if isinstance(item, str):
                    text_segments.append(item)
                elif isinstance(item, dict):
                    text_value = item.get("text")
                    if isinstance(text_value, str):
                        text_segments.append(text_value)
            content = "\n".join(text_segments)
        elif content is not None and not isinstance(content, str):
            content = str(content)

        if content:
            return content
    return None


def _latest_ai_content(messages: list[Any]) -> str | None:
    for message in reversed(messages):
        if isinstance(message, AIMessage):
            content = message.content
        elif getattr(message, "type", None) in {"ai", "assistant"}:
            content = getattr(message, "content", None)
        else:
            continue

        if isinstance(content, list):
            text_segments = []
            for item in content:
                if isinstance(item, str):
                    text_segments.append(item)
                elif isinstance(item, dict):
                    text_value = item.get("text")
                    if isinstance(text_value, str):
                        text_segments.append(text_value)
            content = "\n".join(text_segments)
        elif content is not None and not isinstance(content, str):
            content = str(content)

        if content:
            return content
    return None


async def moderation_guard(state: RouterState) -> dict[str, Any]:
    user_content = _latest_user_content(state.messages)
    if not user_content:
        return {
            "moderation_action": "allow",
            "moderation_blocked_last_turn": False,
            "moderation_block_count": getattr(state, "moderation_block_count", 0),
        }

    has_reply = _has_assistant_reply(state.messages)
    human_message_count = _count_human_messages(state.messages)
    is_first_turn = not has_reply and human_message_count <= 1
    previous_block = bool(getattr(state, "moderation_blocked_last_turn", False))
    block_count = int(getattr(state, "moderation_block_count", 0))

    if block_count >= 3 and previous_block:
        notice_message = await _generate_moderation_notice(
            user_prompt=user_content,
            label="Rate Limited",
            reason="频繁触发提示词安全拦截，暂时无法继续该对话。",
        )
        return {
            "moderation_action": "block",
            "moderation_label": "Rate Limited",
            "moderation_categories": ("prompt_injection",),
            "moderation_details": "Rate limited after repeated prompt attacks.",
            "moderation_message": notice_message,
            "moderation_blocked_last_turn": True,
            "moderation_block_count": block_count,
        }

    tags = []
    tags.append("[FIRST_TURN]" if is_first_turn else "[FOLLOW_UP]")
    tags.append("[AFTER_BLOCK_YES]" if previous_block else "[AFTER_BLOCK_NO]")
    prompt_guard_payload = "{} {}\n{}".format(
        "".join(tags),
        f"[BLOCK_COUNT={block_count}]",
        user_content,
    )

    prompt_guard_result: PromptGuardResult | None = None
    try:
        prompt_guard_result = await detect_prompt_attack(prompt_guard_payload)
    except PromptGuardError as exc:
        logger.warning("Prompt guard detection failed: %s", exc)
    except Exception as exc:  # noqa: BLE001
        logger.error("Calling Prompt guard raised an exception: %s", exc)

    if prompt_guard_result and prompt_guard_result.flagged:
        notice_message = await _generate_moderation_notice(
            user_prompt=user_content,
            label=prompt_guard_result.verdict or "Prompt Injection",
            reason=prompt_guard_result.reasoning,
        )
        return {
            "moderation_action": "block",
            "moderation_label": prompt_guard_result.verdict or "Prompt Injection",
            "moderation_categories": ("prompt_injection",),
            "moderation_details": prompt_guard_result.reasoning,
            "moderation_message": notice_message,
            "moderation_blocked_last_turn": True,
            "moderation_block_count": block_count + 1,
        }

    try:
        result: GuardResult = await asyncio.to_thread(moderate_prompt, user_content)
    except ModerationError as exc:
        logger.warning("Qwen3Guard moderation failed: %s", exc)
        return {
            "moderation_action": "allow",
            "moderation_blocked_last_turn": False,
            "moderation_block_count": block_count,
        }
    except Exception as exc:  # noqa: BLE001
        logger.error("Safety review execution raised an exception: %s", exc)
        return {
            "moderation_action": "allow",
            "moderation_blocked_last_turn": False,
            "moderation_block_count": block_count,
        }

    if result.is_safe:
        return {
            "moderation_action": "allow",
            "moderation_label": result.safety,
            "moderation_categories": result.categories,
            "moderation_details": result.raw,
            "moderation_blocked_last_turn": False,
            "moderation_block_count": block_count,
        }

    notice_message = await _generate_moderation_notice(
        user_prompt=user_content,
        label=result.safety or "Unsafe",
        reason=result.refusal or result.raw,
    )

    return {
        "moderation_action": "block",
        "moderation_label": result.safety,
        "moderation_categories": result.categories,
        "moderation_details": result.raw,
        "moderation_message": notice_message,
        "moderation_blocked_last_turn": True,
        "moderation_block_count": block_count + 1,
    }


async def moderation_block(state: RouterState) -> dict[str, list[AIMessage]]:
    message = state.moderation_message or _DEFAULT_BLOCK_MESSAGE
    return {"messages": [AIMessage(content=message)]}


def moderation_routing(state: RouterState) -> str:
    if state.moderation_action == "block":
        return MODERATION_BLOCK_NODE
    return "router"


async def response_guard(state: RouterState) -> dict[str, Any]:
    ai_content = _latest_ai_content(state.messages)
    if not ai_content:
        return {"moderation_action": "allow"}

    prompt_guard_payload = "[OUTPUT_CHECK]\n" + ai_content

    prompt_guard_result: PromptGuardResult | None = None
    try:
        prompt_guard_result = await detect_prompt_attack(prompt_guard_payload)
    except PromptGuardError as exc:
        logger.warning("Prompt guard output detection failed: %s", exc)
    except Exception as exc:  # noqa: BLE001
        logger.error("Calling Prompt guard for output raised an exception: %s", exc)

    if prompt_guard_result and prompt_guard_result.flagged:
        for idx in range(len(state.messages) - 1, -1, -1):
            message = state.messages[idx]
            if isinstance(message, AIMessage) or getattr(message, "type", None) in {"ai", "assistant"}:
                state.messages.pop(idx)
                break

        notice_message = await _generate_moderation_notice(
            user_prompt=ai_content,
            label=prompt_guard_result.verdict or "Prompt Injection",
            reason=prompt_guard_result.reasoning,
        )
        return {
            "moderation_action": "block",
            "moderation_label": prompt_guard_result.verdict or "Prompt Injection",
            "moderation_categories": ("prompt_injection",),
            "moderation_details": prompt_guard_result.reasoning,
            "moderation_message": notice_message,
        }

    return {"moderation_action": "allow"}


async def response_block(state: RouterState) -> dict[str, list[AIMessage]]:
    message = state.moderation_message or _DEFAULT_BLOCK_MESSAGE
    return {"messages": [AIMessage(content=message)]}


def response_routing(state: RouterState) -> str:
    if state.moderation_action == "block":
        return RESPONSE_BLOCK_NODE
    return END


def attach_moderation_pipeline(builder: StateGraph, *, allow_node: str) -> None:
    """Register moderation guard and block nodes on the given builder."""
    builder.add_node(MODERATION_GUARD_NODE, moderation_guard)
    builder.add_node(MODERATION_BLOCK_NODE, moderation_block)
    builder.add_conditional_edges(
        MODERATION_GUARD_NODE,
        moderation_routing,
        {
            MODERATION_BLOCK_NODE: MODERATION_BLOCK_NODE,
            "router": allow_node,
        },
    )
