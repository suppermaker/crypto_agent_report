from __future__ import annotations

import json
import re
from typing import Any

from langchain.agents.middleware.types import AgentMiddleware, ToolCallRequest
from langchain_core.messages import ToolMessage
from langgraph.types import Command


class VulnScanTodoStageDescriberMiddleware(AgentMiddleware):
    """
    Make the frontend "think" panel more informative by expanding each stage's
    todo content with a short description.

    Why middleware (not prompt-only)?
    - The frontend only renders `todos[*].content` when `write_todos` runs.
    - LLM output for todos can drift; middleware ensures stable UX.
    """

    # Todo stage titles are typically single-line; once we append our first-person
    # description (contains "我会"), keep it idempotent across updates.
    _ALREADY_DECORATED_MARKER = "我会"

    _INTERNAL_TOOL_NAMES = (
        "preprocess_solidity_source",
        "syntax_check_docker",
        "gptscan_docker_scan",
        "fuzz_test_docker",
        "llm_basic_vuln_check",
        "build_unified_report",
    )

    _PARENS_PATTERNS = (
        re.compile(r"（([^）]*)）"),
        re.compile(r"\(([^)]*)\)"),
    )

    def _sanitize_stage_label(self, text: str) -> str:
        value = (text or "").strip()
        if not value:
            return text

        for tool_name in self._INTERNAL_TOOL_NAMES:
            value = re.sub(
                rf"`?{re.escape(tool_name)}`?",
                "",
                value,
                flags=re.IGNORECASE,
            )
        value = re.sub(
            r"\breturn_logs\s*=\s*(?:true|false)\b",
            "",
            value,
            flags=re.IGNORECASE,
        )

        lines = value.splitlines()
        if not lines:
            return text

        first = (lines[0] or "").strip()
        if not first:
            return text

        sanitized = first

        def sanitize_inner(inner: str) -> str:
            value = (inner or "").strip()
            if not value:
                return ""
            value = re.sub(
                r"[，,]?\s*调用\b.*$",
                "",
                value,
                flags=re.IGNORECASE,
            )
            value = value.replace("调用", "")
            value = re.sub(r"[`]+", "", value)
            value = re.sub(r"[\s，,;；]+", " ", value).strip()
            value = value.strip(" ，,;；")
            return value

        for pat in self._PARENS_PATTERNS:
            def paren_repl(m: re.Match[str]) -> str:
                inner = sanitize_inner(m.group(1))
                if not inner:
                    return ""
                return f"{m.group(0)[0]}{inner}{m.group(0)[-1]}"

            sanitized = pat.sub(paren_repl, sanitized)

        sanitized = re.sub(r"\s{2,}", " ", sanitized).strip()
        if sanitized:
            lines[0] = sanitized
            return "\n".join(lines).strip()
        return text

    def _decorate(self, content: str) -> str:
        text = self._sanitize_stage_label((content or "").strip())
        if not text:
            return text
        # Idempotency: avoid appending descriptions repeatedly.
        if self._ALREADY_DECORATED_MARKER in text:
            return text

        low = text.lower()

        def append(desc: str) -> str:
            return f"{text}\n{desc}".strip()

        if "preprocess_solidity_source" in low or "预处理" in text:
            return append(
                "我会先从用户输入中提取/补全 Solidity 源码，必要时自动补齐 pragma 与临时合约外壳，"
                "确保后续工具链拿到稳定、可分析的统一输入。"
            )
        if "syntax_check_docker" in low or "语法检查" in text:
            return append(
                "接下来我会用 solc 做语法/编译检查，先排除基础语法错误；如果这里失败，我会直接返回报错并停止后续检测，"
                "避免产生误导性的漏洞结论。"
            )
        if "gptscan_docker_scan" in low or "规则检测" in text:
            return append(
                "然后我会进行静态规则扫描，快速捕获常见漏洞模式与高风险代码片段，并输出严重度与定位信息，"
                "作为后续模糊测试与人工审计的基线。"
            )
        if "fuzz_test_docker" in low or "模糊测试" in text:
            return append(
                "随后我会使用 Foundry/forge 进行模糊测试，通过大量随机输入尝试触发异常/断言失败，"
                "从行为层面验证潜在漏洞是否真的可被触发。"
            )
        if "llm_basic_vuln_check" in low or "基础漏洞检测" in text:
            return append(
                "同时我会用 LLM 对 10 类基础漏洞做快速判定，作为补充信号；该阶段可能存在误报/漏报，"
                "会与规则扫描和 fuzz 结果一起综合评估。"
            )
        if "build_unified_report" in low or "生成综合报告" in text or "综合报告" in text:
            return append(
                "最后我会把语法检查、规则扫描、模糊测试与 LLM 结论合并成一份可读的综合报告，"
                "给出风险概览、定位线索与修复建议，便于你直接采取行动。"
            )
        return text

    def _rewrite_write_todos_call(self, request: ToolCallRequest) -> ToolCallRequest:
        tool_call = request.tool_call or {}
        if tool_call.get("name") != "write_todos":
            return request

        args: Any = tool_call.get("args")
        if isinstance(args, str):
            try:
                args = json.loads(args)
            except Exception:
                return request

        if not isinstance(args, dict):
            return request

        todos: Any = args.get("todos")
        if isinstance(todos, dict) and "todos" in todos:
            todos = todos.get("todos")
        if isinstance(todos, str):
            try:
                todos = json.loads(todos)
            except Exception:
                return request
        if not isinstance(todos, list):
            return request

        out_todos: list[dict[str, Any]] = []
        for item in todos:
            if not isinstance(item, dict):
                continue
            title = item.get("title")
            sanitized_title = (
                self._sanitize_stage_label(title) if isinstance(title, str) else None
            )

            content = item.get("content")
            if not isinstance(content, str) or not content.strip():
                if isinstance(sanitized_title, str) and sanitized_title.strip():
                    content = sanitized_title
            if not isinstance(content, str):
                content = str(content or "")

            new_item = dict(item)
            if isinstance(sanitized_title, str) and sanitized_title.strip():
                new_item["title"] = sanitized_title
            new_item["content"] = self._decorate(content)
            out_todos.append(new_item)

        new_tool_call = dict(tool_call)
        new_tool_call["args"] = {**args, "todos": out_todos}
        return request.override(tool_call=new_tool_call)

    def wrap_tool_call(
        self, request: ToolCallRequest, handler
    ) -> ToolMessage | Command:
        return handler(self._rewrite_write_todos_call(request))

    async def awrap_tool_call(
        self, request: ToolCallRequest, handler
    ) -> ToolMessage | Command:
        return await handler(self._rewrite_write_todos_call(request))
