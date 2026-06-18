from __future__ import annotations

from typing import Annotated, Any, TypedDict

from langgraph.graph.message import add_messages


def replace(_old: Any, new: Any) -> Any:
    """LangGraph reducer：始终使用新值覆盖旧值，防止大字段跨 turn 累加。"""
    return new


class ReportState(TypedDict, total=False):
    """orchestrator 上下文工程状态。

    除 messages 外，跨 turn 大字段都使用 replace reducer，避免 LangGraph
    自动把快照、摘要和工具结果持续累加到状态里。
    """

    thread_id: str
    owner_user_id: str
    orchestrator_lifecycle: bool
    intent_kind: str
    question: str
    target_sections: list[str]
    user_text: str
    generated_data_path: str
    data_dir: str
    report_runtime_root: str
    lifecycle_root: str
    template_file: str
    report_draft_path: str
    final_report_path: str
    download_ref: str
    final_message: str
    render_output_dir: str
    render_output_root: str
    writer_output_dir: str
    generation_mode: str
    report_id: str
    parent_version_id: str

    # 跨 turn 持久字段：每次返回新 dict，由 LangGraph 显式覆写。
    snapshot: Annotated[dict[str, Any], replace]
    summaries: Annotated[dict[str, str], replace]
    ctx_artifacts: Annotated[dict[str, dict[str, Any]], replace]

    # 每 turn 重建字段：只保留当前调用需要的紧凑上下文。
    ctx_buffer: Annotated[str, replace]
    current_turn: Annotated[int, replace]
    current_chapter_id: Annotated[str, replace]
    report_session: Annotated[Any, replace]
    user_intent: Annotated[Any, replace]
    service_result: Annotated[Any, replace]
    material_ingestion_result: Annotated[dict[str, Any], replace]
    report_plan: Annotated[list[dict[str, Any]], replace]
    chapter_specs: Annotated[dict[str, Any], replace]
    dependency_map: Annotated[dict[str, list[str]], replace]
    generated_content: Annotated[dict[str, Any], replace]
    writer_batches: Annotated[list[list[str]], replace]
    audit_result: Annotated[Any, replace]
    report_context: Annotated[dict[str, Any], replace]
    edit_plan: Annotated[dict[str, Any], replace]
    section_patch_result: Annotated[dict[str, Any], replace]
    key_info_chapter: Annotated[dict[str, Any], replace]
    collection_source: Annotated[str, replace]
    collection_url: Annotated[str, replace]
    lifecycle_status: Annotated[str, replace]
    lifecycle_error: Annotated[dict[str, Any], replace]
    process_logs_fold_open: Annotated[bool, replace]
    active_report_id: Annotated[str, replace]
    active_version_id: Annotated[str, replace]
    report_generated: Annotated[bool, replace]
    artifact_status: Annotated[str, replace]
    section_count: Annotated[int, replace]
    evidence_count: Annotated[int, replace]
    file_list: Annotated[list[Any], replace]
    current_files: Annotated[list[Any], replace]
    file_content: Annotated[list[Any], replace]
    file_vector_uri: Annotated[list[str], replace]
    key_info: Annotated[dict[str, Any], replace]
    core_info: Annotated[dict[str, Any], replace]
    system_key_info_chapter2: Annotated[dict[str, Any], replace]
    initial_generated_data: Annotated[dict[str, Any], replace]
    chapter_ids: Annotated[list[str], replace]
    resolved_files: Annotated[list[Any], replace]
    text_chunks: Annotated[list[str], replace]
    structured_prompts: Annotated[list[Any], replace]
    structured_extract_enabled: Annotated[bool, replace]
    structured_prompt_depth: Annotated[int, replace]
    structured_max_prompts_per_call: Annotated[int, replace]
    conflict_resolution: Annotated[bool, replace]
    render_context: Annotated[dict[str, Any], replace]

    # 消息历史保留 LangGraph 原生追加行为，实际注入模型时由调用侧取窗口。
    messages: Annotated[list[Any], add_messages]
