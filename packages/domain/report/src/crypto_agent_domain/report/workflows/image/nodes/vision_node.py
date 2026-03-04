import os
import json
import time
import asyncio
import re
import requests
import hashlib
import base64
import io
import threading
from datetime import datetime, timedelta
from typing import List, Dict, Any, Tuple
from PIL import Image
from langchain_core.messages import AIMessage
from langchain_core.runnables import RunnableConfig
from types import SimpleNamespace
from langchain_core.callbacks.manager import adispatch_custom_event

# 引入本地模块
from ..core.processor import call_qwen_vl
from ..utils.extractor import extract_all_images_from_message, extract_images_from_stream
from ..core.config import OPENWEBUI_BASE_URL, OPENWEBUI_API_KEY

# ================= 配置区域 =================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STORAGE_DIR = os.path.join(BASE_DIR, "sessions_data")
os.makedirs(STORAGE_DIR, exist_ok=True)
# 保留策略
MAX_FILE_AGE_SECONDS = 7 * 24 * 60 * 60  # 7天
MAX_STORAGE_SIZE_MB = 10240  # 总目录大小限制 10GB
CLEANUP_INTERVAL_SECONDS = 24 * 60 * 60  # 每天清理一次

_last_cleanup_time = 0
_cleanup_lock = threading.Lock()

# 备用扫描目录
CANDIDATE_UPLOAD_DIRS = [
    "/home/xidian/open-webui-data/uploads",
    "/home/xidian/zxe/CryptoAgent/data/uploads",
    "/app/backend/data/uploads",
]

# 变量名与其对应的中文名称映射
READABLE_NAMES = {
    "var_B_1_table_1": "📑 表B-1 委托证明文件",
    "var_B_2_1": "🏨 表B-2 旅住宿票证",
    "var_B_2_table_2": "📝 表B-3 进场记录",
    "var_B_3_table_1": "🛡️ 表B-4 现场测评授权书",
    "var_B_3_table_2": "⚠️ 表B-4 风险告知书",
    "var_B_3_table_3": "📊 表B-5 测评方案评审",
    "var_B_3_table_4": "📘 表B-6 密评报告评审",
    "var_B_4_1_images": "👥 表B-8 人员考核证明",
    "var_B_5_table_1": "🗂️ 表B-9 系统定级备案",
    "var_2_2_images": "🗺️ 网络拓扑图",
    "var_3_2_3_images": "🔌 测评工具接入点",
    "var_A_1_images": "🏢 物理与环境安全",
    "var_A_2_images": "🌐 网络与通信安全",
    "var_A_3_images": "💻 设备与计算安全",
    "var_A_4_images": "📱 应用与数据安全",
    "var_A_5_images": "📜 管理制度",
    "var_A_6_images": "👥 人员管理",
    "var_A_7_images": "🏗️ 建设与运行",
    "var_A_8_images": "🚨 应急处置",
    "var_certs_images": "💮 商密产品证书",
    "var_agency_images": "🎖️ 机构资质",
    "var_attachments_images": "📂 其他附件"
}


# ================= 结构初始化逻辑 =================
def get_default_b_structure(var_name: str) -> Dict[str, Any]:
    if var_name == "var_B_1_table_1":
        return {"text": {"type": "", "date": "", "firm": "", "money": "", "unit_price": ""}, "images": []}
    elif var_name == "var_B_2_table_2":
        return {"text": {"date_in": "", "date_out": "", "firm": "", "site": "", "personnel": ""}, "images": []}
    elif var_name in ["var_B_3_table_3", "var_B_5_table_1"]:
        return {"text": {"name": "", "date": ""}, "images": []}
    elif var_name == "var_B_3_table_4":
        return {"text": {"date": ""}, "images": []}
    elif var_name in ["var_B_2_1", "var_B_3_table_1", "var_B_3_table_2"]:
        return {"images": []}
    elif var_name == "var_B_4_1_images":
        return []
    return None


