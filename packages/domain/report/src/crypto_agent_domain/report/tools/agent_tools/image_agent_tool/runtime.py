from __future__ import annotations

import asyncio
import re
from typing import Any

from crypto_agent_domain.report.integrations import ReportHttpClient, build_default_report_client_provider
from ...sessions import ToolSessionStore, scoped_image_session_key
from .clients import call_qwen_vl, extract_all_images_from_message, extract_images_from_stream
from .constants import (
    CRYPTO_AGENT_SECRET,
    IMAGE_AGENT_EMPTY_SUMMARY,
    OPENWEBUI_BASE_API,
    READABLE_NAMES,
)
from .types import ImageAgentInput, ImageAgentOutput
from .utils import (
    build_memory_index,
    ensure_b4_1_format,
    get_file_bytes,
    get_visual_fingerprint,
    init_complex_vars,
)


def _session_key(tenant_id: str, user_id: str, thread_id: str) -> str:
    """Map trusted execution identity to the physical session key."""
    return scoped_image_session_key(tenant_id, user_id, thread_id)


def _get_or_init_list(storage: dict[str, Any], var_name: str) -> list[dict[str, Any]]:
    """确保 storage 中存在可写的通用列表桶。"""
    if var_name not in storage or not isinstance(storage[var_name], list):
        storage[var_name] = []
    return storage[var_name]


def _normalize_file_name(file_info: dict[str, Any]) -> str:
    """兼容多种字段结构读取文件名。"""
    return (
        file_info.get("filename")
        or file_info.get("name")
        or (file_info.get("data") or {}).get("filename")
        or "unknown"
    )


async def _resolve_file_content_by_ids(
    file_list: list[dict[str, Any]],
    http_client: ReportHttpClient,
) -> list[dict[str, Any]]:
    """
    Mirror preprocessor `vector_files` behavior:
    resolve raw file ids into detailed file content records via agent_file API.
    """
    if not OPENWEBUI_BASE_API or not CRYPTO_AGENT_SECRET:
        return []
    ids = [item.get("id") for item in file_list if isinstance(item, dict) and item.get("id")]
    if not ids:
        return []

    url = f"{OPENWEBUI_BASE_API}/api/v1/agent_file/get_file_info"
    resp = await http_client.get(
        url,
        headers={"X-Agent-Secret": CRYPTO_AGENT_SECRET},
        params={"ids": ids},
        timeout=60,
    )
    if resp.status_code != 200:
        raise RuntimeError(f"agent_file API failed with status {resp.status_code}")
    data = resp.json()
    if not isinstance(data, list) or any(not isinstance(item, dict) for item in data):
        raise ValueError("agent_file API must return a list of file objects")
    return data


def _format_display_title(target_var: str, category_name: str, storage: dict[str, Any]) -> str:
    """按报告分类规则生成前端展示标题。"""
    # 与 workflows/image/nodes/vision_node.py 对齐的图序规则
    if target_var == "var_2_2_images":
        fixed_name = category_name if (category_name and category_name != "附件") else "网络拓扑图"
        return f"图2-1 {fixed_name}"
    if target_var == "var_3_2_3_images":
        fixed_name = category_name if (category_name and category_name != "附件") else "测评工具接入点示意图"
        return f"图3-1 {fixed_name}"
    if target_var.startswith("var_A_"):
        match = re.search(r"var_A_(\d+)_images", target_var)
        if match:
            idx = len(storage.get(target_var, [])) + 1
            if not category_name or category_name == "附件":
                category_name = READABLE_NAMES.get(target_var, "测评证据")
            return f"图A.{match.group(1)}-{idx} {category_name}"
        # 保留与 vision_node 一致的默认前缀
        default_name = category_name if (category_name and category_name != "附件") else "测评证据"
        return f"图A.X-X {default_name}"
    return category_name


