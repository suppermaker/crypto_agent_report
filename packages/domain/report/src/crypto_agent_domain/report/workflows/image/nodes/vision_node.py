import os
import json
import time
import asyncio
import re
import base64
import io
import hashlib
from types import SimpleNamespace
from typing import List, Dict, Any, Tuple
from PIL import Image
from langchain_core.messages import AIMessage
from langchain_core.runnables import RunnableConfig
from ..core.processor import call_qwen_vl
from ..utils.extractor import extract_all_images_from_message, extract_images_from_local_file
from langchain_core.callbacks.manager import adispatch_custom_event

# ================= 配置区域 =================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STORAGE_DIR = os.path.join(BASE_DIR, "sessions_data")
os.makedirs(STORAGE_DIR, exist_ok=True)
MAX_FILE_AGE_SECONDS = 24 * 60 * 60

CANDIDATE_UPLOAD_DIRS = [
    "/home/xidian/open-webui-data/uploads",
    "/home/xidian/zxe/CryptoAgent/data/uploads",
    "/app/backend/data/uploads",
]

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


# ================= 结构初始化 =================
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
    if "_meta" not in data:
        data["_meta"] = {"processed_file_ids": [], "visual_hashes": []}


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
        print(f"❌ 写入失败: {e}")


def _resolve_file_path(file_info: dict) -> str:
    raw_path = file_info.get("path")
    file_id = file_info.get("id", "")
    filename = file_info.get("filename", "") or file_info.get("name", "")
    if raw_path and os.path.exists(raw_path): return raw_path
    possible_names = []
    if file_id and filename: possible_names.append(f"{file_id}_{filename}")
    if file_id: possible_names.append(file_id)
    if filename: possible_names.append(filename)
    for search_dir in CANDIDATE_UPLOAD_DIRS:
        if not os.path.exists(search_dir): continue
        for name in possible_names:
            full_path = os.path.join(search_dir, name)
            if os.path.exists(full_path): return full_path
    return None


def get_visual_fingerprint(base64_str: str) -> str:
    try:
        if "," in base64_str[:50]:
            base64_data = base64_str.split(",", 1)[1]
        else:
            base64_data = base64_str
        img_data = base64.b64decode(base64_data)
        image = Image.open(io.BytesIO(img_data)).convert("RGB")
        image = image.resize((16, 16), Image.Resampling.LANCZOS).convert("L")
        pixels = list(image.getdata())
        avg = sum(pixels) / len(pixels)
        bits = "".join(["1" if p > avg else "0" for p in pixels])
        return hex(int(bits, 2))[2:]
    except:
        return hashlib.md5(base64_str.encode()).hexdigest()


def build_memory_index(storage: dict) -> Dict[str, Dict]:
    index = {}
    for var_name, content in storage.items():
        if var_name == "_meta": continue
        items = []
        if isinstance(content, dict) and "images" in content:
            items = content["images"]
        elif isinstance(content, list):
            items = content

        for item in items:
            if "img1" in item:
                for k in ["img1", "img2", "img3"]:
                    if k in item and "img" in item[k]:
                        h = get_visual_fingerprint(item[k]["img"])
                        index[h] = {"txt": item[k].get("txt", ""), "cat": var_name}
            elif "img" in item:
                h = get_visual_fingerprint(item["img"])
                index[h] = {"txt": item.get("txt", ""), "cat": var_name}
    return index


