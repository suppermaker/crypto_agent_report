import json
import os
import datetime
import random
import re
from typing import Any, Dict, List, Optional, Union, Tuple

from ..planner.config.schema import get_schema
from ..renderer.tools import get_session_img_path
from .scoring import normalize_appendix_scores

# 简单的会话图片数据缓存：{ thread_id: (file_mtime, session_data_dict) }
_SESSION_DATA_CACHE: Dict[str, Tuple[float, Dict[str, Any]]] = {}

def generate_unique_data_path(thread_id: str,force_clear: bool = False) -> str:
    """生成唯一路径并预创建文件"""

    # 1. 获取当前脚本所在目录 (writer 目录)
    current_dir = os.path.dirname(os.path.abspath(__file__))
    base_dir = os.path.join(current_dir, "output")

    # 2. 确保目录存在
    os.makedirs(base_dir, exist_ok=True)

    # 4. 构造文件名
    filename = f"data_{thread_id}.json"
    path = os.path.join(base_dir, filename)
    
    # 5. 如果文件不存在，初始化为空 JSON
    if not os.path.exists(path) or force_clear:
        with open(path, 'w', encoding='utf-8') as f:
            json.dump({}, f)
            
    return path

def load_generated_data(path: str) -> Dict[str, Any]:
    """读取 Writer 中间产物文件，不存在或损坏时返回空字典。"""
    if not path or not os.path.exists(path):
        return {}

    try:
        with open(path, "r", encoding="utf-8") as file:
            data = json.load(file)
    except Exception as exc:
        print(f"    [Warn] 读取生成数据失败: {exc}")
        return {}

    return data if isinstance(data, dict) else {}


def save_generated_data(path: str, payload: Dict[str, Any]) -> None:
    """保存 Writer 中间产物文件。"""
    with open(path, "w", encoding="utf-8") as file:
        json.dump(payload, file, ensure_ascii=False, indent=2)


def get_writer_max_concurrency() -> int:
    """读取 Writer 并发度配置，默认并发 4，非法值回退到 4。"""
    raw_value = os.getenv("REPORT_WRITER_MAX_CONCURRENCY", "4")
    try:
        return max(1, int(raw_value))
    except (TypeError, ValueError):
        print(f"    [Warn] REPORT_WRITER_MAX_CONCURRENCY 非法，回退为 4: {raw_value}")
        return 4


def build_execution_batches(plan: List[Dict[str, Any]]) -> List[List[str]]:
    """根据章节依赖构造稳定的分层拓扑批次。"""
    remaining = [chapter["id"] for chapter in plan]
    resolved: set[str] = set()
    batches: List[List[str]] = []

    while remaining:
        current_batch: List[str] = []
        for chapter_id in remaining:
            schema = get_schema(chapter_id)
            dep_chapters = list(getattr(schema, "dep_chapters", []) or [])
            if set(dep_chapters).issubset(resolved):
                current_batch.append(chapter_id)

        if not current_batch:
            unresolved = {
                chapter_id: list(getattr(get_schema(chapter_id), "dep_chapters", []) or [])
                for chapter_id in remaining
            }
            raise ValueError(f"无法构建 Writer 批次，存在循环或缺失依赖: {unresolved}")

        batches.append(current_batch)
        resolved.update(current_batch)
        remaining = [chapter_id for chapter_id in remaining if chapter_id not in current_batch]

    return batches


def format_dependency_context(
    generated_data: Dict[str, Any],
    dependency_ids: List[str],
    cache: Optional[Dict[Tuple[str, ...], str]] = None,
) -> str:
    """
    直接注入原始 JSON 数据，让 LLM 直接阅读结构化数据
    """
    cache_key = tuple(dependency_ids)
    if cache is not None and cache_key in cache:
        return cache[cache_key]

    context_str = ""
    
    for dep_id in dependency_ids:
        # 1. 获取该章节数据
        chapter_data = generated_data.get(dep_id, {})
        if not chapter_data:
            print(f"    [Warn] 依赖数据为空: {dep_id}")
            continue
            
        # 2. 直接序列化为 JSON 字符串
        # ensure_ascii=False 保证中文可读
        # indent=2 保证结构清晰
        json_str = json.dumps(chapter_data, ensure_ascii=False, indent=2)
        
        # 3. 拼接到 Context
        context_str += f"\n【参考数据：{dep_id}】\n"
        context_str += f"```json\n{json_str}\n```\n"

    if cache is not None:
        cache[cache_key] = context_str

    return context_str


