from __future__ import annotations

import asyncio
from pathlib import Path
from typing import Annotated, TypedDict

from langchain_core.messages import AIMessage, HumanMessage, RemoveMessage, SystemMessage, ToolMessage
from langgraph.graph import END, START, StateGraph
from langgraph.graph.message import add_messages

from crypto_agent_domain.report.tools.core import DefaultOrchestratorContextProvider
from crypto_agent_domain.report.tools.sessions import FileSessionStore
from crypto_agent_domain.report.workflows.report_lifecycle.context import (
    DirWatchConfig,
    build_ctx_buffer,
    build_snapshot,
    clamp_summaries,
    refresh_snapshot,
    replace,
    store_tool_result,
)
from crypto_agent_domain.report.workflows.report_lifecycle.context.ctx_builder import (
    MAX_CTX_BUFFER_CHARS,
    MAX_PREV_SUMMARY_CHARS,
    TRUNCATION_NOTE,
)
from crypto_agent_domain.report.workflows.report_lifecycle.nodes.base import (
    WINDOW_SIZE,
    _append_memory_context,
    prepare_context_state,
    run_context_aware_agent,
)


def test_snapshot_filters_tmp_files_and_detects_new_files(tmp_path: Path) -> None:
    (tmp_path / "a.json").write_text("{}", encoding="utf-8")
    (tmp_path / "b.tmp").write_text("temp", encoding="utf-8")
    snapshot = build_snapshot(str(tmp_path), metrics_extractor=lambda _: "metrics")

    assert snapshot["metrics_summary"] == "metrics"
    assert snapshot["file_index"] == ["a.json"]

    (tmp_path / "c.json").write_text("{}", encoding="utf-8")
    refreshed = refresh_snapshot(snapshot, DirWatchConfig())

    assert refreshed is not None
    assert refreshed["file_index"] == ["a.json", "c.json"]
    assert refreshed["refresh_count"] == 1
    assert "c.json" in refreshed["refresh_note"]


def test_refresh_snapshot_keeps_recent_refresh_notes(tmp_path: Path) -> None:
    (tmp_path / "a.json").write_text("{}", encoding="utf-8")
    snapshot = build_snapshot(str(tmp_path), metrics_extractor=lambda _: "metrics")
    config = DirWatchConfig(max_refresh_notes=2, max_refreshes_per_session=5)

    (tmp_path / "b.json").write_text("{}", encoding="utf-8")
    first = refresh_snapshot(snapshot, config)
    assert first is not None

    (tmp_path / "c.json").write_text("{}", encoding="utf-8")
    second = refresh_snapshot(first, config)
    assert second is not None

    (tmp_path / "d.json").write_text("{}", encoding="utf-8")
    third = refresh_snapshot(second, config)
    assert third is not None

    assert len(third["refresh_notes"]) == 2
    assert "b.json" not in "\n".join(third["refresh_notes"])
    assert "c.json" in "\n".join(third["refresh_notes"])
    assert "d.json" in "\n".join(third["refresh_notes"])


def test_store_tool_result_offloads_large_payload(tmp_path: Path) -> None:
    async def run() -> None:
        store = FileSessionStore(tmp_path)
        entry = await store_tool_result(
            tool_call_id="call-1",
            tool_name="large_tool",
            raw_result="x" * 4096,
            chapter_id="chapter_1",
            thread_id="thread-a",
            session_store=store,
        )

        assert entry["inline"] is False
        assert entry["path"] == "ctx_artifacts/thread-a/call-1"
        saved = await store.load(entry["path"])
        assert saved["raw"] == "x" * 4096

    asyncio.run(run())


def test_build_ctx_buffer_uses_snapshot_summary_task_and_artifacts() -> None:
    buffer = build_ctx_buffer(
        {
            "snapshot": {"data_timestamp": "2026-04-24T00:00:00Z", "metrics_summary": "核心指标"},
            "summaries": {"chapter_0": "前章摘要"},
            "ctx_artifacts": {
                "call-1": {
                    "tool_name": "file_read",
                    "chapter_id": "chapter_1",
                    "summary": "工具摘要",
                    "inline": True,
                }
            },
        },
        {"chapter_id": "chapter_1", "prompt": "生成章节"},
        prev_chapter_id="chapter_0",
    )

    assert "分析基准" in buffer
    assert "前章摘要" in buffer
    assert "生成章节" in buffer
    assert "工具摘要" in buffer


