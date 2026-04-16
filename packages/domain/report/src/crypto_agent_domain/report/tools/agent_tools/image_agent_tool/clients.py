from __future__ import annotations

import base64
import io
import json
import os
from http import HTTPStatus
from typing import Any

import docx
import fitz
import openpyxl
from openai import OpenAI

from .constants import SECTION_MAPPING


DASHSCOPE_API_KEY = os.getenv("DASHSCOPE_API_KEY")
API_BASE_URL = "https://dashscope.aliyuncs.com/compatible-mode/v1"
MODEL_NAME = "qwen2.5-vl-72b-instruct"

MODEL_CONFIG = {
    "model": MODEL_NAME,
    "temperature": 0.01,
    "top_p": 0.1,
    "max_tokens": 4096,
}

SYSTEM_PROMPT = """
你是一名密评专家。请分析图片并返回JSON分类与数据提取结果。
输出格式:
{
  "category_code": "代码",
  "description": "简要描述",
  "category_name": "图片名称",
  "structured_data": {}
}
"""


def _bytes_to_base64_data_uri(image_bytes: bytes, mime_type: str = "image/jpeg") -> str:
    b64_str = base64.b64encode(image_bytes).decode("utf-8")
    return f"data:{mime_type};base64,{b64_str}"


def extract_all_images_from_message(message_content: Any) -> list[str]:
    images: list[str] = []
    if not message_content:
        return images
    if isinstance(message_content, list):
        for item in message_content:
            if isinstance(item, dict):
                if item.get("type") == "image_url":
                    url = item.get("image_url", {}).get("url", "")
                    if isinstance(url, str) and url.startswith("data:image"):
                        images.append(url)
                elif item.get("image"):
                    images.append(str(item["image"]))
    elif isinstance(message_content, dict):
        if message_content.get("type") == "image_url":
            url = message_content.get("image_url", {}).get("url", "")
            if isinstance(url, str) and url.startswith("data:image"):
                images.append(url)
    elif isinstance(message_content, str) and message_content.startswith("data:image"):
        images.append(message_content)
    return images


def extract_images_from_stream(file_bytes: bytes, filename: str) -> list[str]:
    if not file_bytes:
        return []
    ext = os.path.splitext(filename)[1].lower()
    file_stream = io.BytesIO(file_bytes)
    images: list[str] = []
    try:
        if ext == ".pdf":
            doc = fitz.open(stream=file_bytes, filetype="pdf")
            for page_index in range(len(doc)):
                page = doc[page_index]
                for img in page.get_images():
                    xref = img[0]
                    base_image = doc.extract_image(xref)
                    if len(base_image["image"]) >= 1024:
                        mime = f"image/{base_image['ext']}"
                        images.append(_bytes_to_base64_data_uri(base_image["image"], mime))
            doc.close()
        elif ext in [".docx", ".doc"]:
            document = docx.Document(file_stream)
            for rel in document.part.rels.values():
                if "image" in rel.target_ref:
                    image_bytes = rel.target_part.blob
                    if len(image_bytes) >= 1024:
                        images.append(_bytes_to_base64_data_uri(image_bytes, rel.target_part.content_type))
        elif ext in [".xlsx", ".xlsm"]:
            wb = openpyxl.load_workbook(file_stream)
            for sheet in wb.worksheets:
                if hasattr(sheet, "_images"):
                    for img in sheet._images:
                        if hasattr(img, "ref"):
                            img.ref.seek(0)
                            img_data = img.ref.read()
                            if len(img_data) >= 1024:
                                images.append(_bytes_to_base64_data_uri(img_data, "image/png"))
        elif ext in [".jpg", ".jpeg", ".png", ".bmp", ".webp"]:
            mime = "image/png" if ext == ".png" else "image/jpeg"
            images.append(_bytes_to_base64_data_uri(file_bytes, mime))
    except Exception:
        return []
    return images


def call_qwen_vl(base64_str: str) -> dict[str, Any]:
    if not DASHSCOPE_API_KEY:
        return {"error": "DASHSCOPE_API_KEY is not configured"}
    image_url = base64_str if base64_str.startswith("data:image") else f"data:image/jpeg;base64,{base64_str}"
    client = OpenAI(api_key=DASHSCOPE_API_KEY, base_url=API_BASE_URL)
    try:
        response = client.chat.completions.create(
            model=MODEL_CONFIG["model"],
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": f"请分析图片。JSON分类代码库：{list(SECTION_MAPPING.keys())}。"},
                        {"type": "image_url", "image_url": {"url": image_url}},
                    ],
                },
            ],
            temperature=MODEL_CONFIG["temperature"],
            top_p=MODEL_CONFIG["top_p"],
            max_tokens=MODEL_CONFIG["max_tokens"],
            response_format={"type": "json_object"},
        )
        content = response.choices[0].message.content or "{}"
        data = json.loads(content.replace("```json", "").replace("```", "").strip())
        code = data.get("category_code", "other")
        return {
            "target_variable": SECTION_MAPPING.get(code, "var_attachments_images"),
            "description": data.get("description", "无描述"),
            "category_name": data.get("category_name", "附件"),
            "structured_data": data.get("structured_data", {}),
            "category_code": code,
        }
    except Exception as exc:
        return {"error": f"{exc}"}


def call_qwen_text(prompt: str, max_tokens: int = 100, temperature: float = 0.1) -> str:
    if not DASHSCOPE_API_KEY:
        return '{"is_extract": false, "confidence": 0.0}'
    client = OpenAI(api_key=DASHSCOPE_API_KEY, base_url=API_BASE_URL)
    response = client.chat.completions.create(
        model=MODEL_CONFIG["model"],
        messages=[{"role": "user", "content": prompt}],
        temperature=temperature,
        top_p=MODEL_CONFIG["top_p"],
        max_tokens=max_tokens,
        response_format={"type": "json_object"},
    )
    return (response.choices[0].message.content or "").replace("```json", "").replace("```", "").strip()