# 在 init_complex_vars 函数后添加一个辅助函数
def ensure_b4_1_format(images_data: List) -> List[Dict[str, str]]:
    """
    确保 var_B_4_1_images 符合标准格式
    格式要求: [{img1: "base64...", txt1: "描述1", img2: "...", txt2: "...", img3: "...", txt3: "..."}, ...]
    每个元素必须有完整的6个字段
    """
    formatted_list = []

    for item in images_data:
        if isinstance(item, dict):
            formatted_item = {
                "img1": item.get("img1", ""),
                "txt1": item.get("txt1", ""),
                "img2": item.get("img2", ""),
                "txt2": item.get("txt2", ""),
                "img3": item.get("img3", ""),
                "txt3": item.get("txt3", "")
            }
            formatted_list.append(formatted_item)
        else:
            # 如果不是字典格式，创建一个空的格式化元素
            formatted_list.append({
                "img1": "",
                "txt1": "",
                "img2": "",
                "txt2": "",
                "img3": "",
                "txt3": ""
            })

    return formatted_list

# ================= LLM 意图分类 =================
def classify_extract_intent(user_message: str) -> Tuple[bool, float]:
    """
    使用 Qwen 模型判断用户是否有提取图片的意图
    返回：(是否是提取意图，置信度 0-1)
    """
    # 快速预检查：完全不相关的直接返回
    if not any(kw in user_message for kw in ["图片", "图像", "图", "照片", "截图", "附件", "文件", "文档"]):
        return False, 0.0

    intent_prompt = f"""你是一个意图分类助手。请判断用户输入是否包含"从文档/文件/附件中提取、查看、分析图片"的意图。

用户输入："{user_message}"

请只回答一个 JSON 对象，不要有其他内容：
{{"is_extract": true/false, "confidence": 0.0-1.0}}

判断标准：
- 用户想从文档/文件/附件中提取、查看、分析、显示图片 → true
- 用户询问图片内容、数量、信息 → true
- 普通聊天或其他问题 → false
"""

    try:
        # 调用 Qwen 文本模型（复用 call_qwen_vl，只传文本）
        from ..core.processor import call_qwen_text  # 需要确认是否有这个函数

        response = call_qwen_text(intent_prompt, max_tokens=50, temperature=0.1)

        # 解析 JSON
        import json
        # 提取 JSON 部分（防止模型输出多余内容）
        json_match = re.search(r'\{[^}]+\}', response)
        if json_match:
            result = json.loads(json_match.group())
            is_extract = result.get("is_extract", False)
            confidence = result.get("confidence", 0.5)
            return is_extract, float(confidence)
        else:
            # 降级处理
            return _fallback_keyword_match(user_message)

    except Exception as e:
        print(f"⚠️ LLM 意图分类失败，降级到关键词匹配：{e}")
        return _fallback_keyword_match(user_message)


def _fallback_keyword_match(user_message: str) -> Tuple[bool, float]:
    """降级关键词匹配（LLM 失败时使用）"""
    user_message_lower = user_message.lower()

    keywords = [
        "提取图片", "提取图像", "抽取图片", "拿出图片", "图片提取",
        "显示图片", "图片解析", "文档图片", "文件图片", "所有图片",
        "全部图片", "图片列表", "提取文件图片", "提取文档图片",
        "文件里的图片", "文档里的图片", "附件图片", "图片都",
        "图片.*出来", "图片.*显示", "图片.*看", "文件.*图片",
        "文档.*图片", "图片.*提取", "图片.*解析", "图片.*分析",
        "图片.*内容", "图片.*信息", "图片.*全部", "图片.*所有",
    ]

    # 关键词匹配
    for kw in ["提取图片", "提取图像", "图片提取", "文档图片", "文件图片", "附件图片"]:
        if kw in user_message_lower:
            return True, 0.9

    # 正则匹配
    patterns = [r"提取.*图片", r"抽取.*图片", r"图片.*出来", r"文件.*图片",
                r"文档.*图片", r"图片.*提取", r"图片.*解析", r"图片.*分析"]
    for pattern in patterns:
        if re.search(pattern, user_message_lower):
            return True, 0.8

    # 包含"图片"的请求句
    if "图片" in user_message_lower:
        if any(kw in user_message_lower for kw in ["帮", "请", "能", "可以", "要", "想"]):
            return True, 0.6

    return False, 0.0


# 异步版本（用于 async 上下文）
async def classify_extract_intent_async(user_message: str) -> Tuple[bool, float]:
    """异步版本的意图分类"""
    return await asyncio.to_thread(classify_extract_intent, user_message)



