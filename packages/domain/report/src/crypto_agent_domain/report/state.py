from __future__ import annotations

from typing import Annotated, Any, TypedDict

from langgraph.graph.message import add_messages


def replace(_old: Any, new: Any) -> Any:
    """Replace large cross-turn values instead of letting LangGraph accumulate them."""
    return new


class ReportState(TypedDict, total=False):
    """Canonical state contract shared by the report root graph and all subgraphs."""

    messages: Annotated[list[Any], add_messages]
    tenant_id: str
    thread_id: str
    owner_user_id: str
    user_input: str
    user_text: str
    question: str
    target_sections: list[str]

    orchestrator_lifecycle: bool
    intent_kind: str
    lifecycle_status: Annotated[str, replace]
    lifecycle_error: Annotated[dict[str, Any], replace]
    report_session: Annotated[Any, replace]
    user_intent: Annotated[Any, replace]
    service_result: Annotated[Any, replace]
    route_decision: Annotated[dict[str, Any], replace]
    jev_shadow_observation: Annotated[dict[str, Any], replace]
    event_memory_status: Annotated[str, replace]
    event_memory_error: Annotated[dict[str, Any], replace]

    uploaded_files: Annotated[list[Any], replace]
    file_list: Annotated[list[Any], replace]
    current_files: Annotated[list[Any], replace]
    file_content: Annotated[list[Any], replace]
    resolved_files: Annotated[list[Any], replace]
    file_vector_uri: Annotated[list[str], replace]
    attachment_parse_errors: Annotated[list[str], replace]

    material_corpus_id: Annotated[str, replace]
    material_extraction_corpus_id: Annotated[str, replace]
    material_revision_id: Annotated[str, replace]
    material_text_sources: Annotated[list[Any], replace]
    material_evidence_ids: Annotated[list[str], replace]
    material_ingestion_result: Annotated[dict[str, Any], replace]
    stale_memory_ids: Annotated[list[str], replace]
    structured_extract_enabled: Annotated[bool, replace]

    key_info: Annotated[dict[str, Any], replace]
    core_info: Annotated[dict[str, Any], replace]
    key_info_chapter: Annotated[dict[str, Any], replace]
    system_key_info_chapter2: Annotated[dict[str, Any], replace]
    assessment_object_registry: Annotated[dict[str, Any], replace]
    collection_source: Annotated[str, replace]
    collection_url: Annotated[str, replace]

    snapshot: Annotated[dict[str, Any], replace]
    summaries: Annotated[dict[str, str], replace]
    ctx_artifacts: Annotated[dict[str, dict[str, Any]], replace]
    ctx_buffer: Annotated[str, replace]
    current_turn: Annotated[int, replace]
    current_chapter_id: Annotated[str, replace]
    prev_chapter_id: Annotated[str, replace]
    current_task_prompt: Annotated[str, replace]
    section_task: Annotated[dict[str, Any], replace]
    ctx_artifacts_root: str
    process_logs_fold_open: Annotated[bool, replace]

    report_plan: Annotated[list[dict[str, Any]], replace]
    chapter_specs: Annotated[dict[str, Any], replace]
    dependency_map: Annotated[dict[str, list[str]], replace]
    writer_batches: Annotated[list[list[str]], replace]
    generated_content: Annotated[dict[str, Any], replace]
    initial_generated_data: Annotated[dict[str, Any], replace]
    chapter_ids: Annotated[list[str], replace]
    section_evidence_map: Annotated[dict[str, list[str]], replace]
    section_dependency_map: Annotated[dict[str, list[str]], replace]
    retrieval_manifest_path: Annotated[str, replace]
    chapter_evidence_bundles: Annotated[dict[str, Any], replace]
    evidence_quality_reports: Annotated[dict[str, Any], replace]
    model_usage: Annotated[list[dict[str, Any]], replace]
    model_calls: Annotated[int, replace]
    accounted_tokens: Annotated[int, replace]
    extraction_quality_report: Annotated[dict[str, Any], replace]
    audit_result: Annotated[Any, replace]
    report_context: Annotated[dict[str, Any], replace]
    edit_plan: Annotated[dict[str, Any], replace]
    section_patch_result: Annotated[dict[str, Any], replace]

    report_runtime_root: str
    lifecycle_root: str
    data_dir: str
    template_file: str
    generated_data_path: str | None
    writer_run_id: Annotated[str | None, replace]
    render_output_dir: str
    render_output_root: str
    writer_output_dir: str
    writer_max_concurrency: int
    writer_llm: Any
    generation_mode: str
    render_context: Annotated[dict[str, Any], replace]
    report_draft_path: str
    final_report_path: str
    download_ref: str
    final_message: str

    report_id: str
    parent_version_id: str
    active_report_id: Annotated[str, replace]
    active_version_id: Annotated[str, replace]
    report_generated: Annotated[bool, replace]
    artifact_status: Annotated[str, replace]
    section_count: Annotated[int, replace]
    evidence_count: Annotated[int, replace]

    image_extract_mode: Annotated[bool, replace]
    image_operation: Annotated[str, replace]
    report_images: Annotated[dict[str, Any], replace]
