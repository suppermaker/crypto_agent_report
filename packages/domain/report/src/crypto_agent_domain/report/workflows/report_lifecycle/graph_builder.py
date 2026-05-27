from __future__ import annotations

from langgraph.graph import END, START, StateGraph

from .context import ReportState
from .nodes import (
    apply_section_patch_node,
    audit_report_node,
    build_edit_plan_node,
    ingest_materials_node,
    load_session_node,
    missing_generation_context_node,
    orchestrator_node,
    parse_intent_node,
    plan_report_node,
    prepare_generation_context_node,
    publish_report_node,
    render_report_node,
    retrieve_report_context_node,
    sync_collected_info_node,
    write_chapters_node,
)
from .routing import _route_after_ingest, _route_intent, _route_lifecycle_gate, _route_start


def build_orchestrator_graph():
    builder = StateGraph(ReportState)
    builder.add_node("orchestrator", orchestrator_node)
    builder.add_node("load_session", load_session_node)
    builder.add_node("parse_intent", parse_intent_node)
    builder.add_node("ingest_materials", ingest_materials_node)
    builder.add_node("sync_collected_info", sync_collected_info_node)
    builder.add_node("prepare_generation_context", prepare_generation_context_node)
    builder.add_node("missing_generation_context", missing_generation_context_node)
    builder.add_node("plan_report", plan_report_node)
    builder.add_node("write_chapters", write_chapters_node)
    builder.add_node("render_report", render_report_node)
    builder.add_node("audit_report", audit_report_node)
    builder.add_node("publish_report", publish_report_node)
    builder.add_node("retrieve_report_context", retrieve_report_context_node)
    builder.add_node("build_edit_plan", build_edit_plan_node)
    builder.add_node("apply_section_patch", apply_section_patch_node)
    builder.add_conditional_edges(START, _route_start, {"load_session": "load_session", "orchestrator": "orchestrator"})
    builder.add_edge("orchestrator", END)
    builder.add_conditional_edges("load_session", _route_lifecycle_gate, {"continue": "parse_intent", "end": END})
    builder.add_conditional_edges(
        "parse_intent",
        _route_intent,
        {
            "ingest_materials": "ingest_materials",
            "prepare_generation_context": "prepare_generation_context",
            "missing_generation_context": "missing_generation_context",
            "retrieve_report_context": "retrieve_report_context",
            "build_edit_plan": "build_edit_plan",
            "orchestrator": "orchestrator",
            "end": END,
        },
    )
    builder.add_conditional_edges(
        "ingest_materials",
        _route_after_ingest,
        {"continue": "plan_report", "sync_collected_info": "sync_collected_info", "end": END},
    )
    builder.add_edge("sync_collected_info", END)
    builder.add_conditional_edges("prepare_generation_context", _route_lifecycle_gate, {"continue": "plan_report", "end": END})
    builder.add_conditional_edges("plan_report", _route_lifecycle_gate, {"continue": "write_chapters", "end": END})
    builder.add_conditional_edges("write_chapters", _route_lifecycle_gate, {"continue": "render_report", "end": END})
    builder.add_conditional_edges("render_report", _route_lifecycle_gate, {"continue": "audit_report", "end": END})
    builder.add_conditional_edges("audit_report", _route_lifecycle_gate, {"continue": "publish_report", "end": END})
    builder.add_edge("publish_report", END)
    builder.add_edge("retrieve_report_context", END)
    builder.add_edge("build_edit_plan", "apply_section_patch")
    builder.add_edge("apply_section_patch", END)
    return builder.compile(name="report_orchestrator")


orchestrator = build_orchestrator_graph()
agent = orchestrator