def init_complex_vars(data: dict):
    special_vars = [
        "var_B_1_table_1", "var_B_2_1", "var_B_2_table_2",
        "var_B_3_table_1", "var_B_3_table_2", "var_B_3_table_3",
        "var_B_3_table_4", "var_B_4_1_images", "var_B_5_table_1"
    ]
    for var in special_vars:
        if var not in data:
            data[var] = get_default_b_structure(var)
        else:
            default = get_default_b_structure(var)
            if isinstance(default, dict) and not isinstance(data[var], dict):
                data[var] = default
            elif isinstance(default, list) and not isinstance(data[var], list):
                data[var] = default

        # 特别处理 var_B_4_1_images，确保格式正确
        if var == "var_B_4_1_images":
            if not isinstance(data[var], list):
                data[var] = []
            # 确保格式标准化
            data[var] = ensure_b4_1_format(data[var])

    # 初始化元数据
    if "_meta" not in data:
        data["_meta"] = {
            "processed_file_ids": [],
            "visual_hashes": []
        }


# ================= 辅助函数 =================
def get_session_file_path(thread_id: str) -> str:
    safe_id = re.sub(r'[^a-zA-Z0-9_\-]', '_', thread_id) or "default_user"
    return os.path.join(STORAGE_DIR, f"{safe_id}.json")


def load_session_data(file_path: str) -> dict:
    if not os.path.exists(file_path): return {}
    try:
        if time.time() - os.path.getmtime(file_path) > MAX_FILE_AGE_SECONDS:
            os.remove(file_path)
            return {}
        with open(file_path, "r", encoding="utf-8") as f:
            return json.load(f)
    except:
        return {}


def save_session_data(file_path: str, data: dict):
    try:
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    except Exception as e:
        print(f"❌ 写入 Session 失败: {e}")


def get_visual_fingerprint(base64_str: str) -> str:
    """生成图片视觉指纹"""
    try:
        # 提取base64数据部分
        if "," in base64_str[:50]:
            base64_data = base64_str.split(",", 1)[1]
        else:
            base64_data = base64_str

        img_data = base64.b64decode(base64_data)
        image = Image.open(io.BytesIO(img_data)).convert("RGB")

        # 缩小图像并计算感知哈希
        image = image.resize((16, 16), Image.Resampling.LANCZOS).convert("L")
        pixels = list(image.getdata())
        avg = sum(pixels) / len(pixels)
        bits = "".join(["1" if p > avg else "0" for p in pixels])
        return hex(int(bits, 2))[2:]
    except:
        # 回退到MD5
        return hashlib.md5(base64_str.encode()).hexdigest()


def build_memory_index(storage: dict) -> Dict[str, Dict]:
    """建立图片指纹索引"""
    index = {}
    for var_name, content in storage.items():
        if var_name == "_meta": continue

        items = []
        if isinstance(content, dict) and "images" in content:
            items = content["images"]
        elif isinstance(content, list):
            items = content

        for item in items:
            if var_name == "var_B_4_1_images":
                # 处理 B4.1 的特殊格式
                for img_key, txt_key in [("img1", "txt1"), ("img2", "txt2"), ("img3", "txt3")]:
                    img_b64 = item.get(img_key, "")
                    if img_b64:
                        h = get_visual_fingerprint(img_b64)
                        index[h] = {"txt": item.get(txt_key, ""), "cat": var_name}
            elif "img1" in item:
                # 处理老的人员资质的嵌套结构（如果还有的话）
                for k in ["img1", "img2", "img3"]:
                    if k in item and "img" in item[k]:
                        h = get_visual_fingerprint(item[k]["img"])
                        index[h] = {"txt": item[k].get("txt", ""), "cat": var_name}
            elif "img" in item:
                h = get_visual_fingerprint(item["img"])
                index[h] = {"txt": item.get("txt", ""), "cat": var_name}
    return index


