import os
import json
import time
import asyncio
import re
import requests
from typing import List, Dict, Any, TypedDict, Annotated
from langchain_core.messages import AIMessage
from langchain_core.runnables import RunnableConfig

# 引入本地模块
from ..core.processor import call_qwen_vl
# ⚠️ 必须确保 extractor.py 里有 extract_images_from_stream
from ..utils.extractor import extract_all_images_from_message, extract_images_from_stream
# 引入配置
from ..core.config import OPENWEBUI_BASE_URL, OPENWEBUI_API_KEY

# ================= 配置区域 =================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STORAGE_DIR = os.path.join(BASE_DIR, "sessions_data")
# (已删除 DOWNLOAD_DIR)

os.makedirs(STORAGE_DIR, exist_ok=True)
MAX_FILE_AGE_SECONDS = 24 * 60 * 60

# 备用扫描目录
CANDIDATE_UPLOAD_DIRS = [
    "/home/xidian/open-webui-data/uploads",
    "/home/xidian/zxe/CryptoAgent/data/uploads",
    "/app/backend/data/uploads",
]

# 变量名与其对应的中文名称映射 (保持不变)
READABLE_NAMES = {
    "var_B_1_table_1": "📑 表B-1 委托证明文件 (含金额/时间)",
    "var_B_2_1": "🏨 表B-2 旅住宿票证 (仅图片)",
    "var_B_2_table_2": "📝 表B-3 进场记录 (含人员/时间)",
    "var_B_3_table_1": "🛡️ 表B-4 现场测评授权书",
    "var_B_3_table_2": "⚠️ 表B-4 风险告知书",
    "var_B_3_table_3": "📊 表B-5 测评方案评审",
    "var_B_3_table_4": "📘 表B-6 密评报告评审",
    "var_B_4_1_images": "👥 表B-8 人员考核证明 (三图一行)",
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


# ================= 结构初始化逻辑 (保持不变) =================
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


# ================= 辅助函数：Session (保持不变) =================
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

    session_file = get_session_file_path(thread_id)
    current_storage = load_session_data(session_file)
    init_complex_vars(current_storage)

    all_images = []

    # 1. 聊天图片提取
    if state.get("messages"):
        chat_imgs = extract_all_images_from_message(state["messages"][-1].content)
        if chat_imgs:
            print(f"💬 收到聊天图片: {len(chat_imgs)} 张")
            all_images.extend(chat_imgs)

    # 2. 文档文件处理 (修改为内存流处理)
    items_to_process = []

    processed = state.get("file_content", [])
    if isinstance(processed, list):
        items_to_process.extend([i for i in processed if isinstance(i, dict)])

    raw_list = state.get("file_list", [])
    if isinstance(raw_list, dict) and "files" in raw_list:
        raw_list = raw_list["files"]
    elif not isinstance(raw_list, list):
        raw_list = [raw_list] if raw_list else []

    processed_ids = {i.get("id") for i in items_to_process if i.get("id")}
    for item in raw_list:
        if isinstance(item, dict) and item.get("id") not in processed_ids:
            items_to_process.append(item)

    if items_to_process:
        print(f"📂 待处理文件: {len(items_to_process)} 个")
        for file_info in items_to_process:
            filename = file_info.get("filename", "unknown")

            # ---> 获取内存流 <---
            file_bytes = get_file_bytes(file_info)

            if file_bytes:
                print(f"🚀 开始内存解析: {filename}")
                doc_imgs = extract_images_from_stream(file_bytes, filename)
                if doc_imgs:
                    print(f"   └── 提取到 {len(doc_imgs)} 张图片")
                    all_images.extend(doc_imgs)
                else:
                    print(f"   └── 无图片")
            else:
                print(f"⚠️ 无法读取文件内容: {filename}")

    # 【重要修复】如果没找到图片，也必须返回消息，否则前端不显示
    if not all_images:
        print("📭 本次交互无新图片，保持当前状态")
        return {
            "messages": [AIMessage(content="⚠️ 未检测到有效图片。")],
            "report_images": current_storage
        }

    # 3. AI 分析
    print(f"📸 开始调用大模型分析 {len(all_images)} 张图片...")
    tasks = [asyncio.to_thread(call_qwen_vl, img) for img in all_images]
    results = await asyncio.gather(*tasks)

    # 4. 处理与存储
    new_added = 0
    output_details = []

    for i, (img_b64, res) in enumerate(zip(all_images, results)):
        if "error" in res:
            err_msg = res['error']
            output_details.append(f"❌ 图片 {i + 1}: 分析失败 ({err_msg})")
            continue

        target_var = res.get('target_variable', 'var_attachments_images')
        description = res.get('description', '无描述')
        structured_data = res.get('structured_data', {})

        # 逻辑分支 A: 复杂表格
        if target_var in ["var_B_1_table_1", "var_B_2_table_2", "var_B_3_table_3", "var_B_3_table_4",
                          "var_B_5_table_1"]:
            current_storage[target_var]["images"].append({"img": img_b64, "txt": description})
            if structured_data:
                valid_keys = current_storage[target_var]["text"].keys()
                clean_data = {k: v for k, v in structured_data.items() if k in valid_keys and v and v != "/"}
                current_storage[target_var]["text"].update(clean_data)
            output_details.append(f"🖼️ [复杂表格] -> `{READABLE_NAMES.get(target_var)}`\n描述：{description}")

        # 逻辑分支 B: 仅图片容器
        elif target_var in ["var_B_2_1", "var_B_3_table_1", "var_B_3_table_2"]:
            current_storage[target_var]["images"].append({"img": img_b64, "txt": description})
            output_details.append(f"🖼️ [文档图片] -> `{READABLE_NAMES.get(target_var)}`\n描述：{description}")

        # 逻辑分支 C: 人员资质
        elif target_var == "var_B_4_1_images":
            target_list = current_storage[target_var]
            image_obj = {"img": img_b64, "txt": description}
            placed = False
            if target_list:
                last_item = target_list[-1]
                if "img1" not in last_item:
                    last_item["img1"] = image_obj;
                    placed = True
                elif "img2" not in last_item:
                    last_item["img2"] = image_obj;
                    placed = True
                elif "img3" not in last_item:
                    last_item["img3"] = image_obj;
                    placed = True
            if not placed:
                target_list.append({"img1": image_obj})
            output_details.append(f"🖼️ [人员资质] -> 填入表格\n描述：{description}")

        # 逻辑分支 D: 常规
        else:
            if target_var not in current_storage: current_storage[target_var] = []
            if isinstance(current_storage[target_var], dict): current_storage[target_var] = []
            current_storage[target_var].append({"img": img_b64, "txt": description})
            output_details.append(
                f"🖼️ [常规证据] -> `{READABLE_NAMES.get(target_var, target_var)}`\n描述：{description}")

        new_added += 1

    save_session_data(session_file, current_storage)
    print(f"💾 Session 已更新: {session_file}")

    # ================= 关键修复：构造回复 =================
    if new_added > 0:
        header = f"✅ 已成功解析 {new_added} 张图片，归档详情如下：\n\n"
        body = "\n".join(output_details)
        response_text = header + body
    else:
        response_text = "⚠️ 未识别到有效内容，请检查图片质量。"

    # 【修复】必须返回 messages 字段，无论是否是文档任务！
    return {
        "messages": [AIMessage(content=response_text)],
        "report_images": current_storage
    }