def _load_session_data_cached(thread_id: str) -> Dict[str, Any]:
    """
    读取 image/nodes/sessions_data/{thread_id}.json，并基于文件 mtime 做简单缓存，
    避免在同一线程内频繁重复打开和解析大 JSON 文件。
    """
    session_path = get_session_img_path(thread_id)
    if not os.path.exists(session_path):
        print(f"    [Warn] 未找到会话图片数据文件: {session_path}")
        return {}

    try:
        current_mtime = os.path.getmtime(session_path)
    except Exception as e:
        print(f"    [Warn] 获取会话图片数据文件 mtime 失败: {e}")
        current_mtime = -1.0

    cached = _SESSION_DATA_CACHE.get(thread_id)
    if cached is not None:
        cached_mtime, cached_data = cached
        if current_mtime >= 0 and cached_mtime == current_mtime:
            return cached_data

    try:
        with open(session_path, "r", encoding="utf-8") as f:
            session_data = json.load(f)
    except Exception as e:
        print(f"    [Warn] 读取会话图片数据失败: {e}")
        return {}

    if current_mtime >= 0:
        # 简单缓存：按 thread_id 记录最新一次的内容和 mtime
        _SESSION_DATA_CACHE[thread_id] = (current_mtime, session_data)

    return session_data

def parse_llm_json(content: str):
    """JSON 提取器"""
    import re
    content = content.strip()
    match = re.search(r"```json\s*(.*?)\s*```", content, re.DOTALL)
    if match:
        content = match.group(1)
    
    start = content.find('{')
    end = content.rfind('}')
    if start != -1 and end != -1:
        content = content[start : end+1]

    try:
        return json.loads(content)
    except Exception:
        return {}


def build_pictures_context(thread_id: str, picture_vars: List[str]) -> str:
    """
    从 image/nodes/sessions_data/{thread_id}.json 中读取指定图片变量的 txt 字段，
    以文本形式注入到 Writer 的上下文中。
    """
    if not picture_vars:
        return ""

    session_data = _load_session_data_cached(thread_id)
    if not isinstance(session_data, dict) or not session_data:
        return ""

    lines: List[str] = []
    for var in picture_vars:
        images = session_data.get(var)
        if not isinstance(images, list) or not images:
            continue

        collected_display_titles: List[str] = []
        for item in images:
            if isinstance(item, dict):
                display_title = item.get("display_title")
                if isinstance(display_title, str) and display_title.strip():
                    collected_display_titles.append(display_title)
        if not collected_display_titles:
            continue

        # 每个变量单独一段，方便模型理解
        lines.append(f"【图片说明】")
        for display_title in collected_display_titles:
            lines.append(f"图片序号：{display_title}")
        lines.append("\n")  # 空行分隔

    if not lines:
        return ""

    return "\n".join(lines)