# ================= 核心修改：内存读取替代文件下载 =================
def get_file_bytes(file_info: dict) -> bytes:
    """获取文件内容的二进制流 (Bytes)，不保存到硬盘。"""
    file_id = file_info.get("id", "")
    filename = file_info.get("filename", "") or file_info.get("name", "")
    raw_path = file_info.get("path")

    # 1. 优先读取本地路径
    if raw_path and os.path.exists(raw_path):
        try:
            print(f"📖 读取本地文件: {raw_path}")
            with open(raw_path, "rb") as f:
                return f.read()
        except Exception as e:
            print(f"❌ 本地读取失败: {e}")

    # 2. 尝试 API 内存下载
    if file_id and OPENWEBUI_BASE_URL and OPENWEBUI_API_KEY:
        url = f"{OPENWEBUI_BASE_URL}/api/v1/files/{file_id}/content"
        headers = {"Authorization": f"Bearer {OPENWEBUI_API_KEY}"}

        print(f"⬇️ API 内存读取: {filename} (ID: {file_id})...")
        try:
            resp = requests.get(url, headers=headers, timeout=60)
            if resp.status_code == 200:
                print(f"✅ 获取成功 (大小: {len(resp.content)} bytes)")
                return resp.content
            else:
                print(f"❌ API 失败: {resp.status_code}")
        except Exception as e:
            print(f"❌ API 请求异常: {e}")

    # 3. 备用目录扫描
    possible_names = []
    if file_id and filename: possible_names.append(f"{file_id}_{filename}")
    if file_id: possible_names.append(file_id)
    if filename: possible_names.append(filename)

    for search_dir in CANDIDATE_UPLOAD_DIRS:
        if not os.path.exists(search_dir): continue
        for name in possible_names:
            full_path = os.path.join(search_dir, name)
            if os.path.exists(full_path):
                try:
                    print(f"🔍 备用目录命中: {full_path}")
                    with open(full_path, "rb") as f:
                        return f.read()
                except:
                    pass
    return None


# ================= 主逻辑 Node =================
async def vision_node(state, config: RunnableConfig):
    thread_id = config.get("configurable", {}).get("thread_id", "default_user")
    print(f"\n======== [Vision Node] Thread: {thread_id} ========")

    user_message = ""
    if state.get("messages"):
        last_msg = state["messages"][-1]
        if isinstance(last_msg.content, str):
            user_message = last_msg.content
        elif hasattr(last_msg.content, 'text'):
            user_message = last_msg.content.text

    user_message_lower = user_message.lower()

    # 图片提取关键词