def test_build_ctx_buffer_uses_refresh_notes_when_available() -> None:
    buffer = build_ctx_buffer(
        {
            "snapshot": {
                "data_timestamp": "2026-04-24T00:00:00Z",
                "metrics_summary": "核心指标",
                "refresh_note": "旧刷新",
                "refresh_notes": ["刷新1", "刷新2"],
            }
        },
        {"chapter_id": "chapter_1", "prompt": "生成章节"},
    )

    assert "刷新1" in buffer
    assert "刷新2" in buffer
    assert "旧刷新" not in buffer


def test_build_ctx_buffer_applies_stable_budget() -> None:
    buffer = build_ctx_buffer(
        {
            "snapshot": {
                "data_timestamp": "2026-04-24T00:00:00Z",
                "metrics_summary": "m" * 5000,
                "refresh_notes": ["r" * 3000],
            },
            "summaries": {"chapter_0": "s" * 2000},
            "ctx_artifacts": {
                f"call-{idx}": {
                    "tool_name": "tool",
                    "chapter_id": "chapter_1",
                    "summary": "x" * 500,
                    "inline": False,
                    "path": f"ctx_artifacts/thread/call-{idx}",
                }
                for idx in range(80)
            },
        },
        {"chapter_id": "chapter_1", "prompt": "p" * 5000},
        prev_chapter_id="chapter_0",
    )

    assert len(buffer) <= MAX_CTX_BUFFER_CHARS
    assert TRUNCATION_NOTE in buffer
    assert "## 分析基准" in buffer
    assert "## 当前任务" in buffer
    assert "## 工具结果" in buffer


def test_build_ctx_buffer_limits_previous_summary() -> None:
    buffer = build_ctx_buffer(
        {"summaries": {"chapter_0": "前章" * 1000}},
        {"chapter_id": "chapter_1", "prompt": "生成章节"},
        prev_chapter_id="chapter_0",
    )

    summary_part = buffer.split("## 当前任务", 1)[0]
    summary_body = summary_part.split("\n", 1)[1].strip()
    assert len(summary_body) <= MAX_PREV_SUMMARY_CHARS
    assert TRUNCATION_NOTE in summary_body


def test_clamp_summaries_limits_state_entries() -> None:
    summaries = clamp_summaries({"chapter_1": "摘要" * 1000, "chapter_2": 123})

    assert len(summaries["chapter_1"]) <= MAX_PREV_SUMMARY_CHARS
    assert TRUNCATION_NOTE in summaries["chapter_1"]
    assert summaries["chapter_2"] == "123"


def test_replace_reducer_overwrites_in_state_graph() -> None:
    class MiniState(TypedDict):
        value: Annotated[dict, replace]

    def node(_: MiniState) -> dict:
        return {"value": {"new": 2}}

    graph = StateGraph(MiniState)
    graph.add_node("node", node)
    graph.add_edge(START, "node")
    graph.add_edge("node", END)

    assert graph.compile().invoke({"value": {"old": 1}})["value"] == {"new": 2}


def test_context_provider_builds_ctx_buffer_when_section_task_is_present() -> None:
    async def run() -> None:
        provider = DefaultOrchestratorContextProvider()
        context = await provider.build_context(
            {"configurable": {"thread_id": "thread-a"}},
            {"snapshot": {"data_timestamp": "ts", "metrics_summary": "m"}, "summaries": {}, "ctx_artifacts": {}},
            {"section_task": {"chapter_id": "chapter_1", "prompt": "写章节"}},
        )

        assert context.thread_id == "thread-a"
        assert "ctx_buffer" in context.context_snapshot
        assert "写章节" in context.context_snapshot["ctx_buffer"]

    asyncio.run(run())


