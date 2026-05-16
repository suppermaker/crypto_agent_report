import asyncio
import json
import os
import datetime
import random
import re
import threading
from typing import Any, Dict, List, Optional, Union, Tuple

from crypto_agent_domain.report.tools.sessions import (
    ToolSessionStore,
    build_report_image_session_store,
    image_session_key,
)

from ..report_schema import get_schema
from .scoring import normalize_appendix_scores
from .chapter_3_calculator import calculate_chapter_3_data

# 简单的会话图片数据缓存：{ cache_key: (file_mtime, session_data_dict) }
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

def _run_session_load_sync(session_store: ToolSessionStore, key: str) -> Dict[str, Any]:
    """在同步 writer 工具函数中执行异步 session load。"""
    result: Dict[str, Any] = {}
    error: BaseException | None = None

    def runner() -> None:
        nonlocal result, error
        try:
            loaded = asyncio.run(session_store.load(key))
            result = loaded if isinstance(loaded, dict) else {}
        except BaseException as exc:
            error = exc

    try:
        asyncio.get_running_loop()
    except RuntimeError:
        runner()
    else:
        # 已在事件循环中时，放到独立线程运行，避免嵌套 asyncio.run。
        thread = threading.Thread(target=runner, daemon=True)
        thread.start()
        thread.join()

    if error is not None:
        raise error
    return result


def _load_session_data_cached(
    thread_id: str,
    session_store: ToolSessionStore | None = None,
) -> Dict[str, Any]:
    """
    通过统一 ToolSessionStore 读取图片 session，并基于文件 mtime 做简单缓存，
    避免在同一线程内频繁重复打开和解析大 JSON 文件。
    """
    active_store = session_store or build_report_image_session_store()
    session_key = image_session_key(thread_id)
    try:
        session_path = active_store.path_for(session_key)
    except Exception as exc:
        print(f"    [Warn] 构造会话图片数据路径失败: {exc}")
        return {}

    try:
        current_mtime = session_path.stat().st_mtime if session_path.exists() else -1.0
    except Exception as e:
        print(f"    [Warn] 获取会话图片数据文件 mtime 失败: {e}")
        current_mtime = -1.0

    cache_key = f"{session_path}:{thread_id}"
    cached = _SESSION_DATA_CACHE.get(cache_key)
    if cached is not None:
        cached_mtime, cached_data = cached
        if current_mtime >= 0 and cached_mtime == current_mtime:
            return cached_data

    try:
        session_data = _run_session_load_sync(active_store, session_key)
    except Exception as e:
        print(f"    [Warn] 读取会话图片数据失败: {e}")
        return {}

    if current_mtime >= 0:
        # 简单缓存：按 thread_id 记录最新一次的内容和 mtime
        _SESSION_DATA_CACHE[cache_key] = (current_mtime, session_data)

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

SERVICE_FIELD_OPTIONS = [
    "电信",
    "广电",
    "经营性公众互联网",
    "铁路",
    "银行",
    "海关",
    "税务",
    "民航",
    "电力",
    "证券",
    "保险",
    "国防科技工业",
    "公安",
    "财政",
    "人事劳动和社会保障",
    "审计",
    "商业贸易",
    "国土资源",
    "能源",
    "交通",
    "统计",
    "工商行政管理",
    "邮政",
    "教育",
    "文化",
    "卫生",
    "农业",
    "水利",
    "外交",
    "发展改革",
    "科技",
    "宣传",
    "质量监督检验检疫",
    "其他",
]


