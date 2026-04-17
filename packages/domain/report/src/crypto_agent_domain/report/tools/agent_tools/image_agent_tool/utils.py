from __future__ import annotations

import base64
import hashlib
import io
import json
import os
import re
import time
from pathlib import Path
from typing import Any

import requests
from PIL import Image

from .clients import call_qwen_text
from .constants import CANDIDATE_UPLOAD_DIRS, MAX_FILE_AGE_SECONDS, OPENWEBUI_API_KEY, OPENWEBUI_BASE_URL


def classify_extract_intent(user_message: str) -> tuple[bool, float]:
    """判断用户是否表达了提取/分析图片的意图。"""
    if not any(kw in user_message for kw in ["图片", "图像", "图", "照片", "截图", "附件", "文件", "文档"]):
        return False, 0.0
    prompt = (
        "请判断用户输入是否有提取/查看/分析图片意图。"
        f'用户输入："{user_message}"。'
        '仅输出JSON: {"is_extract": true/false, "confidence": 0.0-1.0}'
    )
    try:
        response = call_qwen_text(prompt, max_tokens=50, temperature=0.1)
        match = re.search(r"\{[^}]+\}", response or "")
        if not match:
            return False, 0.0
        parsed = json.loads(match.group())
        return bool(parsed.get("is_extract", False)), float(parsed.get("confidence", 0.5))
    except Exception:
        return False, 0.0


def get_visual_fingerprint(base64_str: str) -> str:
    """计算稳定的视觉指纹，用于图片去重。"""
    try:
        payload = base64_str.split(",", 1)[1] if "," in base64_str[:80] else base64_str
        img_data = base64.b64decode(payload)
        image = Image.open(io.BytesIO(img_data)).convert("RGB")
        image = image.resize((16, 16), Image.Resampling.LANCZOS).convert("L")
        pixels = list(image.getdata())
        avg = sum(pixels) / len(pixels)
        bits = "".join(["1" if p > avg else "0" for p in pixels])
        return hex(int(bits, 2))[2:]
    except Exception:
        return hashlib.md5(base64_str.encode()).hexdigest()


def get_default_b_structure(var_name: str) -> dict[str, Any] | list[dict[str, str]] | None:
    """返回附录 B 特殊字段的默认存储结构。"""
    if var_name == "var_B_1_table_1":
        return {"text": {"type": "", "date": "", "firm": "", "money": "", "unit_price": ""}, "images": []}
    if var_name == "var_B_2_table_2":
        return {"text": {"date_in": "", "date_out": "", "firm": "", "site": "", "personnel": ""}, "images": []}
    if var_name in ["var_B_3_table_3", "var_B_5_table_1"]:
        return {"text": {"name": "", "date": ""}, "images": []}
    if var_name == "var_B_3_table_4":
        return {"text": {"date": ""}, "images": []}
    if var_name in ["var_B_2_1", "var_B_3_table_1", "var_B_3_table_2"]:
        return {"images": []}
    if var_name == "var_B_4_1_images":
        return []
    return None


def ensure_b4_1_format(images_data: list[Any]) -> list[dict[str, str]]:
    """将 B4.1 图片槽位规范为固定三列结构。"""
    formatted: list[dict[str, str]] = []
    for item in images_data:
        if isinstance(item, dict):
            formatted.append(
                {
                    "img1": item.get("img1", ""),
                    "txt1": item.get("txt1", ""),
                    "display_title1": item.get("display_title1", ""),
                    "img2": item.get("img2", ""),
                    "txt2": item.get("txt2", ""),
                    "display_title2": item.get("display_title2", ""),
                    "img3": item.get("img3", ""),
                    "txt3": item.get("txt3", ""),
                    "display_title3": item.get("display_title3", ""),
                }
            )
        else:
            formatted.append(
                {
                    "img1": "",
                    "txt1": "",
                    "display_title1": "",
                    "img2": "",
                    "txt2": "",
                    "display_title2": "",
                    "img3": "",
                    "txt3": "",
                    "display_title3": "",
                }
            )
    return formatted


def init_complex_vars(data: dict[str, Any]) -> None:
    """初始化复杂报告变量和元数据容器。"""
    special_vars = [
        "var_B_1_table_1",
        "var_B_2_1",
        "var_B_2_table_2",
        "var_B_3_table_1",
        "var_B_3_table_2",
        "var_B_3_table_3",
        "var_B_3_table_4",
        "var_B_4_1_images",
        "var_B_5_table_1",
    ]
    for var in special_vars:
        default = get_default_b_structure(var)
        if var not in data:
            data[var] = default
        elif isinstance(default, dict) and not isinstance(data[var], dict):
            data[var] = default
        elif isinstance(default, list) and not isinstance(data[var], list):
            data[var] = default
        if var == "var_B_4_1_images":
            if not isinstance(data[var], list):
                data[var] = []
            data[var] = ensure_b4_1_format(data[var])
    if "_meta" not in data:
        data["_meta"] = {"processed_file_ids": [], "visual_hashes": []}


