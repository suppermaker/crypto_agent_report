from __future__ import annotations

import asyncio
from types import SimpleNamespace

from langgraph.graph import END, START, StateGraph

from crypto_agent_core.runtime.context.file_checkpointer import FileBackedCheckpointSaver
from crypto_agent_domain.report.state import ReportState
from crypto_agent_domain.report.workflows.image.agent import agent as image_subgraph
from crypto_agent_domain.report.workflows.image.nodes import vision_node


def _parent(checkpointer):
    builder = StateGraph(ReportState)
    builder.add_node("image", image_subgraph)
    builder.add_edge(START, "image")
    builder.add_edge("image", END)
    return builder.compile(checkpointer=checkpointer)


def test_image_subgraph_state_restores_with_parent_checkpointer(tmp_path, monkeypatch):
    calls = []

    async def fake_run_image_agent(args, **kwargs):
        calls.append(args.thread_id)
        return SimpleNamespace(visible_count=0, summary="", report_images={"image": [{"id": "one"}]})

    monkeypatch.setattr(vision_node, "run_image_agent", fake_run_image_agent)
    monkeypatch.setattr(vision_node, "build_report_image_session_store", lambda: object())
    monkeypatch.setattr(
        vision_node,
        "build_default_report_client_provider",
        lambda: SimpleNamespace(http=object()),
    )
    config = {
        "configurable": {
            "thread_id": "thread-image",
            "checkpoint_ns": "tenant-user",
            "user_id": "user",
            "tenant_id": "tenant",
        }
    }

    async def run():
        graph = _parent(FileBackedCheckpointSaver(tmp_path))
        result = await graph.ainvoke(
            {"messages": [], "image_operation": "analyze_chat"},
            config=config,
        )
        assert result["report_images"]["image"][0]["id"] == "one"
        restored_graph = _parent(FileBackedCheckpointSaver(tmp_path))
        root_config = {"configurable": {"thread_id": "thread-image", "checkpoint_ns": ""}}
        snapshot = await restored_graph.aget_state(root_config)
        assert snapshot.values["report_images"]["image"][0]["id"] == "one"

    asyncio.run(run())
    assert calls == ["thread-image"]