def _store_image_result(
    storage: dict[str, Any],
    target_var: str,
    img_b64: str,
    description: str,
    structured_data: dict[str, Any],
    display_title: str,
) -> None:
    """把单张分析结果写入对应报告字段。"""
    if target_var in ["var_B_1_table_1", "var_B_2_table_2", "var_B_3_table_3", "var_B_3_table_4", "var_B_5_table_1"]:
        storage[target_var]["images"].append({"img": img_b64, "txt": description, "display_title": display_title})
        if structured_data:
            valid = storage[target_var]["text"].keys()
            clean = {k: v for k, v in structured_data.items() if k in valid and v and v != "/"}
            storage[target_var]["text"].update(clean)
        return
    if target_var in ["var_B_2_1", "var_B_3_table_1", "var_B_3_table_2"]:
        storage[target_var]["images"].append({"img": img_b64, "txt": description, "display_title": display_title})
        return
    if target_var == "var_B_4_1_images":
        target = ensure_b4_1_format(storage[target_var])
        placed = False
        for item in target:
            if not item["img1"]:
                item["img1"], item["txt1"], item["display_title1"] = img_b64, description, display_title
                placed = True
                break
            if not item["img2"]:
                item["img2"], item["txt2"], item["display_title2"] = img_b64, description, display_title
                placed = True
                break
            if not item["img3"]:
                item["img3"], item["txt3"], item["display_title3"] = img_b64, description, display_title
                placed = True
                break
        if not placed:
            target.append(
                {
                    "img1": img_b64,
                    "txt1": description,
                    "display_title1": display_title,
                    "img2": "",
                    "txt2": "",
                    "display_title2": "",
                    "img3": "",
                    "txt3": "",
                    "display_title3": "",
                }
            )
        storage[target_var] = target
        return
    _get_or_init_list(storage, target_var).append({"img": img_b64, "txt": description, "display_title": display_title})