def build_system_info_table(core_info: Dict[str, Any]) -> Dict[str, Any]:
    """Map extracted core fields into the template contract for the system information table."""
    existing_table = core_info.get("var_0_table_1")
    if isinstance(existing_table, dict):
        return {"var_0_table_1": existing_table}

    key_infra = _text(core_info.get("bIsKeyInfra"), "")
    level_status = _text(core_info.get("bLevelFilingStatus"), "")
    is_system_same = _text(core_info.get("bIsSystemSame"), "")
    cyber_status = _text(core_info.get("bCyberEvaluateStatus"), "")
    service_scope = _text(core_info.get("bServiceScope"), "")
    service_object = _text(core_info.get("bServiceObject"), "")
    net_coverage = _text(core_info.get("bNetCoverage"), "")
    net_type = _text(core_info.get("bNetType"), "")
    is_running = _text(core_info.get("bIsRunning"), "")
    system_connect = _text(core_info.get("bSystemConnect"), "")
    is_cloud_depend = _text(core_info.get("bIsCloudDepend"), "")
    cloud_evaluate_status = _text(core_info.get("bCloudEvaluateStatus"), "")
    scheme_status = _text(core_info.get("bPwdSchemeStatus"), "")
    scheme_evaluate_type = _text(core_info.get("bPwdSchemeEvaluateType"), "")
    product_status = _text(core_info.get("bPwdProductStatus"), "")
    service_scope_other = _matches(service_scope, "其他")
    service_object_other = _matches(service_object, "其他")
    net_coverage_other = _matches(net_coverage, "其他")
    net_type_other = _contains_selected(net_type, "其他")
    system_connect_other = _contains_selected(system_connect, "其他")

    return {
        "var_0_table_1": {
            "firm": {
                "name": _text(core_info.get("aUnitName")),
                "address": _text(core_info.get("aUnitAddress")),
                "code": _text(core_info.get("aZipCode")),
                "department": _text(core_info.get("aPwdManageDept")),
                "linkman": {
                    "name": _text(core_info.get("aContactName")),
                    "post": _text(core_info.get("aContactTitle")),
                    "department": _text(core_info.get("aContactDept")),
                    "number": _text(core_info.get("aOfficeTel")),
                    "phone": _text(core_info.get("aMobileTel")),
                    "email": _text(core_info.get("aEmail")),
                },
            },
            "system": {
                "name": _text(core_info.get("bSystemName")),
                "key": {
                    "is_assertion_yes": _matches(key_infra, "已认定", "是"),
                    "is_assertion_no": _matches(key_infra, "未认定", "否"),
                    "department": _text(core_info.get("bKeyInfraDept")),
                },
                "class": {
                    "is_assertion_yes": _matches(level_status, "已定级备案", "已定级", "是"),
                    "is_assertion_no": _matches(level_status, "未定级", "否"),
                    "class_num": _text(core_info.get("bLevelGrade")),
                    "class_key": _text(core_info.get("bLevelCode")),
                    "number": _text(core_info.get("bFilingCertNo")),
                    "is_consistent_yes": _matches(is_system_same, "是", "一致"),
                    "is_consistent_no": _matches(is_system_same, "否", "不一致"),
                    "explain": _text(core_info.get("bSystemSameDesc")),
                    "now_class_num": _text(core_info.get("bSystemLevel")),
                },
                "network": {
                    "is_assertion_done": {
                        "is_assertion": _matches(cyber_status, "已测评"),
                        "name": _text(core_info.get("bEvaluateOrg")),
                        "date": _text(core_info.get("bEvaluateTime")),
                        "conclusion": _text(core_info.get("bEvaluateResult")),
                    },
                    "is_assertion_doing": {
                        "is_assertion": _matches(cyber_status, "正在测评"),
                        "name": _text(core_info.get("bEvaluateOrg")),
                    },
                    "is_assertion_dont": {"is_assertion": _matches(cyber_status, "未测评")},
                },
                "service": {
                    "scope": {
                        "v1": _matches(service_scope, "全国"),
                        "v2": _matches(service_scope, "跨省"),
                        "v2_number": _text(core_info.get("bServiceScopeCount")),
                        "v3": _matches(service_scope, "全省"),
                        "v4": _matches(service_scope, "跨地"),
                        "v4_number": _text(core_info.get("bServiceScopeCount")),
                        "v5": _matches(service_scope, "地（市、区）内", "地市区内"),
                        "v6": service_scope_other,
                        "v6_number": _other_text(service_scope_other, core_info.get("bServiceScopeOther")),
                    },
                    "domain": _checkbox_text(SERVICE_FIELD_OPTIONS, core_info.get("bServiceField")),
                    "people": {
                        "v1": _matches(service_object, "单位内部人员"),
                        "v2": _matches(service_object, "社会公众人员"),
                        "v3": _matches(service_object, "两者均包括"),
                        "v4": service_object_other,
                        "other_name": _other_text(service_object_other, core_info.get("bServiceObjectOther")),
                    },
                    "object": {
                        "v1": _matches(net_coverage, "局域网"),
                        "v2": _matches(net_coverage, "城域网"),
                        "v3": _matches(net_coverage, "广域网"),
                        "v4": net_coverage_other,
                        "other_name": _other_text(net_coverage_other, core_info.get("bNetCoverageOther")),
                    },
                    "network": {
                        "v1": _contains_selected(net_type, "业务专网"),
                        "v2": _contains_selected(net_type, "互联网"),
                        "v3": net_type_other,
                        "other_name": _other_text(net_type_other, core_info.get("bNetTypeOther")),
                    },
                    "amount": _text(core_info.get("bServiceUserNum")),
                },
                "work": {
                    "v1": _matches(is_running, "是", "已投入运行"),
                    "v2": _matches(is_running, "否", "未投入运行"),
                    "now_situation": _text(core_info.get("bRunningStartTime")),
                },
                "link": {
                    "v1": _contains_selected(system_connect, "与其他行业系统连接"),
                    "v2": _contains_selected(system_connect, "与本行业其他单位系统连接"),
                    "v3": _contains_selected(system_connect, "与本单位其他系统连接"),
                    "v4": system_connect_other,
                    "other_name": _other_text(system_connect_other, core_info.get("bSystemConnectOther")),
                    "system_name": _text(core_info.get("bConnectSystemName")),
                },
            },
            "cloud_platform": {
                "v1": _matches(is_cloud_depend, "是"),
                "name": _text(core_info.get("bCloudPlatformName")),
                "v2": _matches(cloud_evaluate_status, "已评估"),
                "v3": _matches(cloud_evaluate_status, "正在评估"),
                "v4": _matches(cloud_evaluate_status, "未评估"),
                "v5": _text(core_info.get("bCloudEvaluateOrg")),
                "v6": _text(core_info.get("bCloudEvaluateTime")),
                "v7": _text(core_info.get("bCloudEvaluateResult")),
                "v8": _matches(is_cloud_depend, "否"),
            },
            "password_use": {
                "v1": _matches(scheme_status, "有且通过评审"),
                "v2": _matches(scheme_evaluate_type, "专家评审", "自行评估"),
                "v3": _matches(scheme_evaluate_type, "委托机构评审", "委托密评机构评估", "委托"),
                "v4": _text(core_info.get("bPwdSchemeEvaluateOrg")),
                "v5": _matches(scheme_status, "有未通过评审"),
                "v6": _matches(scheme_status, "无"),
            },
            "password_product": {
                "v1": _equals(product_status, "使用"),
                "v2": _text(core_info.get("bPwdProductTotal")),
                "v3": _text(core_info.get("bPwdProductIndep")),
                "v4": _text(core_info.get("bPwdProductShare")),
                "v5": _text(core_info.get("bPwdProductCert")),
                "v6": _text(core_info.get("bPwdProductNoCertCn")),
                "v7": _text(core_info.get("bPwdProductForeign")),
                "v8": _equals(product_status, "未使用"),
            },
            "password_algorithm": _password_algorithm_text(core_info),
            "institution": {
                "name": _text(core_info.get("cOrgName")),
                "address": _text(core_info.get("cOrgAddress")),
                "code": _text(core_info.get("cZipCode")),
                "linkman": {
                    "name": _text(core_info.get("cContactName")),
                    "post": _text(core_info.get("cContactTitle")),
                    "department": _text(core_info.get("cContactDept")),
                    "fixed_phone": _text(core_info.get("cOfficeTel")),
                    "phone": _text(core_info.get("cMobileTel")),
                    "email": _text(core_info.get("cEmail")),
                },
            },
        }
    }


