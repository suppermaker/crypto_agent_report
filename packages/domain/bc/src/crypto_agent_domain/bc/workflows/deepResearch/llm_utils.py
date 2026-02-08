from __future__ import annotations

import sys
import time
from typing import Any, Callable, Iterable, List, Optional

from langchain_core.messages import HumanMessage

from crypto_agent_domain.bc.workflows.deepResearch.live_output import emit_text


def _coerce_chunk_text(chunk: object) -> str:
    if chunk is None:
        return ""
    # Common LangChain chunk shapes:
    # - BaseMessageChunk with `.content`
    # - ChatGenerationChunk with `.message.content`
    try:
        content = getattr(chunk, "content", None)
        if isinstance(content, str):
            return content
    except Exception:
        pass
    try:
        message = getattr(chunk, "message", None)
        content = getattr(message, "content", None)
        if isinstance(content, str):
            return content
    except Exception:
        pass
    return ""


def safe_chat_text(
    *,
    client: Any,
    prompt: str,
    stream_to_frontend: bool,
    stream_to_stdout: bool = False,
    sanitize_prompt: Callable[[str], str] | None = None,
    build_safe_prompt: Callable[[str], str] | None = None,
    stop_token: str | None = None,
    max_retries: int = 3,
) -> str:
    """Call a LangChain chat model without leaking its raw output to upstream event relays.

    Why:
    - The backend streams **all** `on_chat_model_stream` tokens to the frontend.
    - deepResearch uses some JSON-output prompts (evidence/verdict/synthesis); streaming them
      directly causes the frontend to display raw JSON.

    Approach:
    - Always run the model with `callbacks=[]` so its tokens are NOT forwarded upstream.
    - If `stream_to_frontend=True`, re-stream the *same* text ourselves via `content::custom`.
    """

    def _is_transient_network_error(exc: Exception) -> bool:
        name = exc.__class__.__name__
        msg = str(exc).lower()
        if name in {"APIConnectionError", "RemoteProtocolError", "ReadError", "ConnectError"}:
            return True
        if "incomplete chunked read" in msg:
            return True
        if "peer closed connection" in msg:
            return True
        if "connection reset" in msg:
            return True
        return False

    def _configured(stream: bool) -> Any:
        active = client
        try:
            if hasattr(active, "bind"):
                # ChatLiteLLM uses `stream` to toggle streaming behavior.
                if stop_token:
                    active = active.bind(stream=stream, stop=[stop_token])
                else:
                    active = active.bind(stream=stream)
        except Exception:
            pass
        try:
            if hasattr(active, "with_config"):
                active = active.with_config({"callbacks": []})
        except Exception:
            pass
        return active

    safe_prompt_used = False
    last_exc: Exception | None = None
    for attempt in range(max_retries):
        try:
            text = sanitize_prompt(prompt) if sanitize_prompt else prompt
            msg = HumanMessage(content=text)

            if stream_to_frontend:
                out_parts: List[str] = []
                buffered = ""
                for chunk in _configured(True).stream([msg]):
                    part = _coerce_chunk_text(chunk)
                    if not part:
                        continue
                    buffered += part
                    if stop_token and stop_token in buffered:
                        before, _sep, _after = buffered.partition(stop_token)
                        if before:
                            out_parts.append(before)
                            if stream_to_stdout:
                                try:
                                    sys.stdout.write(before)
                                    sys.stdout.flush()
                                except Exception:
                                    pass
                            emit_text(before)
                        buffered = ""
                        break

                    # Flush buffered chunks regularly to avoid building up too much memory.
                    if len(buffered) >= 64:
                        out_parts.append(buffered)
                        if stream_to_stdout:
                            try:
                                sys.stdout.write(buffered)
                                sys.stdout.flush()
                            except Exception:
                                pass
                        emit_text(buffered)
                        buffered = ""

                if buffered:
                    out_parts.append(buffered)
                    if stream_to_stdout:
                        try:
                            sys.stdout.write(buffered)
                            sys.stdout.flush()
                        except Exception:
                            pass
                    emit_text(buffered)

                return "".join(out_parts)

            # Non-streaming: prefer invoke(), fallback to stream-collect if provider misbehaves.
            try:
                resp = _configured(False).invoke([msg])
                content = getattr(resp, "content", None)
                return content if isinstance(content, str) else str(resp)
            except Exception:
                out_parts = []
                for chunk in _configured(True).stream([msg]):
                    part = _coerce_chunk_text(chunk)
                    if part:
                        out_parts.append(part)
                return "".join(out_parts)
        except Exception as exc:
            last_exc = exc
            if build_safe_prompt and ("1301" in str(exc)) and not safe_prompt_used:
                prompt = build_safe_prompt(prompt)
                safe_prompt_used = True
                continue
            if _is_transient_network_error(exc) and attempt < max_retries - 1:
                time.sleep(0.4 * (2**attempt))
                continue
            break

    if last_exc is not None:
        raise last_exc
    raise RuntimeError("safe_chat_text failed without an exception")
