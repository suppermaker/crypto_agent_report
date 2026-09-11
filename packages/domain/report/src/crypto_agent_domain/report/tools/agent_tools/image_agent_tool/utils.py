from __future__ import annotations

import base64
import hashlib
import io
from pathlib import Path
from typing import Any

from PIL import Image

from crypto_agent_domain.report.integrations import ReportHttpClient, build_default_report_client_provider
from .constants import CRYPTO_AGENT_SECRET, OPENWEBUI_API_KEY, OPENWEBUI_BASE_API, OPENWEBUI_BASE_URL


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


def get_file_bytes(
    file_info: dict[str, Any],
    http_client: ReportHttpClient | None = None,
    *,
    openwebui_base_url: str | None = None,
    openwebui_api_key: str | None = None,
    agent_secret: str | None = None,
    allowed_roots: list[str] | None = None,
) -> bytes:
    """从附件声明的唯一来源读取字节；读取失败时返回明确错误。"""
    client = http_client or build_default_report_client_provider().http
    file_id = str(file_info.get("id") or "")
    raw_path = file_info.get("path")
    if raw_path:
        path = Path(str(raw_path)).expanduser().resolve(strict=True)
        roots = [Path(root).expanduser().resolve() for root in (allowed_roots or [])]
        if not roots or not any(path.is_relative_to(root) for root in roots):
            raise PermissionError(f"attachment path is outside allowed roots: {path}")
        if not path.is_file():
            raise FileNotFoundError(f"attachment path is not a file: {path}")
        return path.read_bytes()

    base_url = (OPENWEBUI_BASE_URL or OPENWEBUI_BASE_API) if openwebui_base_url is None else openwebui_base_url
    api_key = OPENWEBUI_API_KEY if openwebui_api_key is None else openwebui_api_key
    if not file_id:
        raise ValueError("attachment must declare either `path` or `id`")
    secret = str(CRYPTO_AGENT_SECRET if agent_secret is None else agent_secret).strip()
    if not base_url or (not api_key and not secret):
        raise ValueError("attachment access requires an OpenWebUI base URL and API key or agent secret")

    url = f"{base_url.rstrip('/')}/api/v1/files/{file_id}/content"
    headers = {"Authorization": f"Bearer {api_key}"} if api_key else {"X-Agent-Secret": secret}
    response = client.request_sync(
        "GET",
        url,
        headers=headers,
        timeout=60,
    )
    if response.status_code != 200:
        raise RuntimeError(f"OpenWebUI attachment request failed with status {response.status_code}: {file_id}")
    return response.content