def _text(value: Any, missing: str = "未提供") -> str:
    if value is None:
        return missing
    if isinstance(value, (list, tuple, set)):
        value = "、".join(str(item) for item in value)
    text = str(value).strip()
    if not text or text.lower() in {"none", "null"} or text == "/":
        return missing
    return text


def _other_text(is_selected: bool, value: Any) -> str:
    return _text(value) if is_selected else ""


def _normalize(value: Any) -> str:
    return re.sub(r"\s+", "", _text(value, "")).replace("，", ",").replace("；", ";")


def _matches(value: Any, *expected_values: str) -> bool:
    normalized = _normalize(value)
    if not normalized:
        return False
    return any(_normalize(expected) in normalized for expected in expected_values)


def _equals(value: Any, *expected_values: str) -> bool:
    normalized = _normalize(value)
    if not normalized:
        return False
    selected = _split_selected(value)
    return any(normalized == _normalize(expected) or _normalize(expected) in selected for expected in expected_values)


def _split_selected(value: Any) -> set[str]:
    raw = _text(value, "")
    if not raw:
        return set()
    return {_normalize(item) for item in re.split(r"[、,，;；\s]+", raw) if item.strip()}


def _contains_selected(value: Any, option: str) -> bool:
    selected = _split_selected(value)
    normalized_option = _normalize(option)
    return normalized_option in selected