def test_prepare_context_state_builds_snapshot_and_ctx_buffer(tmp_path: Path) -> None:
    (tmp_path / "data.json").write_text("{}", encoding="utf-8")

    updates = prepare_context_state(
        {
            "generated_data_path": str(tmp_path),
            "messages": [HumanMessage(content="读取数据并生成摘要")],
        },
        {"configurable": {"thread_id": "thread-a"}},
    )

    assert updates["thread_id"] == "thread-a"
    assert updates["current_turn"] == 1
    assert updates["snapshot"]["file_index"] == ["data.json"]
    assert "分析基准" in updates["ctx_buffer"]
    assert "读取数据并生成摘要" in updates["ctx_buffer"]


def test_prepare_context_state_clamps_summaries(tmp_path: Path) -> None:
    updates = prepare_context_state(
        {
            "generated_data_path": str(tmp_path),
            "summaries": {"chapter_0": "前章" * 1000},
            "prev_chapter_id": "chapter_0",
            "section_task": {"chapter_id": "chapter_1", "prompt": "写章节"},
        },
        {"configurable": {"thread_id": "thread-a"}},
    )

    assert len(updates["summaries"]["chapter_0"]) <= MAX_PREV_SUMMARY_CHARS
    assert updates["summaries"]["chapter_0"] in updates["ctx_buffer"]


def test_context_aware_agent_uses_ctx_buffer_and_message_window(tmp_path: Path) -> None:
    class FakeAgent:
        def __init__(self) -> None:
            self.received_messages = []

        async def ainvoke(self, state, config=None):
            _ = config
            self.received_messages = list(state["messages"])
            return {"messages": [*self.received_messages, AIMessage(content="完成")]}

    async def run() -> None:
        fake_agent = FakeAgent()
        messages = [HumanMessage(content=f"m-{idx}") for idx in range(WINDOW_SIZE + 2)]
        result = await run_context_aware_agent(
            {
                "thread_id": "thread-a",
                "generated_data_path": str(tmp_path),
                "messages": messages,
                "section_task": {"chapter_id": "chapter_1", "prompt": "写章节"},
            },
            {"configurable": {"ctx_artifacts_root": str(tmp_path / "output")}},
            runtime_agent=fake_agent,
        )

        assert len(fake_agent.received_messages) == WINDOW_SIZE + 1
        assert isinstance(fake_agent.received_messages[0], SystemMessage)
        assert "写章节" in fake_agent.received_messages[0].content
        assert result["messages"] == [AIMessage(content="完成")]
        assert result["ctx_buffer"] == fake_agent.received_messages[0].content

    asyncio.run(run())


def test_context_aware_agent_offloads_large_tool_messages(tmp_path: Path) -> None:
    class FakeAgent:
        async def ainvoke(self, state, config=None):
            _ = config
            return {
                "messages": [
                    *state["messages"],
                    ToolMessage(content="x" * 4096, tool_call_id="tool-call-1", name="large_tool"),
                ]
            }

    async def run() -> None:
        result = await run_context_aware_agent(
            {
                "thread_id": "thread-a",
                "messages": [HumanMessage(content="执行大工具")],
                "section_task": {"chapter_id": "chapter_1", "prompt": "执行大工具"},
            },
            {"configurable": {"ctx_artifacts_root": str(tmp_path)}},
            runtime_agent=FakeAgent(),
        )

        message = result["messages"][0]
        assert isinstance(message, ToolMessage)
        assert "工具结果已落盘" in message.content
        assert result["ctx_artifacts"]["tool-call-1"]["inline"] is False
        saved = await FileSessionStore(tmp_path).load("ctx_artifacts/thread-a/tool-call-1")
        assert saved["raw"] == "x" * 4096

    asyncio.run(run())


