import fitz  # PyMuPDF
import docx
import openpyxl  # 新增: 用于处理 Excel
import base64
import os
import io
from typing import List


# --- 原有的消息提取逻辑保持不变 ---
def extract_all_images_from_message(message_content) -> List[str]:
    """保持你原有的代码不变"""
    images = []
    if not message_content: return images

    if isinstance(message_content, list):
        for item in message_content:
            if isinstance(item, dict):
                if item.get('type') == 'image_url':
                    url = item.get('image_url', {}).get('url', '')
                    if url and url.startswith('data:image'):
                        images.append(url)
                elif 'image' in item:
                    img_data = item.get('image')
                    if img_data:
                        images.append(img_data)
    elif isinstance(message_content, dict):
        if message_content.get('type') == 'image_url':
            url = message_content.get('image_url', {}).get('url', '')
            if url and url.startswith('data:image'):
                images.append(url)
    elif isinstance(message_content, str):
        if message_content.startswith('data:image'):
            images.append(message_content)
    return images


# --- 新增：文档图片提取核心逻辑 ---

def _bytes_to_base64_data_uri(image_bytes, mime_type="image/jpeg"):
    """辅助函数：二进制转 Base64 Data URI"""
    b64_str = base64.b64encode(image_bytes).decode("utf-8")
    return f"data:{mime_type};base64,{b64_str}"


def extract_images_from_stream(file_bytes: bytes, filename: str) -> List[str]:
    """
    通用入口：直接处理文件二进制数据
    :param file_bytes: 文件的二进制内容
    :param filename: 文件名（用于判断后缀）
    """
    if not file_bytes:
        return []

    ext = os.path.splitext(filename)[1].lower()

    # 将 bytes 转换为 file-like object，因为 docx/openpyxl 需要这个
    file_stream = io.BytesIO(file_bytes)
    images = []

    try:
        if ext == ".pdf":
            # PyMuPDF 支持直接从内存打开: stream=...
            doc = fitz.open(stream=file_bytes, filetype="pdf")
            for page_index in range(len(doc)):
                page = doc[page_index]
                image_list = page.get_images()
                for img in image_list:
                    xref = img[0]
                    base_image = doc.extract_image(xref)
                    if len(base_image["image"]) < 1024: continue
                    mime = f"image/{base_image['ext']}"
                    images.append(_bytes_to_base64_data_uri(base_image["image"], mime))
            doc.close()

        elif ext in [".docx", ".doc"]:
            # python-docx 支持 file-like object
            doc = docx.Document(file_stream)
            for rel in doc.part.rels.values():
                if "image" in rel.target_ref:
                    image_bytes = rel.target_part.blob
                    if len(image_bytes) < 1024: continue
                    images.append(_bytes_to_base64_data_uri(image_bytes, rel.target_part.content_type))

        elif ext in [".xlsx", ".xlsm"]:
            # openpyxl 支持 file-like object
            wb = openpyxl.load_workbook(file_stream)
            for sheet in wb.worksheets:
                if hasattr(sheet, '_images'):
                    for img in sheet._images:
                        # 处理 Excel 图片流
                        img_data = None
                        if hasattr(img, 'ref'):
                            img.ref.seek(0)
                            img_data = img.ref.read()
                        elif hasattr(img, 'image'):  # PIL fallback
                            buf = io.BytesIO()
                            img.image.save(buf, format='PNG')
                            img_data = buf.getvalue()

                        if img_data and len(img_data) > 1024:
                            images.append(_bytes_to_base64_data_uri(img_data, "image/png"))

        elif ext in [".jpg", ".jpeg", ".png", ".bmp", ".webp"]:
            # 纯图片文件
            mime = "image/png" if ext == ".png" else "image/jpeg"
            images.append(_bytes_to_base64_data_uri(file_bytes, mime))

        else:
            print(f"⚠️ 不支持的流格式: {ext}")

    except Exception as e:
        print(f"❌ 解析流失败 ({ext}): {e}")

    return images


# 为了兼容旧代码，保留 extract_images_from_local_file，但让它调用流处理
def extract_images_from_local_file(file_path: str) -> List[str]:
    if not os.path.exists(file_path): return []
    try:
        with open(file_path, "rb") as f:
            content = f.read()
        return extract_images_from_stream(content, file_path)
    except Exception as e:
        print(f"读取本地文件失败: {e}")
        return []