def calculate_5_2_summary(all_data: dict):
    # --- 1. 硬编码权重配置 ---
    W_LEVELS = [10, 20, 10, 30, 8, 8, 8, 6]
    W_UNITS = {
        "physical": [1.0, 0.7, 0.7],
        "network": [1.0, 0.7, 1.0, 0.4, 0.4],
        "device": [1.0, 1.0, 0.4, 0.4, 0.4, 0.7],
        "app": [1.0, 0.4, 0.4, 1.0, 1.0, 0.7, 0.7, 1.0],
        "system": [1.0, 0.7, 0.7, 0.7, 0.7, 0.7],
        "person": [0.7, 1.0, 0.7, 0.7, 0.7],
        "construction": [1.0, 1.0, 0.7, 1.0, 0.7],
        "emergency": [1.0, 0.7, 0.7]
    }

    # --- 2. 内部辅助工具 ---
    def extract_numeric_score(score_val):
        """核心修正：从字符串或数字中提取纯数字分值"""
        if isinstance(score_val, (int, float)):
            return float(score_val)
        if score_val == "/":
            return "/"
        if isinstance(score_val, str):
            # 使用正则提取“调整后分值：”后面的数字，或者任何浮点数
            matches = re.findall(r"调整后分值：([\d\.]+)", score_val)
            if matches:
                return float(matches[-1])
            # 兜底：尝试直接转数字
            try:
                return float(score_val)
            except:
                return 0.0
        return 0.0

    def get_row_view_data(score):
        """判定符合情况：符合, 部分符合, 不符合, 不适用"""
        num_s = extract_numeric_score(score)
        res = [0, 0, 0, 0, score]  # 保持原始显示值
        if num_s == "/":
            res[3] = 1
        elif num_s >= 1.0:
            res[0] = 1
        elif 0 < num_s < 1.0:
            res[1] = 1
        else:
            res[2] = 1
        return res

    def calc_si(scores, weights):
        """计算层面得分 Si (加权平均)"""
        numerator, denominator = 0.0, 0.0
        for s, w in zip(scores, weights):
            num_s = extract_numeric_score(s)
            if num_s != "/":
                numerator += num_s * w
                denominator += w
        return round(numerator / denominator, 4) if denominator > 0 else "/"

    # --- 3. 提取分数的健壮函数 ---
    def get_score_from_appendices(chap_id, keys, is_tech=True):
        raw = all_data.get(chap_id, {})
        # 寻找以 var_A 开头的表格 Key，不再使用索引 [0]
        table_key = next((k for k in raw.keys() if k.startswith("var_A_")), None)
        table_data = raw.get(table_key, {}) if table_key else {}

        scores = []
        for k in keys:
            unit_data = table_data.get(k, {})
            # 技术项取 score，管理项取 v3
            val = unit_data.get("score" if is_tech else "v3", 0)
            scores.append(val)
        return scores

    # --- 4. 核心执行流程 ---
    mapping = [
        ("appendix_a_1", ["identity", "access_integrity", "surveillance_integrity"], True),
        ("appendix_a_2", ["identity", "comm_integrity", "data_confidentiality", "nac_integrity", "access_auth"], True),
        ("appendix_a_3", ["identity", "channel_sercurity", "information_integrity", "label_integrity", "log_integrity",
                          "program_integrity"], True),
        ("appendix_a_4",
         ["identity", "control_integrity", "label_integrity", "transmission_confidentiality", "storage_confidentiality",
          "transmission_integrity", "storage_integrity", "non_repudiation"], True),
        ("appendix_a_5",
         ["security_management", "key_management", "operate_procedure", "revision_policy", "release_process",
          "record_retention"], False),
        ("appendix_a_6", ["understand_system", "job_responsibility", "train_evaluation", "personnel_evaluation",
                          "confidentiality_departure"], False),
        ("appendix_a_7",
         ["application_plan", "management_strategy", "implementation_plan", "security_assessment", "attack_defense"],
         False),
        ("appendix_a_8", ["emergency_strategy", "incident_handle", "report_situation"], False)
    ]

    result_json = {}
    si_list = []
    g_v1, g_v2, g_v3, g_v4 = 0, 0, 0, 0
    level_names = ["physical_environment", "network_communications", "devices_computing", "applications_data",
                   "management_system", "personnal_management", "construction_operations", "emergency_response"]

    for idx, (chap, keys, is_tech) in enumerate(mapping):
        scores = get_score_from_appendices(chap, keys, is_tech)
        weights = W_UNITS[list(W_UNITS.keys())[idx]]

        room_obj = {}
        for r_idx, s in enumerate(scores):
            row_view = get_row_view_data(s)
            g_v1 += row_view[0];
            g_v2 += row_view[1]
            g_v3 += row_view[2];
            g_v4 += row_view[3]

            offset = r_idx * 5
            for v_i in range(1, 6):
                room_obj[f"v{offset + v_i}"] = row_view[v_i - 1]

        si = calc_si(scores, weights)
        si_list.append(si)
        result_json[level_names[idx]] = {"rooms": [room_obj], "score": si}

    # --- 5. 计算综合总分 S ---
    def calc_final_s(si_vals, weights):
        def weighted_avg(s_list, w_list):
            num, den = 0.0, 0.0
            for s, w in zip(s_list, w_list):
                if s != "/":
                    num += s * w
                    den += w
            return (num / den) if den > 0 else 0

        s_tech = weighted_avg(si_vals[:4], weights[:4])
        s_mgt = weighted_avg(si_vals[4:], weights[4:])
        return round(s_tech * 70 + s_mgt * 30, 2)

    final_s = calc_final_s(si_list, W_LEVELS)

    return {
        "var_5_2_table_1": {
            **result_json,
            "v1": g_v1, "v2": g_v2, "v3": g_v3, "v4": g_v4, "v5": final_s
        }
    }
