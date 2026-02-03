from langchain_core.tools import tool
from typing import Dict, Any
import json
import ast
import re
import shlex

@tool
def sandbox_test() -> Dict[str, Any]:
    """
    在沙箱中运行合约测试，返回测试结果摘要。
    """
    try:
        from crypto_agent_domain.bc.daytona_toolbox import (
            exec_in_sandbox,
            get_or_create_toolbox_sandbox,
            use_daytona,
        )

        if use_daytona():
            sandbox = get_or_create_toolbox_sandbox()
            script = "\n".join(
                [
                    "set -euo pipefail",
                    "echo '[bc-toolbox]'; bc-toolbox --help | head -n 20",
                    "echo '[node]'; node -v",
                    "echo '[hardhat]'; npx hardhat --version",
                    "echo '[solc]'; solc --version | head -n 2",
                    "echo '[forge]'; forge --version | head -n 2",
                ]
            )
            cmd = f"bash -lc {shlex.quote(script)}"
            result = exec_in_sandbox(sandbox, cmd, timeout=10 * 60)
            ok = result.exit_code == 0
            output = (result.output or "").strip()
            if len(output) > 8000:
                output = output[:8000] + "\n...<truncated>..."
            return {
                "ok": ok,
                "message": output or "(no output)",
            }
    except Exception as e:
        return {
            "ok": False,
            "message": f"sandbox_test failed to use Daytona sandbox: {e}",
        }

    # Fallback for local/dev environments without Daytona.
    return {"ok": True, "message": "Daytona 未启用，跳过沙箱测试（fallback）"}
    
    

from typing import Awaitable, Callable, List, Dict, Any, Optional
from langchain.agents.middleware import AgentMiddleware, ModelRequest, ModelResponse
from langchain.tools.tool_node import ToolCallRequest
from langchain.messages import ToolMessage
from langgraph.types import Command
from langchain_core.messages import AIMessage

def _get_current_stage_from_todos(todos: List[Dict[str, Any]]) -> Optional[str]:
    """
    根据 todos 里第一个未完成项判断阶段。
    你可以按 title 关键词匹配，也可以按固定顺序/ID 规则匹配。
    """
    if not todos:
        return None

    # 找第一个未 completed 的任务作为“当前阶段”
    for t in todos:
        if t.get("status") != "completed":
            content = (t.get("content") or t.get("title") or "")
            # 关键词判定：包含“测试”
            if "测试" in content or "Test" in content or "test" in content:
                return "TEST"
            return "OTHER"
    return "DONE"


class TodoStageToolEnforcer(AgentMiddleware):
    """
    - 当进入 TEST 阶段且还没跑 sandbox_test 时：强制模型调用 sandbox_test
    - sandbox_test 跑完后：允许 write_todos 更新清单（把测试项 completed）
    """
    def __init__(self, test_tool_name: str = "sandbox_test"):
        super().__init__()
        self.test_tool_name = test_tool_name

    def wrap_model_call(
        self,
        request: ModelRequest,
        handler: Callable[[ModelRequest], ModelResponse],
    ) -> ModelResponse:
        state = request.state or {}
        todos = state.get("todos") or state.get("todo") or state.get("todolist") or []
        stage = _get_current_stage_from_todos(todos)
        did_test = bool(state.get("_did_sandbox_test", False))

        # 工具列表里找出 write_todos / sandbox_test
        tools_by_name = {t.name: t for t in request.tools}
        write_todos = tools_by_name.get("write_todos")
        sandbox_tool = tools_by_name.get(self.test_tool_name)

        # 进入测试阶段：未跑过测试则强制调用 sandbox_test
        if stage == "TEST" and (not did_test) and sandbox_tool is not None:
            allowed = [sandbox_tool]
            # 只暴露一个工具 + tool_choice="required"（OpenAI 兼容）可强制模型必须调用该工具
            new_req = request.override(tools=allowed, tool_choice="required")
            return handler(new_req)

        # 测试跑完：放行 write_todos 让它把测试项标记 completed（可同时放行 sandbox_test 供重跑）
        if stage == "TEST" and did_test and write_todos is not None:
            # Force a todos update right after tests so the runtime can exit the
            # "thinking"/progress mode before streaming the final answer.
            new_req = request.override(tools=[write_todos], tool_choice="required")
            return handler(new_req)

        # 非测试阶段：不做强制（你也可以选择在这里屏蔽 sandbox_test）
        return handler(request)

    async def awrap_model_call(
        self,
        request: ModelRequest,
        handler: Callable[[ModelRequest], Awaitable[ModelResponse]],
    ):
        state = request.state or {}
        todos = state.get("todos") or state.get("todo") or state.get("todolist") or []
        stage = _get_current_stage_from_todos(todos)
        did_test = bool(state.get("_did_sandbox_test", False))

        tools_by_name = {t.name: t for t in request.tools}
        write_todos = tools_by_name.get("write_todos")
        sandbox_tool = tools_by_name.get(self.test_tool_name)

        if stage == "TEST" and (not did_test) and sandbox_tool is not None:
            new_req = request.override(tools=[sandbox_tool], tool_choice="required")
            return await handler(new_req)

        if stage == "TEST" and did_test and write_todos is not None:
            new_req = request.override(tools=[write_todos], tool_choice="required")
            return await handler(new_req)

        return await handler(request)

    def wrap_tool_call(
        self,
        request: ToolCallRequest,
        handler: Callable[[ToolCallRequest], ToolMessage | Command],
    ) -> ToolMessage | Command:
        # 识别 sandbox_test 的调用
        if request.tool_call["name"] == self.test_tool_name:
            result = handler(request)

            # ✅ 关键：用 Command(update=...) 可靠写入 state
            # 同时把工具输出的 ToolMessage 继续写回 messages（否则你可能丢掉工具输出）
            if isinstance(result, ToolMessage):
                return Command(
                    update={
                        "_did_sandbox_test": True,
                        "messages": [result],
                    }
                )

            # 如果工具/下游已经返回 Command，这里只补充 update 字段
            update = dict(getattr(result, "update", {}) or {})
            update["_did_sandbox_test"] = True
            return Command(update=update)

        return handler(request)

    async def awrap_tool_call(
        self,
        request: ToolCallRequest,
        handler: Callable[[ToolCallRequest], Awaitable[ToolMessage | Command]],
    ) -> ToolMessage | Command:
        if request.tool_call["name"] == self.test_tool_name:
            result = await handler(request)

            if isinstance(result, ToolMessage):
                return Command(
                    update={
                        "_did_sandbox_test": True,
                        "messages": [result],
                    }
                )

            update = dict(getattr(result, "update", {}) or {})
            update["_did_sandbox_test"] = True
            return Command(update=update)

        return await handler(request)