def _checkbox_text(options: List[str], selected_value: Any, *, other_value: Any = None) -> str:
    selected = _split_selected(selected_value)
    if _text(other_value, ""):
        selected.add(_normalize("其他"))
    parts = [f"{'☑' if _normalize(option) in selected else '□'}{option}" for option in options]
    return "　".join(parts[:32]) + "\n" + "　　".join(parts[32:])


def _password_algorithm_text(core_info: Dict[str, Any]) -> str:
    group_line = _algorithm_line(
        "分组算法",
        ["SM1", "SM4", "SM7", "AES", "DES", "3DES", "其他"],
        core_info.get("bAlgGroup"),
        core_info.get("bAlgGroupOther"),
    )
    asym_line = _algorithm_line(
        "非对称算法",
        ["SM2", "SM9", "RSA1024", "RSA2048", "其他"],
        core_info.get("bAlgAsym"),
        core_info.get("bAlgAsymOther"),
    )
    hash_line = _algorithm_line(
        "杂凑算法",
        ["SM3", "SHA-1", "SHA-256", "SHA-384", "SHA-512"],
        core_info.get("bAlgHash"),
        None,
    )
    hash_other_line = _algorithm_line("", ["MD5", "其他"], core_info.get("bAlgHash"), core_info.get("bAlgHashOther"))
    series_line = _algorithm_line(
        "序列算法",
        ["ZUC", "其他"],
        core_info.get("bAlgSeries"),
        core_info.get("bAlgSeriesOther"),
    )
    return "\n".join(
        [
            group_line,
            asym_line,
            hash_line,
            hash_other_line,
            series_line,
            f"其他算法：{_text(core_info.get('bAlgOther'), '')}",
        ]
    )


def _algorithm_line(label: str, options: List[str], selected_value: Any, other_value: Any) -> str:
    selected = _split_selected(selected_value)
    if _text(other_value, ""):
        selected.add(_normalize("其他"))
    prefix = f"{label}：" if label else ""
    return prefix + " ".join(f"{'☑' if _normalize(option) in selected else '□'}{option}" for option in options)

def build_pictures_context(
    thread_id: str,
    picture_vars: List[str],
    session_store: ToolSessionStore | None = None,
) -> str:
    """
    从统一图片 session store 中读取指定图片变量的 display_title 字段，
    以文本形式注入到 Writer 的上下文中。
    """
    if not picture_vars:
        return ""

    session_data = _load_session_data_cached(thread_id, session_store)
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

# --- 层面映射常量 (供 3.x, 4.x, 6.x 共用) ---
LAYER_MAPPING = {
    1: ("physical_environment", "物理和环境安全"),
    2: ("network_communications", "网络和通信安全"),
    3: ("devices_computing", "设备和计算安全"),
    4: ("applications_data", "应用和数据安全"),
    5: ("management_system", "管理制度"),
    6: ("personnal_management", "人员管理"),
    7: ("construction_operations", "建设运行"),
    8: ("emergency_response", "应急处置"),
}

def get_layer_idx_from_chapter(chapter_id: str) -> int:
    """健壮的章节 ID 层面索引解析器 (返回 1-8)"""
    parts = chapter_id.split("_")
    try:
        if chapter_id.startswith("front_overall_3_"):
            return int(parts[-1]) - 1 # 3_2 对应 layer 1
        if chapter_id.startswith("front_suggestions_4_"):
            return int(parts[-1])     # 4_1 对应 layer 1
        if chapter_id.startswith("section_4_1_"):
            return int(parts[3])      # 4_1_1_x 对应 layer 1
        if chapter_id.startswith("section_4_2_"):
            return int(parts[3]) + 4  # 4_2_1_x 对应 layer 5
    except: pass
    return -1

