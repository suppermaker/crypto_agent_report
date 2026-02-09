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

    _STAGE_SPECS: dict[int, dict[str, str]] = {
        1: {
            "title": "预处理（提取/补全源码）",
            "desc": (
                "我会从用户输入中提取并补全 Solidity 源码，必要时补齐 `pragma` 与临时合约外壳，"
                "确保后续流程拿到稳定、可分析的统一输入。"
            ),
        },
        2: {
            "title": "语法检查（编译/语法校验）",
            "desc": (
                "我会对预处理后的源码进行编译/语法校验，优先排除语法错误；若编译失败，会直接返回报错并停止后续检测，"
                "避免误导性的漏洞结论。"
            ),
        },
        3: {
            "title": "规则扫描（静态规则检测）",
            "desc": (
                "我会执行静态规则扫描：先用规则库做语法/模式匹配（覆盖 10 类语法相关漏洞），再用大模型做语义理解与逻辑推理复核；"
                "仅输出规则扫描的阶段性结果，不在此阶段进行基础漏洞检测。"
            ),
        },
        4: {
            "title": "模糊测试（动态运行验证）",
            "desc": (
                "我会在高度仿真的虚拟 EVM 环境中动态运行合约，模拟异常输入与交易场景，捕捉可复现的运行时异常/断言失败，"
                "从而验证风险是否真实可触发。"
            ),
        },
        5: {
            "title": "基础漏洞检测（快速风险判断）",
            "desc": (
                "我会对 10 类基础漏洞做快速风险判断作为补充信号（可能存在误报/漏报），并与规则扫描和动态运行结果综合评估。"
            ),
        },
        6: {
            "title": "生成综合报告（汇总输出）",
            "desc": (
                "我会汇总以上各阶段结果，输出结构化安全审计报告：风险概览、问题定位线索、复现条件（若有）与修复建议。"
            ),
        },
    }

    _PARENS_PATTERNS = (
        re.compile(r"（([^）]*)）"),
        re.compile(r"\(([^)]*)\)"),
    )

    def _infer_stage_id(self, item: dict[str, Any], index: int) -> int | None:
        raw_id = item.get("id")
        stage_id: int | None = None

        if isinstance(raw_id, int):
            stage_id = raw_id
        elif isinstance(raw_id, str):
            m = re.search(r"\d+", raw_id)
            if m:
                try:
                    stage_id = int(m.group())
                except Exception:
                    stage_id = None

        if stage_id in self._STAGE_SPECS:
            return stage_id
        # Fallback: todo order is fixed to 6 items in this workflow.
        candidate = index + 1
        if candidate in self._STAGE_SPECS:
            return candidate
        return None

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
        value = re.sub(r"\bfoundry\s*/\s*forge\b", "", value, flags=re.IGNORECASE)
        value = re.sub(r"\bfoundry\b", "", value, flags=re.IGNORECASE)
        value = re.sub(r"\bforge\b", "", value, flags=re.IGNORECASE)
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

        if "preprocess_solidity_source" in low or "预处理" in text or ("提取" in text and "源码" in text) or "补全" in text:
            return append("我会从用户输入中提取并补全 Solidity 源码，必要时补齐 `pragma` 与临时合约外壳，确保后续流程拿到稳定、可分析的统一输入。")
        if "syntax_check_docker" in low or "语法检查" in text or ("编译" in text and "语法" in text) or "solc" in low:
            return append("我会对预处理后的源码进行编译/语法校验，优先排除语法错误；若编译失败，会直接返回报错并停止后续检测，避免误导性的漏洞结论。")
        if "gptscan_docker_scan" in low or "规则扫描" in text or "规则检测" in text or "静态规则" in text or "规则引擎" in text or "静态检测" in text:
            return append("我会执行静态规则扫描：先用规则库做语法/模式匹配（覆盖 10 类语法相关漏洞），再用大模型做语义理解与逻辑推理复核；仅输出规则扫描的阶段性结果，不在此阶段进行基础漏洞检测。")
        if "fuzz_test_docker" in low or "模糊测试" in text or "fuzz" in low:
            return append("我会在高度仿真的虚拟 EVM 环境中动态运行合约，模拟异常输入与交易场景，捕捉可复现的运行时异常/断言失败，从而验证风险是否真实可触发。")
        if "llm_basic_vuln_check" in low or "基础漏洞检测" in text or ("基础漏洞" in text and ("10" in text or "LLM" in text.upper())):
            return append("我会对 10 类基础漏洞做快速风险判断作为补充信号（可能存在误报/漏报），并与规则扫描和动态运行结果综合评估。")
        if "build_unified_report" in low or "生成综合报告" in text or "综合报告" in text or "汇总" in text or "审计报告" in text:
            return append("我会汇总以上各阶段结果，输出结构化安全审计报告：风险概览、问题定位线索、复现条件（若有）与修复建议。")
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
        for idx, item in enumerate(todos):
            if not isinstance(item, dict):
                continue
            stage_id = self._infer_stage_id(item, idx)
            stage_spec = self._STAGE_SPECS.get(stage_id or -1)

            title = item.get("title")
            sanitized_title = (
                self._sanitize_stage_label(title) if isinstance(title, str) else None
            )

            content = item.get("content")
            new_item = dict(item)
            if stage_spec is not None:
                canonical_title = stage_spec["title"]
                new_item["title"] = canonical_title
                new_item["content"] = f"{canonical_title}\n{stage_spec['desc']}".strip()
            else:
                if not isinstance(content, str) or not content.strip():
                    if isinstance(sanitized_title, str) and sanitized_title.strip():
                        content = sanitized_title
                if not isinstance(content, str):
                    content = str(content or "")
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