def test_context_aware_agent_compacts_only_after_summary_commit(tmp_path: Path) -> None:
    class StructuredModel:
        async def ainvoke(self, prompt):
            assert "新增归档事件" in prompt
            return {"confirmed_facts": ["fact"]}

    class SummaryModel:
        def with_structured_output(self, schema):
            _ = schema
            return StructuredModel()

    class FakeAgent:
        async def ainvoke(self, state, config=None):
            _ = config
            return {"messages": [*state["messages"], AIMessage(id="answer", content="done")]}

    async def run() -> None:
        messages = [HumanMessage(id=f"m{index}", content=str(index)) for index in range(3)]
        scoped_cfg = {
            "lifecycle_root": str(tmp_path),
            "lifecycle_root_roots": [str(tmp_path)],
            "lifecycle_physical_namespace": True,
            "tenant_id": "tenant",
            "user_id": "user",
            "thread_id": "thread",
            "conversation_summary_model": SummaryModel(),
            "conversation_summary_min_events": 4,
            "conversation_summary_retain_messages": 1,
        }
        result = await run_context_aware_agent(
            {
                "tenant_id": "tenant",
                "owner_user_id": "user",
                "thread_id": "thread",
                "messages": messages,
                "section_task": {"chapter_id": "chapter_1", "prompt": "work"},
            },
            {"configurable": scoped_cfg},
            runtime_agent=FakeAgent(),
        )
        removals = [item for item in result["messages"] if isinstance(item, RemoveMessage)]
        assert [item.id for item in removals] == ["m0", "m1", "m2"]
        assert isinstance(result["messages"][0], AIMessage)

        # Validate the actual LangGraph reducer outcome, not only update order.
        reduced = add_messages(messages, result["messages"])
        assert [item.id for item in reduced] == ["answer"]

        from crypto_agent_domain.report.domain.report_memory import MemoryNamespace
        from crypto_agent_domain.report.workflows.report_lifecycle.runtime_config import _build_lifecycle_store

        namespace = MemoryNamespace(tenant_id="tenant", owner_user_id="user", thread_id="thread")
        archive_key = f"report_memory/{namespace.namespace_id}/message_archive/state"
        assert await _build_lifecycle_store({"configurable": scoped_cfg}).session_store.load(archive_key)
        assert await FileSessionStore(tmp_path).load(archive_key) == {}

    asyncio.run(run())


def test_memory_context_uses_physical_lifecycle_scope(tmp_path: Path) -> None:
    async def run() -> None:
        scoped_cfg = {
            "lifecycle_root": str(tmp_path / "lifecycle"),
            "lifecycle_root_roots": [str(tmp_path)],
            "lifecycle_physical_namespace": True,
            "tenant_id": "tenant",
            "user_id": "user",
            "thread_id": "thread",
        }
        from crypto_agent_domain.report.domain.report_memory import MemoryNamespace, ReportMemoryService
        from crypto_agent_domain.report.workflows.report_lifecycle.runtime_config import _build_lifecycle_store

        namespace = MemoryNamespace(tenant_id="tenant", owner_user_id="user", thread_id="thread")
        service = ReportMemoryService(_build_lifecycle_store({"configurable": scoped_cfg}).session_store)
        await service.write(
            namespace,
            memory_id="scoped-memory",
            memory_type="fact",
            subject="scope",
            predicate="value",
            value="ok",
            content="scope value ok",
            evidence_ids=["e1"],
        )
        result = await _append_memory_context(
            {"tenant_id": "tenant", "owner_user_id": "user", "thread_id": "thread"},
            {"configurable": scoped_cfg},
            "ctx",
        )
        assert "scoped-memory" in result

    asyncio.run(run())

def test_context_aware_agent_model_failure_emits_no_compaction(tmp_path: Path) -> None:
    class FailingStructuredModel:
        async def ainvoke(self, prompt):
            _ = prompt
            raise RuntimeError("summary failed")

    class SummaryModel:
        def with_structured_output(self, schema):
            _ = schema
            return FailingStructuredModel()

    class FakeAgent:
        async def ainvoke(self, state, config=None):
            _ = config
            return {"messages": [*state["messages"], AIMessage(id="answer", content="done")]}

    async def run() -> None:
        messages = [HumanMessage(id=f"m{index}", content=str(index)) for index in range(2)]
        try:
            await run_context_aware_agent(
                {"tenant_id": "tenant", "owner_user_id": "user", "thread_id": "thread", "messages": messages},
                {"configurable": {
                    "lifecycle_root": str(tmp_path),
                    "lifecycle_root_roots": [str(tmp_path)],
                    "conversation_summary_model": SummaryModel(),
                    "conversation_summary_min_events": 3,
                    "conversation_summary_retain_messages": 0,
                }},
                runtime_agent=FakeAgent(),
            )
        except RuntimeError as exc:
            assert str(exc) == "summary failed"
        else:
            raise AssertionError("summary failure must propagate")

    asyncio.run(run())