# ================= 主逻辑 Node =================
async def vision_node(state, config: RunnableConfig):
    thread_id = config.get("configurable", {}).get("thread_id", "default_user")
    print(f"\n======== [Vision Node] Thread: {thread_id} ========")

    session_file = get_session_file_path(thread_id)
    current_storage = load_session_data(session_file)
    init_complex_vars(current_storage)

    # 1. 建立索引
    history_index = build_memory_index(current_storage)

    processed_files = set(current_storage["_meta"]["processed_file_ids"])
    existing_hashes = set(current_storage["_meta"]["visual_hashes"])

    # 这里的 list 存储 Tuple: (base64, source_type)
    # source_type: "chat" 或 "doc"
    images_to_analyze_with_source: List[Tuple[str, str]] = []

    # 缓存回显项也需要带上 source，方便过滤
    cached_display_items: List[Dict] = []

    new_hashes_to_save = set()

    # 核心处理函数：增加了 source 参数
    def process_image_entry(img_b64, source: str):
        v_hash = get_visual_fingerprint(img_b64)
        if v_hash in new_hashes_to_save: return

        if v_hash in existing_hashes:
            history = history_index.get(v_hash)
            if history and history.get("txt"):
                cached_display_items.append({
                    "type": "cached",
                    "img": img_b64,
                    "txt": history["txt"],
                    "cat": history["cat"],
                    "source": source  # <--- 标记来源
                })
                new_hashes_to_save.add(v_hash)
            else:
                # 强制重跑
                print(f"⚠️ 图片虽已存在但无描述，重新分析")
                images_to_analyze_with_source.append((img_b64, source))
                new_hashes_to_save.add(v_hash)
        else:
            # 新图
            images_to_analyze_with_source.append((img_b64, source))
            new_hashes_to_save.add(v_hash)

    # 1. 聊天记录提取 (标记为 chat)
    if state.get("messages"):
        last_msg = state["messages"][-1]
        if hasattr(last_msg, "content"):
            for img in extract_all_images_from_message(last_msg.content):
                process_image_entry(img, source="chat")  # <--- 关键

    # 2. 文件提取 (标记为 doc)
    raw_list = state.get("file_list", [])
    if isinstance(raw_list, dict) and "files" in raw_list:
        raw_list = raw_list["files"]
    elif not isinstance(raw_list, list):
        raw_list = [raw_list] if raw_list else []

    processed_legacy = state.get("file_content", [])
    if isinstance(processed_legacy, list): raw_list.extend([i for i in processed_legacy if isinstance(i, dict)])

    new_file_ids = []
    items_to_read = []
    for item in raw_list:
        if not isinstance(item, dict): continue
        fid = item.get("id")
        if fid and fid in processed_files: continue
        items_to_read.append(item)
        if fid: new_file_ids.append(fid)

    if items_to_read:
        print(f"📂 读取 {len(items_to_read)} 个新文件...")
        for file_info in items_to_read:
            path = _resolve_file_path(file_info)
            if path:
                for img in extract_images_from_local_file(path):
                    process_image_entry(img, source="doc")  # <--- 关键

    # 如果没有任何待处理图片和缓存图片
    if not images_to_analyze_with_source and not cached_display_items:
        if new_file_ids:
            current_storage["_meta"]["processed_file_ids"].extend(new_file_ids)
            save_session_data(session_file, current_storage)
        # 没有任何来源的图片 -> 静默返回
        return {"report_images": current_storage}

    # 执行 AI 分析
    ai_results = []
    images_only = [item[0] for item in images_to_analyze_with_source]  # 剥离 source 给 AI

    if images_only:
        print(f"📸 调用 AI 分析 {len(images_only)} 张新图...")
        tasks = [asyncio.to_thread(call_qwen_vl, img) for img in images_only]
        ai_results = await asyncio.gather(*tasks)

    # 结果处理容器
    output_details = []

    # A. 处理新分析结果 (入库 + 准备展示)
    # 注意：这里我们要把 source 重新对齐回来
    for i, (img, res) in enumerate(zip(images_only, ai_results)):
        source = images_to_analyze_with_source[i][1]  # 取回 source

        if "error" in res: continue
        target_var = res.get('target_variable', 'var_attachments_images')
        desc = res.get('description', '无描述')
        struct = res.get('structured_data', {})

        # --- 存储逻辑 (所有来源都存) ---
        if target_var in ["var_B_1_table_1", "var_B_2_table_2", "var_B_3_table_3", "var_B_3_table_4",
                          "var_B_5_table_1"]:
            current_storage[target_var]["images"].append({"img": img, "txt": desc})
            if struct:
                valid = current_storage[target_var]["text"].keys()
                current_storage[target_var]["text"].update({k: v for k, v in struct.items() if k in valid and v != "/"})

        elif target_var in ["var_B_2_1", "var_B_3_table_1", "var_B_3_table_2"]:
            current_storage[target_var]["images"].append({"img": img, "txt": desc})

        elif target_var == "var_B_4_1_images":
            lst = current_storage[target_var]
            obj = {"img": img, "txt": desc}
            if lst and "img3" not in lst[-1]:
                if "img1" not in lst[-1]:
                    lst[-1]["img1"] = obj
                elif "img2" not in lst[-1]:
                    lst[-1]["img2"] = obj
                else:
                    lst[-1]["img3"] = obj
            else:
                lst.append({"img1": obj})

        else:
            if isinstance(current_storage.get(target_var), dict):  # 容错
                current_storage[target_var] = []
            if target_var not in current_storage: current_storage[target_var] = []
            current_storage[target_var].append({"img": img, "txt": desc})

        # 添加到输出列表 (带 source)
        output_details.append({
            "type": "new",
            "cat": READABLE_NAMES.get(target_var, target_var),
            "txt": desc,
            "struct": struct,
            "source": source
        })

    # B. 处理缓存结果
    for item in cached_display_items:
        output_details.append({
            "type": "cached",
            "cat": READABLE_NAMES.get(item["cat"], item["cat"]),
            "txt": item["txt"],
            "struct": None,
            "source": item["source"]
        })

    # --- 最终状态落盘 ---
    current_storage["_meta"]["processed_file_ids"].extend(new_file_ids)
    current_storage["_meta"]["visual_hashes"].extend(list(new_hashes_to_save))
    save_session_data(session_file, current_storage)

    # --- 过滤输出消息 ---
    # 规则：只保留 source == "chat" 的条目
    visible_outputs = [d for d in output_details if d["source"] == "chat"]

    if not visible_outputs:
        # 如果只有文档图片（doc），或者没有有效图片 -> 静默
        # 不返回 messages key，只更新 state
        print("🔕 文档解析模式：静默更新状态")
        return {"report_images": current_storage}

    # --- 生成用户回复 (仅针对 visible_outputs) ---
    msg_lines = [f"✅ **已分析图片内容:**"]

    for i, detail in enumerate(visible_outputs):
        icon = "🆕" if detail["type"] == "new" else "🔄"
        msg_lines.append(f"### {icon} 图片 {i + 1}: {detail['cat']}")
        msg_lines.append(f"> **内容分析**: {detail['txt']}")
        if detail.get("struct"):
            msg_lines.append(f"> **提取数据**: {json.dumps(detail['struct'], ensure_ascii=False)}")
        msg_lines.append("")
    msg = "\n".join(msg_lines)
    await adispatch_custom_event(
        "content::custom", # 事件名称
        {
            "chunk": SimpleNamespace(content=msg)
        }, # 数据
        config=config # 必须传入 config
    )

    return {
        # "messages": [AIMessage(content="\n".join(msg_lines))],
        "report_images": current_storage
    }