def load_session_data(path: Path) -> dict[str, Any]:
    """加载会话 JSON，并在过期时清理缓存文件。"""
    if not path.exists():
        return {}
    try:
        if time.time() - path.stat().st_mtime > MAX_FILE_AGE_SECONDS:
            path.unlink(missing_ok=True)
            return {}
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return {}


def save_session_data(path: Path, data: dict[str, Any]) -> None:
    """将会话存储以 UTF-8 JSON 持久化到磁盘。"""
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def build_memory_index(storage: dict[str, Any]) -> dict[str, dict[str, str]]:
    """构建 指纹->历史描述 索引，供缓存复用。"""
    index: dict[str, dict[str, str]] = {}
    for var_name, content in storage.items():
        if var_name == "_meta":
            continue
        items: list[dict[str, Any]] = []
        if isinstance(content, dict) and isinstance(content.get("images"), list):
            items = content["images"]
        elif isinstance(content, list):
            items = content
        for item in items:
            if not isinstance(item, dict):
                continue
            if var_name == "var_B_4_1_images":
                for img_key, txt_key in [("img1", "txt1"), ("img2", "txt2"), ("img3", "txt3")]:
                    if item.get(img_key):
                        index[get_visual_fingerprint(item[img_key])] = {"txt": item.get(txt_key, ""), "cat": var_name}
            elif item.get("img"):
                index[get_visual_fingerprint(item["img"])] = {"txt": item.get("txt", ""), "cat": var_name}
    return index


def get_file_bytes(file_info: dict[str, Any]) -> bytes | None:
    """优先走 API 获取文件字节，失败再走本地兜底路径。"""
    file_id = file_info.get("id", "")
    filename = file_info.get("filename", "") or file_info.get("name", "")
    raw_path = file_info.get("path")
    print(
        "[image_agent_tool.get_file_bytes] start",
        {"file_id": file_id, "filename": filename, "has_raw_path": bool(raw_path)},
    )

    # 优先通过 OpenWebUI API 读取附件内容，避免把用户上传文件误当本地 cwd 路径
    if file_id and OPENWEBUI_BASE_URL and OPENWEBUI_API_KEY:
        url = f"{OPENWEBUI_BASE_URL}/api/v1/files/{file_id}/content"
        headers = {"Authorization": f"Bearer {OPENWEBUI_API_KEY}"}
        try:
            resp = requests.get(url, headers=headers, timeout=60)
            if resp.status_code == 200:
                print(
                    "[image_agent_tool.get_file_bytes] api hit",
                    {"file_id": file_id, "bytes": len(resp.content)},
                )
                return resp.content
            print(
                "[image_agent_tool.get_file_bytes] api non-200",
                {"file_id": file_id, "status_code": resp.status_code},
            )
        except Exception:
            print("[image_agent_tool.get_file_bytes] api exception", {"file_id": file_id})
            pass

    # API 失败时再尝试本地路径
    if raw_path and os.path.exists(raw_path):
        try:
            data = Path(raw_path).read_bytes()
            print(
                "[image_agent_tool.get_file_bytes] local path hit",
                {"raw_path": raw_path, "bytes": len(data)},
            )
            return data
        except Exception:
            print("[image_agent_tool.get_file_bytes] local path exception", {"raw_path": raw_path})
            pass
    possible_names = []
    if file_id and filename:
        possible_names.append(f"{file_id}_{filename}")
    if file_id:
        possible_names.append(file_id)
    if filename:
        possible_names.append(filename)
    for search_dir in CANDIDATE_UPLOAD_DIRS:
        if not os.path.exists(search_dir):
            continue
        for name in possible_names:
            target = Path(search_dir) / name
            if target.exists():
                try:
                    data = target.read_bytes()
                    print(
                        "[image_agent_tool.get_file_bytes] fallback dir hit",
                        {"target": str(target), "bytes": len(data)},
                    )
                    return data
                except Exception:
                    continue
    print(
        "[image_agent_tool.get_file_bytes] miss",
        {"file_id": file_id, "filename": filename},
    )
    return None