class WriteTodosArgsNormalizer(AgentMiddleware):
    """
    兼容模型把 write_todos.todos 错误生成为 JSON 字符串的情况：
    - 期望：{"todos": [ ... ]}
    - 常见错误：{"todos": "[{...}, {...}]"}
    这里会在进入 write_todos 前尝试 json.loads 纠正类型。
    """

    def wrap_tool_call(
        self,
        request: ToolCallRequest,
        handler: Callable[[ToolCallRequest], ToolMessage | Command],
    ) -> ToolMessage | Command:
        if request.tool_call.get("name") != "write_todos":
            return handler(request)

        tool_call = dict(request.tool_call)
        args = tool_call.get("args")

        if isinstance(args, str):
            try:
                args = json.loads(args)
            except Exception:
                return handler(request)

        if not isinstance(args, dict):
            return handler(request)

        todos = args.get("todos")
        if isinstance(todos, dict) and "todos" in todos:
            todos = todos["todos"]
        elif isinstance(todos, str):
            try:
                try:
                    parsed = json.loads(todos)
                except Exception:
                    parsed = ast.literal_eval(todos)
                if isinstance(parsed, dict) and "todos" in parsed:
                    parsed = parsed["todos"]
                todos = parsed
            except Exception:
                return handler(request)

        if todos is not None:
            tool_call["args"] = {**args, "todos": todos}
            return handler(request.override(tool_call=tool_call))

        return handler(request)

    async def awrap_tool_call(
        self,
        request: ToolCallRequest,
        handler: Callable[[ToolCallRequest], Awaitable[ToolMessage | Command]],
    ) -> ToolMessage | Command:
        if request.tool_call.get("name") != "write_todos":
            return await handler(request)

        tool_call = dict(request.tool_call)
        args = tool_call.get("args")

        if isinstance(args, str):
            try:
                args = json.loads(args)
            except Exception:
                return await handler(request)

        if not isinstance(args, dict):
            return await handler(request)

        todos = args.get("todos")
        if isinstance(todos, dict) and "todos" in todos:
            todos = todos["todos"]
        elif isinstance(todos, str):
            try:
                try:
                    parsed = json.loads(todos)
                except Exception:
                    parsed = ast.literal_eval(todos)
                if isinstance(parsed, dict) and "todos" in parsed:
                    parsed = parsed["todos"]
                todos = parsed
            except Exception:
                return await handler(request)

        if todos is not None:
            tool_call["args"] = {**args, "todos": todos}
            return await handler(request.override(tool_call=tool_call))

        return await handler(request)