# ==========================================
# 第六章：风险分析 
# ==========================================
def extract_weaknesses_for_section_6(all_data: Dict[str, Any]) -> str:
    """[第六章] 提取薄弱项事实（带强绑定 ID 防大模型拆分发散）"""
    var_5_2 = all_data.get("section_5_2", {}).get("var_5_2_table_1", {})
    if not var_5_2: return "未找到 5.2 章节数据，无法分析风险。"
    
    mapping = [
        ("appendix_a_1", ["identity", "access_integrity", "surveillance_integrity"], "物理和环境安全"),
        ("appendix_a_2", ["identity", "comm_integrity", "data_confidentiality", "nac_integrity", "access_auth"], "网络和通信安全"),
        ("appendix_a_3", ["identity", "channel_sercurity", "information_integrity", "label_integrity", "log_integrity", "program_integrity"], "设备和计算安全"),
        ("appendix_a_4", ["identity", "control_integrity", "label_integrity", "transmission_confidentiality", "storage_confidentiality", "transmission_integrity", "storage_integrity", "non_repudiation"], "应用和数据安全"),
        ("appendix_a_5", ["security_management", "key_management", "operate_procedure", "revision_policy", "release_process", "record_retention"], "管理制度"),
        ("appendix_a_6", ["understand_system", "job_responsibility", "train_evaluation", "personnel_evaluation", "confidentiality_departure"], "人员管理"),
        ("appendix_a_7", ["application_plan", "management_strategy", "implementation_plan", "security_assessment", "attack_defense"], "建设运行"),
        ("appendix_a_8", ["emergency_strategy", "incident_handle", "report_situation"], "应急处置")
    ]
    
    weaknesses = []
    item_id = 1 # 分配绝对的递增 ID
    
    for idx, (chap_id, keys, layer_name) in enumerate(mapping):
        level_key = list(LAYER_MAPPING.values())[idx][0]
        level_data = var_5_2.get(level_key, {}).get("rooms", [{}])[0]
        
        appendix_raw = all_data.get(chap_id, {})
        table_key = next((k for k in appendix_raw.keys() if k.startswith("var_A_")), None)
        appendix_table = appendix_raw.get(table_key, {}) if table_key else {}
        
        for k_idx, key in enumerate(keys):
            # 获取 5.2 中的部分符合与不符合数量
            v_partial = int(level_data.get(f"v{k_idx*5+2}", 0))
            v_fail = int(level_data.get(f"v{k_idx*5+3}", 0))
            
            # 只要数量 > 0，说明这个测评单元存在问题，整体提取一次
            if v_partial > 0 or v_fail > 0:
                weaknesses.append({
                    "id": item_id,
                    "layer": layer_name, 
                    "unit": key, 
                    "desc": appendix_table.get(key, {})
                })
                item_id += 1
                
    if not weaknesses: 
        return "【薄弱项事实】\n根据 5.2 数据，系统全部符合要求，不存在薄弱项。请直接输出空风险列表。"
    
    # 强制在上下文最开头告诉 LLM 具体的个数
    res = f"【系统已知薄弱项事实】（严重警告：系统检测到共 {len(weaknesses)} 个测评单元存在风险。你的输出数组必须刚好包含 {len(weaknesses)} 个对象！）\n\n"
    
    for w in weaknesses:
        res += f"--- 风险薄弱项 ID：{w['id']} ---\n"
        res += f"所属层面：{w['layer']}\n"
        res += f"测评单元：{w['unit']}\n"
        res += f"该单元内的原始问题详情：{json.dumps(w['desc'], ensure_ascii=False)}\n\n"
        
    return res

def post_process_section_6(data: Dict[str, Any]) -> Dict[str, Any]:
    if "var_6_table_1" not in data: return data
    rooms = data["var_6_table_1"].get("rooms", [])
    total_count = len(rooms)
    v4_h = sum(1 for r in rooms if r.get("v4") == 1)
    v5_m = sum(1 for r in rooms if r.get("v5") == 1)
    v6_l = sum(1 for r in rooms if r.get("v6") == 1)
    data["var_6_table_1"].update({"v1": total_count, "v2": v4_h, "v3": v5_m, "v4": v6_l})
    data["var_6_content_1"] = {"v1": v4_h, "v2": v5_m, "v3": v6_l}
    for i, room in enumerate(rooms): room["idx"] = i + 1
    return data

# ==========================================
# 第七章：结论 
# ==========================================
def calculate_7_summary(all_data: Dict[str, Any], state_info: Dict[str, Any]) -> Dict[str, Any]:
    client_name = state_info.get("委托单位", "【委托单位】")
    system_name = state_info.get("系统名称", "【系统名称】")
    score = float(all_data.get("section_5_2", {}).get("var_5_2_table_1", {}).get("v5", 0.0))
    var_6 = all_data.get("section_6", {}).get("var_6_content_1", {})
    high_risks = int(var_6.get("v1", 0))
    mid_risks = int(var_6.get("v2", 0))
    conclusion = "不符合" if (high_risks > 0 or score < 60) else "符合" if score >= 85 else "基本符合"
    risk_level = "高" if high_risks > 0 else "中" if mid_risks > 0 else "低"
    return {"var_7_content_1": {"v1": client_name, "v2": system_name, "v3": str(score), "v4": risk_level, "v5": conclusion}}