async def run_image_agent(
    args: ImageAgentInput,
    session_store: ToolSessionStore,
    http_client: ReportHttpClient | None = None,
    on_progress=None,
    allowed_roots: list[str] | None = None,
    tenant_id: str | None = None,
    user_id: str | None = None,
) -> ImageAgentOutput:
    """主流程：收集图片、去重、分析、落盘并生成摘要。"""
    client = http_client or build_default_report_client_provider().http
    print(
        "[image_agent_tool.run_image_agent] start",
        {
            "thread_id": args.thread_id,
            "message_len": len(args.message or ""),
            "file_list_count": len(args.file_list),
            "file_content_count": len(args.file_content),
            "has_message_content": args.message_content is not None,
            "force_extract_mode": args.force_extract_mode,
        },
    )
    session_key = _session_key(tenant_id or "", user_id or "", args.thread_id or "")
    session_file = session_store.path_for(session_key)
    storage = await session_store.load(session_key)
    init_complex_vars(storage)

    operation = "extract_document" if args.force_extract_mode is True else args.operation
    if operation not in {"analyze_chat", "ingest_document", "extract_document"}:
        raise ValueError(f"unsupported image operation: {operation}")
    is_extract_mode = operation == "extract_document"

    history_index = build_memory_index(storage)
    existing_hashes = set(storage["_meta"]["visual_hashes"])
    processed_files = set(storage["_meta"]["processed_file_ids"])
    new_file_ids: list[str] = []

    images_with_source: list[tuple[str, str]] = []
    cached_display_items: list[dict[str, Any]] = []
    new_hashes: set[str] = set()

    def process_image_entry(img_b64: str, source: str) -> None:
        v_hash = get_visual_fingerprint(img_b64)
        if v_hash in new_hashes:
            return
        if v_hash in existing_hashes:
            hist = history_index.get(v_hash)
            if hist and hist.get("txt"):
                cached_display_items.append({"type": "cached", "img": img_b64, "txt": hist["txt"], "cat": hist["cat"], "source": source})
                new_hashes.add(v_hash)
            else:
                images_with_source.append((img_b64, source))
                new_hashes.add(v_hash)
        else:
            images_with_source.append((img_b64, source))
            new_hashes.add(v_hash)

    # 1) 从多模态消息内容中提取聊天图片。
    for img in extract_all_images_from_message(args.message_content):
        process_image_entry(img, "chat")
    print(
        "[image_agent_tool.run_image_agent] chat images parsed",
        {"count": len(images_with_source)},
    )

    # 2) 组装待处理文件记录（优先使用 file_content）。
    normalized_file_content = [item for item in args.file_content if isinstance(item, dict)]
    if not normalized_file_content and args.file_list:
        resolved = await _resolve_file_content_by_ids(args.file_list, client)
        if resolved:
            normalized_file_content = resolved
            print(
                "[image_agent_tool.run_image_agent] file_content resolved from agent_file api",
                {"resolved_count": len(resolved)},
            )

    items_to_process: list[dict[str, Any]] = []
    queued_file_ids: set[str] = set()
    for item in normalized_file_content:
        if isinstance(item, dict):
            fid = str(item.get("id") or "")
            if fid and fid in processed_files:
                continue
            items_to_process.append(item)
            if fid:
                new_file_ids.append(fid)
                queued_file_ids.add(fid)
    for item in args.file_list:
        if isinstance(item, dict):
            fid = str(item.get("id") or "")
            if fid and (fid in processed_files or fid in queued_file_ids):
                continue
            items_to_process.append(item)
            if fid:
                new_file_ids.append(fid)

    # 3) 从待处理文件中提取内嵌图片。
    for file_info in items_to_process:
        filename = _normalize_file_name(file_info)
        file_bytes = await asyncio.to_thread(
            get_file_bytes,
            file_info,
            client,
            allowed_roots=allowed_roots,
        )
        for img in extract_images_from_stream(file_bytes, filename):
            process_image_entry(img, "doc")
    print(
        "[image_agent_tool.run_image_agent] total images queued",
        {
            "extract_mode": is_extract_mode,
            "queued_for_ai": len(images_with_source),
            "cached_count": len(cached_display_items),
            "items_to_process": len(items_to_process),
        },
    )

    # 4) 仅对新增/未命中缓存的图片调用视觉模型。
    ai_results: list[dict[str, Any]] = []
    if images_with_source:
        if on_progress:
            on_progress({"stage": "analyzing", "count": len(images_with_source)})
        ai_results = await asyncio.gather(*[asyncio.to_thread(call_qwen_vl, img) for img, _ in images_with_source])

    # 5) Commit all newly analyzed images against the latest session value. The
    # model calls deliberately happen outside the lock; only the mutation is serialized.
    details: list[dict[str, Any]] = []
    committed_details: list[dict[str, Any]] = []

    def commit(latest: dict[str, Any]) -> dict[str, Any]:
        init_complex_vars(latest)
        latest_hashes = set(latest["_meta"]["visual_hashes"])
        for (img_b64, source), result in zip(images_with_source, ai_results, strict=True):
            visual_hash = get_visual_fingerprint(img_b64)
            if visual_hash in latest_hashes:
                continue
            target_var = result["target_variable"]
            description = result["description"]
            category_name = result["category_name"]
            structured_data = result["structured_data"]
            display_title = _format_display_title(target_var, category_name, latest)
            _store_image_result(latest, target_var, img_b64, description, structured_data, display_title)
            latest_hashes.add(visual_hash)
            committed_details.append(
                {
                    "type": "new",
                    "cat": READABLE_NAMES.get(target_var, target_var),
                    "display_title": display_title,
                    "txt": description,
                    "struct": structured_data,
                    "source": source,
                }
            )
        processed = set(latest["_meta"]["processed_file_ids"])
        latest["_meta"]["processed_file_ids"].extend(fid for fid in new_file_ids if fid not in processed)
        latest["_meta"]["visual_hashes"] = list(latest_hashes)
        return latest

    storage = await session_store.update(session_key, commit)
    details.extend(committed_details)

    for item in cached_display_items:
        details.append(
            {
                "type": "cached",
                "cat": READABLE_NAMES.get(item["cat"], item["cat"]),
                "display_title": item.get("display_title") or item.get("cat", "图片"),
                "txt": item["txt"],
                "struct": None,
                "source": item["source"],
            }
        )

    visible = _visible_details(details, operation)

    if visible:
        # 不要汇总式输出：每张图片生成一个独立展示块
        blocks: list[str] = []
        for detail in visible:
            icon = "🆕" if detail.get("type") != "cached" else "🔄"
            title_str = detail.get("display_title", "未命名图片")
            txt = detail.get("txt", "")
            blocks.append(f"### {icon} {title_str}\n> **内容分析**: {txt}")
        summary = "\n\n".join(blocks)
    else:
        summary = IMAGE_AGENT_EMPTY_SUMMARY
    print(
        "[image_agent_tool.run_image_agent] done",
        {
            "thread_id": args.thread_id,
            "analyzed_count": len(images_with_source),
            "visible_count": len(visible),
            "session_file": str(session_file),
        },
    )

    return ImageAgentOutput(
        thread_id=args.thread_id,
        session_file=str(session_file),
        extract_mode=is_extract_mode,
        analyzed_count=len(images_with_source),
        visible_count=len(visible),
        summary=summary,
        details=visible,
        report_images=storage,
    )


def _visible_details(details: list[dict[str, Any]], operation: str) -> list[dict[str, Any]]:
    if operation == "extract_document":
        return details
    if operation == "analyze_chat":
        return [item for item in details if item["source"] == "chat"]
    if operation == "ingest_document":
        return []
    raise ValueError(f"unsupported image operation: {operation}")