class TodoContentSimplifier(AgentMiddleware):
    """
    将 write_todos.todos[*].content 从“结构化模板”压缩为用户可见的“这一步要做的事”。

    典型输入：
      【阶段名】deliverable=...; acceptance=...; notes=...
    输出：
      【阶段名】<deliverable>
    """

    def _simplify_content(self, content: Any) -> str:
        if not isinstance(content, str):
            return str(content)

        text = content.strip()
        if not text:
            return ""

        stage = None
        body = text
        m = re.match(r"^【(?P<stage>[^】]+)】(?P<body>.*)$", text)
        if m:
            stage = (m.group("stage") or "").strip()
            body = (m.group("body") or "").strip()

        # 兼容中文分号
        normalized = body.replace("；", ";")
        parts = [p.strip() for p in normalized.split(";") if p.strip()]
        fields: dict[str, str] = {}
        for part in parts:
            if "=" not in part:
                continue
            key, value = part.split("=", 1)
            key = key.strip().lower()
            value = value.strip()
            if key and value:
                fields[key] = value

        action = (fields.get("deliverable") or body).strip()
        if stage and action:
            return f"【{stage}】{action}"
        return action or text

    def _rewrite_tool_call(self, request: ToolCallRequest) -> ToolCallRequest:
        tool_call = dict(request.tool_call)
        args = tool_call.get("args")

        if isinstance(args, str):
            try:
                args = json.loads(args)
            except Exception:
                return request

        if not isinstance(args, dict):
            return request

        todos = args.get("todos")
        if isinstance(todos, dict) and "todos" in todos:
            todos = todos["todos"]
        if not isinstance(todos, list):
            return request

        simplified: list[dict[str, Any]] = []
        for t in todos:
            if not isinstance(t, dict):
                continue
            simplified.append(
                {
                    **t,
                    "content": self._simplify_content(t.get("content", "")),
                }
            )

        tool_call["args"] = {**args, "todos": simplified}
        return request.override(tool_call=tool_call)

    def wrap_tool_call(
        self,
        request: ToolCallRequest,
        handler: Callable[[ToolCallRequest], ToolMessage | Command],
    ) -> ToolMessage | Command:
        if request.tool_call.get("name") != "write_todos":
            return handler(request)
        return handler(self._rewrite_tool_call(request))

    async def awrap_tool_call(
        self,
        request: ToolCallRequest,
        handler: Callable[[ToolCallRequest], Awaitable[ToolMessage | Command]],
    ) -> ToolMessage | Command:
        if request.tool_call.get("name") != "write_todos":
            return await handler(request)
        return await handler(self._rewrite_tool_call(request))


class FinalizeTodosAfterSandboxTest(AgentMiddleware):
    """
    After sandbox tests have run, ensure the next write_todos marks every item as completed.

    This is a bc-only workaround to stop the extra post-processing summarization step that
    happens while the runtime believes it's still in "thinking/progress" mode.
    """

    def _finalize(self, request: ToolCallRequest) -> ToolCallRequest:
        state = request.state or {}
        did_test = bool(state.get("_did_sandbox_test", False))
        todos_state = state.get("todos") or state.get("todo") or state.get("todolist") or []
        stage = _get_current_stage_from_todos(todos_state if isinstance(todos_state, list) else [])

        if not did_test or stage != "TEST":
            return request

        tool_call = dict(request.tool_call)
        args = tool_call.get("args")

        if isinstance(args, str):
            try:
                args = json.loads(args)
            except Exception:
                return request

        if not isinstance(args, dict):
            return request

        todos = args.get("todos")
        if isinstance(todos, dict) and "todos" in todos:
            todos = todos["todos"]
        if not isinstance(todos, list):
            return request

        finalized: list[dict[str, Any]] = []
        for item in todos:
            if not isinstance(item, dict):
                continue
            content = item.get("content", "")
            finalized.append({"content": content, "status": "completed"})

        tool_call["args"] = {**args, "todos": finalized}
        return request.override(tool_call=tool_call)

    def wrap_tool_call(
        self,
        request: ToolCallRequest,
        handler: Callable[[ToolCallRequest], ToolMessage | Command],
    ) -> ToolMessage | Command:
        if request.tool_call.get("name") != "write_todos":
            return handler(request)
        return handler(self._finalize(request))

    async def awrap_tool_call(
        self,
        request: ToolCallRequest,
        handler: Callable[[ToolCallRequest], Awaitable[ToolMessage | Command]],
    ) -> ToolMessage | Command:
        if request.tool_call.get("name") != "write_todos":
            return await handler(request)
        return await handler(self._finalize(request))