#     extract_keywords = [
#         "提取图片", "提取图像", "抽取图片", "文档中的图片",
#         "把图片拿出来", "图片提取", "显示图片", "图片解析",
#         "从文档里提取图片", "文档图片", "文件图片", "图片全部",
#         "所有图片", "图片列表"
#     ]
#
#     is_extract_mode = any(keyword in user_message_lower for keyword in extract_keywords)
#     if is_extract_mode:
#         print("🎯 检测到图片提取意图，进入图片提取模式")

    # 调用 LLM 进行意图分类
    is_extract_mode, extract_confidence = await classify_extract_intent_async(user_message)

    if is_extract_mode:
        print(f"🎯 [LLM] 检测到图片提取意图 (置信度：{extract_confidence:.2f})，进入图片提取模式")
    else:
        print(f"🔍 [LLM] 非提取意图 (置信度：{extract_confidence:.2f})，进入普通处理模式")

    session_file = get_session_file_path(thread_id)
    current_storage = load_session_data(session_file)
    init_complex_vars(current_storage)

    # 建立历史索引
    history_index = build_memory_index(current_storage)
    processed_files = set(current_storage["_meta"]["processed_file_ids"])
    existing_hashes = set(current_storage["_meta"]["visual_hashes"])

    # 存储不同来源的图片：Tuple[base64, source_type]
    # source_type: "chat" (直接上传) 或 "doc" (文档内提取)
    images_with_source: List[Tuple[str, str]] = []
    cached_display_items: List[Dict] = []
    new_hashes_to_save = set()

    def process_image_entry(img_b64: str, source: str):
        """处理单张图片，包括去重和缓存检查"""
        v_hash = get_visual_fingerprint(img_b64)
        if v_hash in new_hashes_to_save:
            return

        if v_hash in existing_hashes:
            # 已存在图片，使用缓存
            history = history_index.get(v_hash)
            if history and history.get("txt"):
                cached_display_items.append({
                    "type": "cached",
                    "img": img_b64,
                    "txt": history["txt"],
                    "cat": history["cat"],
                    "source": source
                })
                new_hashes_to_save.add(v_hash)
            else:
                # 有指纹但无描述，重新分析
                print(f"⚠️ 图片虽已存在但无描述，重新分析")
                images_with_source.append((img_b64, source))
                new_hashes_to_save.add(v_hash)
        else:
            # 新图片
            images_with_source.append((img_b64, source))
            new_hashes_to_save.add(v_hash)

    # 1. 聊天图片提取 (标记为 "chat")
    if state.get("messages"):
        last_msg = state["messages"][-1]
        chat_imgs = extract_all_images_from_message(last_msg.content)
        if chat_imgs:
            print(f"💬 收到聊天图片: {len(chat_imgs)} 张")
            for img in chat_imgs:
                process_image_entry(img, "chat")

    # 2. 文档文件处理 (标记为 "doc")
    items_to_process = []

    new_file_ids = []


    # 1. 处理已解析的文件内容（OpenWebUI 处理后的）
    processed = state.get("file_content", [])
    if isinstance(processed, list):
        for i in processed:
            if isinstance(i, dict):
                items_to_process.append(i)
                # 🔥 关键修复：收集 ID
                if i.get("id") and i.get("id") not in processed_files:
                    new_file_ids.append(i.get("id"))

    # 2. 处理原始文件列表
    raw_list = state.get("file_list", [])
    if isinstance(raw_list, dict) and "files" in raw_list:
        raw_list = raw_list["files"]
    elif not isinstance(raw_list, list):
        raw_list = [raw_list] if raw_list else []

    # 去重：避免重复处理
    processed_ids = {i.get("id") for i in items_to_process if i.get("id")}

    for item in raw_list:
        if isinstance(item, dict):
            file_id = item.get("id")
            if file_id and file_id in processed_files:
                continue  # 跳过历史已处理的
            if file_id and file_id in processed_ids:
                continue  # 跳过已添加的
            items_to_process.append(item)
            if file_id:
                new_file_ids.append(file_id)

    if items_to_process:
        print(f"📂 待处理文件: {len(items_to_process)} 个")
        for file_info in items_to_process:
            filename = file_info.get("filename", "unknown")

            # 获取内存流
            file_bytes = get_file_bytes(file_info)

            if file_bytes:
                print(f"🚀 开始内存解析: {filename}")
                doc_imgs = extract_images_from_stream(file_bytes, filename)
                if doc_imgs:
                    print(f"   └── 提取到 {len(doc_imgs)} 张图片")
                    for img in doc_imgs:
                        process_image_entry(img, "doc")
                else:
                    print(f"   └── 无图片")
            else:
                print(f"⚠️ 无法读取文件内容: {filename}")

    # 如果没有新图片需要分析且没有缓存图片
    if not images_with_source and not cached_display_items:
        if new_file_ids:
            current_storage["_meta"]["processed_file_ids"].extend(new_file_ids)
            save_session_data(session_file, current_storage)
        print("📭 本次交互无新图片，保持当前状态")
        return {"report_images": current_storage}

    # 3. AI 分析新图片
    ai_results = []
    if images_with_source:
        images_only = [item[0] for item in images_with_source]  # 剥离source
        print(f"📸 开始调用大模型分析 {len(images_only)} 张新图片...")
        tasks = [asyncio.to_thread(call_qwen_vl, img) for img in images_only]
        ai_results = await asyncio.gather(*tasks)

    # 4. 处理与存储
    output_details = []

    # A. 处理AI分析的新图片
    for i, (img_b64, res) in enumerate(zip([item[0] for item in images_with_source], ai_results)):
        source = images_with_source[i][1]  # 取回source

        if "error" in res:
            err_msg = res['error']
            print(f"❌ 图片分析失败: {err_msg}")
            continue

        target_var = res.get('target_variable', 'var_attachments_images')
        description = res.get('description', '无描述')
        category_name = res.get('category_name', '附件')
        structured_data = res.get('structured_data', {})

        figure_order = ""



        # 1. 确定基础编号规则
        if target_var == "var_2_2_images":
            figure_order = "图2-1" # 固定
            # 如果 category_name 为空，给个默认值
            if not category_name or category_name == "附件": 
                category_name = "网络拓扑图"
                
        elif target_var == "var_3_2_3_images":
            figure_order = "图3-1" # 固定
            if not category_name or category_name == "附件":
                category_name = "测评工具接入点示意图"
                
        elif target_var.startswith("var_A_"):
            # 提取 A.x 中的 x
            # var_A_1_images -> 1, var_A_2_images -> 2
            match = re.search(r'var_A_(\d+)_images', target_var)
            if match:
                section_num = match.group(1)
                # 计算当前是该类别的第几张图 (索引 + 1)
                current_list = current_storage.get(target_var, [])
                if not isinstance(current_list, list):
                    current_list = []
                index = len(current_list) + 1
                figure_order = f"图A.{section_num}-{index}"
            else:
                figure_order = "图A.X-X" # 兜底
            
            # 补全 category_name 以防模型没返回
            name_map = {
                "var_A_1_images": "物理与环境安全",
                "var_A_2_images": "网络与通信安全",
                "var_A_3_images": "设备与计算安全",
                "var_A_4_images": "应用与数据安全",
                "var_A_5_images": "管理制度",
                "var_A_6_images": "人员管理",
                "var_A_7_images": "建设与运行",
                "var_A_8_images": "应急处置"
            }
            if not category_name or category_name == "附件":
                category_name = name_map.get(target_var, "测评证据")

        else:
            # 其他类别（如证书、附录B非结构化等）暂时不强制图序，或按需扩展
            figure_order = "" 

        if figure_order:
            display_title = f"{figure_order} {category_name}"
        else:
            display_title = category_name

        # 2. 构建完整的标题字符串 (用于前端展示，可选)
        full_title = f"{figure_order} {category_name}" if figure_order else category_name

        # 辅助函数：获取或初始化列表
        def get_or_init_list(var):
            if var not in current_storage:
                current_storage[var] = []
            if not isinstance(current_storage[var], list):
                current_storage[var] = []
            return current_storage[var]


        # 存储到session
        if target_var in ["var_B_1_table_1", "var_B_2_table_2", "var_B_3_table_3", "var_B_3_table_4", "var_B_5_table_1"]:
            # 表格类结构
            current_storage[target_var]["images"].append({
                "img": img_b64, 
                "txt": description,
                "display_title": display_title
            })
            if structured_data:
                valid_keys = current_storage[target_var]["text"].keys()
                clean_data = {k: v for k, v in structured_data.items() if k in valid_keys and v and v != "/"}
                current_storage[target_var]["text"].update(clean_data)

        elif target_var in ["var_B_2_1", "var_B_3_table_1", "var_B_3_table_2"]:
            current_storage[target_var]["images"].append({
                "img": img_b64, 
                "txt": description,
                "display_title": display_title
            })


        # 在 vision_node 函数的图片处理部分：
        elif target_var == "var_B_4_1_images":
            # 人员资质特殊逻辑
            target_list = ensure_b4_1_format(current_storage[target_var])
            placed = False
            for item in target_list:
                if not item["img1"]:
                    item["img1"] = img_b64
                    item["txt1"] = description
                    item["display_title1"] = display_title
                    placed = True; break
                elif not item["img2"]:
                    item["img2"] = img_b64
                    item["txt2"] = description
                    item["display_title2"] = display_title
                    placed = True; break
                elif not item["img3"]:
                    item["img3"] = img_b64
                    item["txt3"] = description
                    item["display_title3"] = display_title
                    placed = True; break
            if not placed:
                new_item = {
                    "img1": img_b64, "txt1": description, "display_title1": display_title,
                    "img2": "", "txt2": "", "display_title2": "",
                    "img3": "", "txt3": "", "display_title3": ""
                }
                target_list.append(new_item)
            current_storage[target_var] = target_list

        else:
            # 通用列表存储 (附录A及其他)
            target_list = get_or_init_list(target_var)
            target_list.append({
                "img": img_b64, 
                "txt": description,
                "display_title": display_title
            })
            current_storage[target_var] = target_list

        # 添加到输出列表
        output_details.append({ 
            "cat": READABLE_NAMES.get(target_var, target_var),
            "display_title": display_title, # 【修改】传递合成后的标题
            "txt": description,
            "struct": structured_data,
            "source": source
        })

    # B. 处理缓存图片
    for item in cached_display_items:
        # 缓存图片也需要构建 display_title，如果之前没存，这里简单处理直接用 cat 或 txt
        # 假设缓存项里可能没有拆分好的 figure_order，直接使用已有的信息
        cache_title = item.get("display_title") 
        if not cache_title:
             # 如果是旧数据没有 display_title，尝试用 cat 代替，或者保持原样
             cache_title = item.get("cat", "图片")
        
        output_details.append({
            "type": "cached",
            "cat": READABLE_NAMES.get(item["cat"], item["cat"]),
            "display_title": cache_title, # 【修改】
            "txt": item["txt"],
            "struct": None,
            "source": item["source"]
        })

    # 保存session
    if new_file_ids:
        current_storage["_meta"]["processed_file_ids"].extend(new_file_ids)
    current_storage["_meta"]["visual_hashes"].extend(list(new_hashes_to_save))
    save_session_data(session_file, current_storage)
    print(f"💾 Session 已更新: {session_file}")

    # 关键修复：过滤输出消息
    # 规则：只保留 source == "chat" 的条目（直接上传的图片）
    visible_outputs = [d for d in output_details if d["source"] == "chat"]

    if is_extract_mode:
        # 提取模式：显示所有图片
        visible_outputs = output_details
        if not visible_outputs:
            print("📭 文档中没有找到可提取的图片")
            # 给用户反馈
            await adispatch_custom_event(
                "content::custom",
                {"chunk": SimpleNamespace(content="文档中没有找到可提取的图片。")},
                config=config
            )
            return {"report_images": current_storage}
    else:
        # 非提取模式：只显示聊天图片（静默处理文档图片）
        visible_outputs = [d for d in output_details if d["source"] == "chat"]
        if not visible_outputs:
            print("🔕 文档解析模式：静默更新状态")
            return {"report_images": current_storage}


    # 生成用户回复（仅针对直接上传的图片）
    msg_lines = [f"✅ **已分析图片内容:**"]

    for i, detail in enumerate(visible_outputs):
        icon = "🆕" if detail.get("type") != "cached" else "🔄" # 稍微优化一下图标逻辑
        
        # 【修改点 2】在消息中使用 display_title
        title_str = detail.get("display_title", "未命名图片")
        msg_lines.append(f"### {icon} {title_str}")
        msg_lines.append(f"> **内容分析**: {detail['txt']}")
        # if detail.get("struct"):
            # msg_lines.append(f"> **提取数据**: {json.dumps(detail['struct'], ensure_ascii=False)}")
        # msg_lines.append("")

    msg = "\n".join(msg_lines)

    # 使用事件分发返回消息
    await adispatch_custom_event(
        "content::custom",
        {
            "chunk": SimpleNamespace(content=msg)
        },
        config=config
    )

    return {
        "report_images": current_storage
    }


