from __future__ import annotations

import asyncio
from typing import Any

from langchain_core.messages import HumanMessage, SystemMessage

from crypto_agent_domain.report.tools import StructuredInfoExtractToolClass, ToolExecutor
from crypto_agent_domain.report.tools.core import ToolExecutionContext, ToolRegistry
from crypto_agent_domain.report.tools.report_tools.structured_info_extract_tool import parse_json_object


def test_parse_json_object_accepts_markdown_fenced_json() -> None:
    parsed, error = parse_json_object('```json\n{"系统名称": "测试系统"}\n```')

    assert error is None
    assert parsed == {"系统名称": "测试系统"}


def test_structured_info_extract_tool_extracts_and_resolves_conflicts() -> None:
    async def fake_model(messages: list[Any]) -> str:
        system = next(message.content for message in messages if isinstance(message, SystemMessage))
        human = next(message.content for message in messages if isinstance(message, HumanMessage))
        if human.startswith("["):
            assert "测试系统" in human
            return '{"系统名称": "测试系统", "部署环境": "生产"}'
        if "name" in system and "env" in system:
            return '{"系统名称": "测试系统", "部署环境": "生产"}'
        if "name" in system and "env" not in system:
            return '{"系统名称": "测试系统"}'
        if "env" in system and "name" not in system:
            return '{"部署环境": "生产"}'
        return '{"部署环境": "生产"}'

    async def run() -> None:
        tool = StructuredInfoExtractToolClass(model_invoke=fake_model)
        registry = ToolRegistry()
        registry.register(tool)
        executor = ToolExecutor(registry)

        executed = await executor.execute(
            tool.name,
            {
                "text_chunks": ["系统部署在生产环境"],
                "prompts": [
                    {"path": "name", "prompt": "extract name"},
                    {"path": "env", "prompt": "extract env"},
                ],
            },
            ToolExecutionContext(),
        )

        payload = executed.result.data
        assert payload.chunk_results[0] == {"系统名称": "测试系统", "部署环境": "生产"}
        assert payload.merged_info == {"系统名称": "测试系统", "部署环境": "生产"}
        assert payload.issues == []
        assert "merged_field_count=2" in executed.formatted

    asyncio.run(run())


def test_structured_info_extract_tool_batches_prompts_into_single_model_call() -> None:
    calls: list[str] = []

    async def fake_model(messages: list[Any]) -> str:
        system = next(message.content for message in messages if isinstance(message, SystemMessage))
        calls.append(system)
        assert "【抽取任务：name】" in system
        assert "【抽取任务：env】" in system
        return '{"系统名称": "测试系统", "部署环境": "生产"}'

    async def run() -> None:
        tool = StructuredInfoExtractToolClass(model_invoke=fake_model)
        registry = ToolRegistry()
        registry.register(tool)
        executor = ToolExecutor(registry)

        executed = await executor.execute(
            tool.name,
            {
                "text_chunks": ["系统部署在生产环境"],
                "prompts": [
                    {"path": "name", "prompt": "extract name"},
                    {"path": "env", "prompt": "extract env"},
                ],
                "conflict_resolution": False,
                "max_prompts_per_call": 2,
            },
            ToolExecutionContext(),
        )

        payload = executed.result.data
        assert len(calls) == 1
        assert payload.merged_info == {"系统名称": "测试系统", "部署环境": "生产"}
        assert payload.issues == []

    asyncio.run(run())


def test_structured_info_extract_tool_records_invalid_json_issue() -> None:
    async def fake_model(messages: list[Any]) -> str:
        _ = messages
        return "not-json"

    async def run() -> None:
        tool = StructuredInfoExtractToolClass(model_invoke=fake_model)
        registry = ToolRegistry()
        registry.register(tool)
        executor = ToolExecutor(registry)

        executed = await executor.execute(
            tool.name,
            {
                "text_chunks": ["无效输出"],
                "prompts": [{"path": "bad", "prompt": "extract bad"}],
                "conflict_resolution": False,
            },
            ToolExecutionContext(),
        )

        payload = executed.result.data
        assert payload.chunk_results == [{}]
        assert payload.merged_info == {}
        assert len(payload.issues) == 1
        assert payload.issues[0].stage == "extract"
        assert payload.issues[0].prompt_path == "bad"

    asyncio.run(run())


def test_structured_info_extract_tool_records_model_invoke_failure(monkeypatch) -> None:
    monkeypatch.setenv("REPORT_MODEL_RETRY_MAX_ATTEMPTS", "1")
    monkeypatch.setenv("REPORT_MODEL_RETRY_INITIAL_SECONDS", "0")

    async def failing_model(messages: list[Any]) -> str:
        _ = messages
        raise TimeoutError("read timed out")

    async def run() -> None:
        tool = StructuredInfoExtractToolClass(model_invoke=failing_model)
        registry = ToolRegistry()
        registry.register(tool)
        executor = ToolExecutor(registry)

        executed = await executor.execute(
            tool.name,
            {
                "text_chunks": ["模型超时材料"],
                "prompts": [{"path": "timeout", "prompt": "extract timeout"}],
                "conflict_resolution": False,
            },
            ToolExecutionContext(),
        )

        payload = executed.result.data
        assert payload.chunk_results == [{}]
        assert payload.merged_info == {}
        assert len(payload.issues) == 1
        assert payload.issues[0].message == "model_invoke_failed:TimeoutError"
        assert payload.issues[0].raw_preview == "read timed out"

    asyncio.run(run())


def test_structured_info_extract_tool_retries_timeout_until_success(monkeypatch) -> None:
    monkeypatch.setenv("REPORT_MODEL_RETRY_INITIAL_SECONDS", "0")
    monkeypatch.setenv("REPORT_MODEL_RETRY_MAX_SECONDS", "0")
    monkeypatch.delenv("REPORT_MODEL_RETRY_MAX_ATTEMPTS", raising=False)
    calls = 0

    async def flaky_model(messages: list[Any]) -> str:
        nonlocal calls
        _ = messages
        calls += 1
        if calls == 1:
            raise TimeoutError("read timed out")
        return '{"系统名称": "测试系统"}'

    async def run() -> None:
        tool = StructuredInfoExtractToolClass(model_invoke=flaky_model)
        registry = ToolRegistry()
        registry.register(tool)
        executor = ToolExecutor(registry)

        executed = await executor.execute(
            tool.name,
            {
                "text_chunks": ["模型先超时后成功"],
                "prompts": [{"path": "name", "prompt": "extract name"}],
                "conflict_resolution": False,
            },
            ToolExecutionContext(),
        )

        payload = executed.result.data
        assert calls == 2
        assert payload.merged_info == {"系统名称": "测试系统"}
        assert payload.issues == []

    asyncio.run(run())
