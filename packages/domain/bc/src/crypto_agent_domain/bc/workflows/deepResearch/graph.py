
from __future__ import annotations

import io
import sys
from contextlib import contextmanager
from typing import Iterator, TextIO

from deepagents import CompiledSubAgent
from langchain_core.messages import AIMessage
from langchain_core.runnables import RunnableLambda

from crypto_agent_domain.bc.workflows.deepResearch.live_output import (
    begin_thinking,
    emit_line,
    end_thinking,
)

from crypto_agent_domain.bc.workflows.deepResearch.runner import (
    render_research_report,
    run_research_state,
)


def _extract_latest_user_text(inputs: dict) -> str:
    messages = inputs.get("messages") or []

    def _coerce_text(value: object) -> str:
        if value is None:
            return ""
        if isinstance(value, str):
            return value
        # OpenAI-style content parts: [{"type":"text","text":"..."}]
        if isinstance(value, list):
            parts: list[str] = []
            for x in value:
                if x is None:
                    continue
                if isinstance(x, str):
                    parts.append(x)
                    continue
                if isinstance(x, dict):
                    txt = x.get("text") or x.get("content")
                    if isinstance(txt, str) and txt:
                        parts.append(txt)
                    continue
                txt = getattr(x, "text", None) or getattr(x, "content", None)
                if isinstance(txt, str) and txt:
                    parts.append(txt)
            return " ".join(parts).strip()
        if isinstance(value, dict):
            txt = value.get("text") or value.get("content")
            if isinstance(txt, str):
                return txt
            return " ".join([str(v) for v in value.values() if v is not None]).strip()
        return str(value)

    # messages can be dicts or LangChain Message objects; be defensive.
    for m in reversed(messages):
        try:
            role = getattr(m, "type", None) or getattr(m, "role", None) or m.get("role")
        except Exception:
            role = None
        if str(role).lower() in {"human", "user"}:
            try:
                if hasattr(m, "content"):
                    return _coerce_text(getattr(m, "content", None))
                if isinstance(m, dict):
                    return _coerce_text(m.get("content"))
                return _coerce_text(m)
            except Exception:
                return ""
    return ""


class _TeeTextIO(io.TextIOBase):
    def __init__(self, primary: TextIO, capture: io.StringIO) -> None:
        self._primary = primary
        self._capture = capture

    def write(self, s: str) -> int:  # type: ignore[override]
        if s:
            try:
                self._capture.write(s)
            except Exception:
                pass
        return self._primary.write(s)

    def flush(self) -> None:  # type: ignore[override]
        try:
            self._capture.flush()
        except Exception:
            pass
        try:
            self._primary.flush()
        except Exception:
            pass

    def isatty(self) -> bool:  # type: ignore[override]
        try:
            return bool(self._primary.isatty())
        except Exception:
            return False

    def fileno(self) -> int:  # type: ignore[override]
        return self._primary.fileno()

    @property
    def encoding(self) -> str | None:  # type: ignore[override]
        return getattr(self._primary, "encoding", None)


@contextmanager
def _capture_stdio_tee() -> Iterator[io.StringIO]:
    buf = io.StringIO()
    old_stdout = sys.stdout
    old_stderr = sys.stderr
    sys.stdout = _TeeTextIO(old_stdout, buf)
    sys.stderr = _TeeTextIO(old_stderr, buf)
    try:
        yield buf
    finally:
        sys.stdout = old_stdout
        sys.stderr = old_stderr


def _compose_frontend_output(*, backend_stdout: str, report: str) -> str:
    """
    Combine backend (stdout) output with the final report for frontend display.

    Requirement:
    - Keep the `======== 研究结论 ========` section as-is (from `report`).
    - Everything else should follow backend formatting (stdout logs).
    """
    backend_stdout = (backend_stdout or "").replace("\r\n", "\n").replace("\r", "\n")
    report = (report or "").replace("\r\n", "\n").replace("\r", "\n")

    # Avoid duplicating the conclusion section if it ever appears in stdout.
    marker = "======== 研究结论 ========"
    idx = backend_stdout.find(marker)
    if idx != -1:
        backend_stdout = backend_stdout[:idx]

    backend_stdout = backend_stdout.strip()
    report = report.strip()

    if backend_stdout and report:
        return backend_stdout + "\n\n" + report
    return report or backend_stdout


def _emit_multiline(text: str) -> None:
    normalized = (text or "").replace("\r\n", "\n").replace("\r", "\n")
    # Preserve blank lines: split on literal '\n' instead of splitlines().
    for line in normalized.split("\n"):
        emit_line(line)


def _research_runnable(inputs: dict) -> dict:
    task = _extract_latest_user_text(inputs).strip()
    if not task:
        return {"messages": [AIMessage(content="未检测到研究问题（user message 为空）。")]}

    max_iterations = inputs.get("max_iterations")
    if not isinstance(max_iterations, int) or max_iterations < 0:
        max_iterations = 2

    thinking_ended = False

    def _end_thinking_once() -> None:
        nonlocal thinking_ended
        if thinking_ended:
            return
        thinking_ended = True
        end_thinking()

    begin_thinking()
    with _capture_stdio_tee() as buf:
        state = run_research_state(
            task,
            max_iterations=max_iterations,
            before_finalizer=_end_thinking_once,
        )
        backend_stdout = buf.getvalue()
    _end_thinking_once()

    # The finalizer streams the conclusion outside of thinking, so we don't emit it again here.
    #
    # However, we still return the rendered report as the tool/subagent output so upstream
    # middleware (e.g. bc_agent passthrough middleware) can detect that deepResearch has
    # produced a report and suppress any additional LLM-generated "extra report" output.
    report = render_research_report(state)
    _ = _compose_frontend_output(backend_stdout=backend_stdout, report=report)
    return {"messages": [AIMessage(content=report)]}


research_agent = CompiledSubAgent(
    name="block_chain research Agent",
    description="对区块链问题进行证据驱动的检索-初步结论-对抗-验证-反思并输出研究结论",
    runnable=RunnableLambda(_research_runnable),
)