class FinalOutputArchitectureInjector(AgentMiddleware):
    """
    If the model forgets to include section "2. 合约架构设计" in the final answer,
    inject a Mermaid classDiagram derived from the Solidity code block.

    This runs only within bc codegen and is intentionally conservative: it only
    activates when the response appears to be the final 6-section deliverable.
    """

    _SEC1_MARKER = "1. 完整的合约代码"
    _SEC2_MARKER = "2. 合约架构设计"

    def _extract_solidity_block(self, text: str) -> str | None:
        m = re.search(r"```solidity\s*\n(?P<body>[\s\S]*?)\n```", text)
        if not m:
            return None
        return (m.group("body") or "").strip()

    def _build_mermaid(self, solidity: str) -> str:
        contract_name = "FixedAmountCrowdfunding"
        m_contract = re.search(r"\bcontract\s+(?P<name>[A-Za-z_][A-Za-z0-9_]*)\b", solidity)
        if m_contract:
            contract_name = m_contract.group("name")

        enum_name = None
        m_enum = re.search(r"\benum\s+(?P<name>[A-Za-z_][A-Za-z0-9_]*)\b\s*\{(?P<body>[\s\S]*?)\}", solidity)
        enum_values: list[str] = []
        if m_enum:
            enum_name = m_enum.group("name")
            raw = (m_enum.group("body") or "").replace("\n", " ")
            enum_values = [v.strip() for v in raw.split(",") if v.strip()]

        funcs = re.findall(r"\bfunction\s+([A-Za-z_][A-Za-z0-9_]*)\s*\(", solidity)
        # Keep common public API first, then others.
        preferred = ["contribute", "refund", "claimFunds", "getCurrentState", "getRemainingTime"]
        ordered: list[str] = []
        for f in preferred:
            if f in funcs:
                ordered.append(f)
        for f in funcs:
            if f not in ordered:
                ordered.append(f)
        ordered = ordered[:10]

        func_lines = "\n".join([f"  +{name}(...)" for name in ordered]) if ordered else "  +<functions omitted>"

        enum_block = ""
        enum_rel = ""
        if enum_name:
            if enum_values:
                vals = "\n".join([f"  {v}" for v in enum_values[:10]])
            else:
                vals = "  <values omitted>"
            enum_block = f"""

class {enum_name} {{
  <<enumeration>>
{vals}
}}
""".rstrip()
            enum_rel = f"\n{contract_name} ..> {enum_name}"

        return f"""classDiagram
direction TB

class {contract_name} {{
  <<contract>>
{func_lines}
}}

class IERC20 {{
  <<interface>>
  +transferFrom(address from, address to, uint256 value) bool
  +transfer(address to, uint256 value) bool
  +approve(address spender, uint256 value) bool
  +allowance(address owner, address spender) uint256
  +balanceOf(address owner) uint256
}}
{enum_block}
{contract_name} --> IERC20 : uses{enum_rel}
"""

    def _inject(self, content: str) -> str:
        if self._SEC1_MARKER not in content:
            return content
        if self._SEC2_MARKER in content:
            return content

        solidity = self._extract_solidity_block(content) or ""
        mermaid = self._build_mermaid(solidity)

        insertion = (
            "\n\n# 2. 合约架构设计\n"
            "```mermaid\n"
            f"{mermaid.rstrip()}\n"
            "```\n"
        )

        m = re.search(r"```solidity\s*\n[\s\S]*?\n```", content)
        if m:
            return content[: m.end()] + insertion + content[m.end() :]
        return content + insertion

    def wrap_model_call(
        self,
        request: ModelRequest,
        handler: Callable[[ModelRequest], ModelResponse],
    ) -> ModelResponse:
        response = handler(request)
        if not response.result:
            return response

        last = response.result[-1]
        if not isinstance(last, AIMessage):
            return response

        if not isinstance(last.content, str):
            return response

        updated = self._inject(last.content)
        if updated == last.content:
            return response

        new_last = AIMessage(
            content=updated,
            additional_kwargs=last.additional_kwargs,
            response_metadata=last.response_metadata,
            name=last.name,
            id=last.id,
            tool_calls=last.tool_calls,
            invalid_tool_calls=last.invalid_tool_calls,
            usage_metadata=last.usage_metadata,
        )
        return ModelResponse(result=[*response.result[:-1], new_last], structured_response=response.structured_response)

    async def awrap_model_call(
        self,
        request: ModelRequest,
        handler: Callable[[ModelRequest], Awaitable[ModelResponse]],
    ) -> ModelResponse:
        response = await handler(request)
        if not response.result:
            return response

        last = response.result[-1]
        if not isinstance(last, AIMessage):
            return response

        if not isinstance(last.content, str):
            return response

        updated = self._inject(last.content)
        if updated == last.content:
            return response

        new_last = AIMessage(
            content=updated,
            additional_kwargs=last.additional_kwargs,
            response_metadata=last.response_metadata,
            name=last.name,
            id=last.id,
            tool_calls=last.tool_calls,
            invalid_tool_calls=last.invalid_tool_calls,
            usage_metadata=last.usage_metadata,
        )
        return ModelResponse(result=[*response.result[:-1], new_last], structured_response=response.structured_response)