def cleanup_expired_sessions(force=False):
    """清理过期会话文件"""
    global _last_cleanup_time

    with _cleanup_lock:
        now = time.time()

        # 避免频繁清理
        if not force and now - _last_cleanup_time < CLEANUP_INTERVAL_SECONDS:
            return

        _last_cleanup_time = now
        print(f"🧹 开始清理过期会话文件... {datetime.now()}")

        deleted_count = 0
        total_size = 0

        try:
            for filename in os.listdir(STORAGE_DIR):
                if not filename.endswith('.json'):
                    continue

                filepath = os.path.join(STORAGE_DIR, filename)

                try:
                    stat = os.stat(filepath)
                    file_age = now - stat.st_mtime
                    file_size = stat.st_size

                    # 删除过期文件
                    if file_age > MAX_FILE_AGE_SECONDS:
                        os.remove(filepath)
                        deleted_count += 1
                        print(f"  🗑️ 删除过期: {filename} ({file_age // 86400}天)")
                    else:
                        total_size += file_size

                except Exception as e:
                    print(f"  ⚠️ 处理失败 {filename}: {e}")

            # 如果总大小超过限制，删除最旧的文件
            if total_size > MAX_STORAGE_SIZE_MB * 1024 * 1024:
                print(f"  ⚠️ 存储超限 ({total_size // 1024 // 1024}MB)，删除最旧文件...")
                files = [
                    (f, os.path.getmtime(os.path.join(STORAGE_DIR, f)))
                    for f in os.listdir(STORAGE_DIR)
                    if f.endswith('.json')
                ]
                files.sort(key=lambda x: x[1])  # 按时间排序

                # 删除最旧的直到满足限制
                for old_file, _ in files:
                    old_path = os.path.join(STORAGE_DIR, old_file)
                    total_size -= os.path.getsize(old_path)
                    os.remove(old_path)
                    deleted_count += 1
                    if total_size <= MAX_STORAGE_SIZE_MB * 1024 * 1024 * 0.8:  # 留20%余量
                        break

            print(f"✅ 清理完成: 删除 {deleted_count} 个文件")

        except Exception as e:
            print(f"❌ 清理失败: {e}")


# 启动时执行一次清理
cleanup_expired_sessions(force=True)


# 后台定时清理线程
def _cleanup_worker():
    while True:
        time.sleep(CLEANUP_INTERVAL_SECONDS)
        cleanup_expired_sessions()


_cleanup_thread = threading.Thread(target=_cleanup_worker, daemon=True)
_cleanup_thread.start()