# ==========================================
# 前置摘要
# ==========================================
def calculate_front_overall_3_1(all_data: Dict[str, Any], state_info: Dict[str, Any]) -> Dict[str, Any]:
    level = state_info.get("system_level", "三")
    var_5_2 = all_data.get("section_5_2", {}).get("var_5_2_table_1", {})
    var_6 = all_data.get("section_6", {}).get("var_6_content_1", {})
    return {"var_0_context_3_1": {
        "v1": str(level),
        "v2": int(var_5_2.get("v1", 0)) + int(var_5_2.get("v2", 0)) + int(var_5_2.get("v3", 0)) + int(var_5_2.get("v4", 0)),
        "v3": int(var_5_2.get("v4", 0)), "v4": 0, "v5": int(var_5_2.get("v1", 0)),
        "v6": int(var_5_2.get("v2", 0)), "v7": int(var_5_2.get("v3", 0)),
        "v8": int(var_6.get("v1", 0)), "v9": int(var_6.get("v2", 0)), "v10": int(var_6.get("v3", 0))
    }}

def calculate_front_overall_3_10(all_data: Dict[str, Any], state_info: Dict[str, Any]) -> Dict[str, Any]:
    return {"var_0_context_3_10": {
        "v1": state_info.get("系统名称", "【系统名称】"),
        "v2": all_data.get("section_7", {}).get("var_7_content_1", {}).get("v5", "符合"),
        "v3": str(state_info.get("system_level", "三"))
    }}

def build_context_for_layer(chapter_id: str, all_data: Dict[str, Any]) -> str:
    layer_idx = get_layer_idx_from_chapter(chapter_id)
    if layer_idx not in LAYER_MAPPING: return ""
    _, cn_name = LAYER_MAPPING[layer_idx]
    
    risks = all_data.get("section_6", {}).get("var_6_table_1", {}).get("rooms", [])
    layer_risks = [r for r in risks if r.get("layer") == cn_name]
    
    ctx = f"【当前处理层面：{cn_name}】\n"
    if not layer_risks: ctx += "【该层面事实】：测评结果为符合，无风险项。"
    else: ctx += "【该层面的安全风险事实（供参考）】：\n" + "\n".join([f"- {r.get('v1')}" for r in layer_risks])
    return ctx

def check_layer_has_risk(chapter_id: str, all_data: Dict[str, Any]) -> bool:
    layer_idx = get_layer_idx_from_chapter(chapter_id)
    if layer_idx not in LAYER_MAPPING: return True
    _, cn_name = LAYER_MAPPING[layer_idx]
    risks = all_data.get("section_6", {}).get("var_6_table_1", {}).get("rooms", [])
    return any(r.get("layer") == cn_name for r in risks)

def post_process_overall_layer(chapter_id: str, data: Dict[str, Any], all_data: Dict[str, Any]) -> Dict[str, Any]:
    """拦截 3.2-3.9，同步 5.2 计分，增加空值兜底"""
    layer_idx = get_layer_idx_from_chapter(chapter_id)
    if layer_idx not in LAYER_MAPPING: return data
    en_key, _ = LAYER_MAPPING[layer_idx]
    
    layer_data = all_data.get("section_5_2", {}).get("var_5_2_table_1", {}).get(en_key, {}).get("rooms", [{}])[0]
    v1_sum = v2_sum = v3_sum = v4_sum = 0
    for i in range(1, 40, 5):
        if f"v{i}" in layer_data:
            v1_sum += int(layer_data.get(f"v{i}", 0))
            v2_sum += int(layer_data.get(f"v{i+1}", 0))
            v3_sum += int(layer_data.get(f"v{i+2}", 0))
            v4_sum += int(layer_data.get(f"v{i+3}", 0))
    
    out_key = f"var_0_context_3_{layer_idx + 1}"
    # 如果大模型由于某种原因没生成这个键，强行初始化，保证Word模板有内容
    if out_key not in data:
        data[out_key] = {"v1": "经测评，该层面具备基础的安全防护能力，部分指标有待完善。"}
        
    data[out_key].update({"v2": v1_sum, "v3": v2_sum, "v4": v3_sum, "v5": v4_sum})
    return data
