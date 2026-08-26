import re
from typing import Any, Dict, List, Optional, Union, Tuple


from ..report_schema import get_schema
from .scoring import normalize_appendix_scores
from .chapter_3_calculator import calculate_chapter_3_data
from .quantitative import LAYER_MAPPING, calculate_5_2_summary, summarize_section_5_2_counts
from .section_6_risk import (
    assemble_section_6_from_texts,
    build_section_6_canonical_records,
    format_section_6_text_context,
)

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


def _to_int(value: Any, default: int = 0) -> int:
    if isinstance(value, bool):
        return int(value)
    if isinstance(value, int):
        return value
    if isinstance(value, float):
        return int(value)
    if isinstance(value, str):
        text = value.strip()
        if not text:
            return default
        try:
            return int(float(text))
        except ValueError:
            return default
    return default


def summarize_section_6_risk_counts(var_6: Dict[str, Any]) -> Dict[str, int]:
    table = var_6.get("var_6_table_1", {}) if isinstance(var_6, dict) else {}
    rooms = table.get("rooms", []) if isinstance(table, dict) else []
    if not isinstance(rooms, list):
        rooms = []
    high = sum(1 for room in rooms if isinstance(room, dict) and _to_int(room.get("v4")) == 1)
    medium = sum(1 for room in rooms if isinstance(room, dict) and _to_int(room.get("v5")) == 1)
    low = sum(1 for room in rooms if isinstance(room, dict) and _to_int(room.get("v6")) == 1)
    total = len([room for room in rooms if isinstance(room, dict)])
    if total == 0:
        content = var_6.get("var_6_content_1", {}) if isinstance(var_6, dict) else {}
        if isinstance(content, dict):
            high = _to_int(content.get("v1"))
            medium = _to_int(content.get("v2"))
            low = _to_int(content.get("v3"))
            total = high + medium + low
    return {"total": total, "high": high, "medium": medium, "low": low}


def build_risk_reconciliation_issue(section_5_2_counts: Dict[str, int], section_6_counts: Dict[str, int]) -> Dict[str, Any] | None:
    defect_count = _to_int(section_5_2_counts.get("defect"))
    risk_count = _to_int(section_6_counts.get("total"))
    if defect_count == risk_count:
        return None
    diff = defect_count - risk_count
    return {
        "code": "risk_count_mismatch",
        "message": f"section_5_2 缺陷项数为 {defect_count}，section_6 风险项数为 {risk_count}，差异为 {diff}",
        "section_5_2_defect_count": defect_count,
        "section_6_risk_count": risk_count,
        "difference": diff,
    }

def get_layer_idx_from_chapter(chapter_id: str) -> int:
    """Parse a supported chapter id into its assessment layer index."""
    patterns = (
        (r"front_overall_3_(\d+)", -1),
        (r"front_suggestions_4_(\d+)", 0),
        (r"section_4_1_(\d+)(?:_|$)", 0),
        (r"section_4_2_(\d+)(?:_|$)", 4),
    )
    for pattern, offset in patterns:
        match = re.fullmatch(pattern, chapter_id)
        if match:
            index = int(match.group(1)) + offset
            return index if index in LAYER_MAPPING else -1
    return -1

# ==========================================
# 第六章：风险分析
# ==========================================
def extract_weaknesses_for_section_6(all_data: Dict[str, Any]) -> str:
    """[第六章] 提取薄弱项事实（带强绑定 ID 防大模型拆分发散）"""
    var_5_2 = all_data.get("section_5_2", {}).get("var_5_2_table_1", {})
    if not var_5_2:
        raise ValueError("section_5_2 data is required for risk analysis")
    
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
        rooms = var_5_2.get(level_key, {}).get("rooms")
        if not isinstance(rooms, list) or len(rooms) != 1 or not isinstance(rooms[0], dict):
            raise ValueError(f"section_5_2.{level_key}.rooms must contain exactly one object")
        level_data = rooms[0]
        
        appendix_raw = all_data.get(chap_id, {})
        table_keys = [key for key in appendix_raw if key.startswith("var_A_")]
        if len(table_keys) != 1 or not isinstance(appendix_raw[table_keys[0]], dict):
            raise ValueError(f"{chap_id} must contain exactly one var_A_* table")
        appendix_table = appendix_raw[table_keys[0]]
        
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
                    "desc": appendix_table[key]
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
        res += f"该单元内的原始问题详情：{w['desc']}\n\n"
        
    return res

def post_process_section_6(data: Dict[str, Any], all_data: Dict[str, Any] | None = None) -> Dict[str, Any]:
    if "var_6_table_1" not in data: return data
    rooms = data["var_6_table_1"].get("rooms", [])
    if not isinstance(rooms, list):
        rooms = []
    total_count = len(rooms)
    v4_h = sum(1 for r in rooms if isinstance(r, dict) and _to_int(r.get("v4")) == 1)
    v5_m = sum(1 for r in rooms if isinstance(r, dict) and _to_int(r.get("v5")) == 1)
    v6_l = sum(1 for r in rooms if isinstance(r, dict) and _to_int(r.get("v6")) == 1)
    data["var_6_table_1"].update({"v1": total_count, "v2": v4_h, "v3": v5_m, "v4": v6_l})
    data["var_6_content_1"] = {"v1": v4_h, "v2": v5_m, "v3": v6_l}
    for i, room in enumerate(rooms):
        if isinstance(room, dict):
            room["idx"] = i + 1
    if all_data:
        section_5_2_counts = summarize_section_5_2_counts(
            all_data.get("section_5_2", {}).get("var_5_2_table_1", {})
        )
        issue = build_risk_reconciliation_issue(
            section_5_2_counts,
            {"total": total_count, "high": v4_h, "medium": v5_m, "low": v6_l},
        )
        if issue:
            data["_consistency_issues"] = [*data.get("_consistency_issues", []), issue]
    return data

# ==========================================
# 第七章：结论 
# ==========================================
def calculate_7_summary(all_data: Dict[str, Any], state_info: Dict[str, Any]) -> Dict[str, Any]:
    client_name = _required_value(state_info, "委托单位")
    system_name = _required_value(state_info, "系统名称")
    score = float(_required_value(all_data.get("section_5_2", {}).get("var_5_2_table_1", {}), "v5"))
    var_6 = all_data.get("section_6", {}).get("var_6_content_1")
    if not isinstance(var_6, dict):
        raise ValueError("section_6.var_6_content_1 is required")
    high_risks = int(_required_value(var_6, "v1"))
    mid_risks = int(_required_value(var_6, "v2"))
    conclusion = "不符合" if (high_risks > 0 or score < 60) else "符合" if score >= 85 else "基本符合"
    risk_level = "高" if high_risks > 0 else "中" if mid_risks > 0 else "低"
    return {"var_7_content_1": {"v1": client_name, "v2": system_name, "v3": str(score), "v4": risk_level, "v5": conclusion}}

# ==========================================
# 前置摘要
# ==========================================
def calculate_front_overall_3_1(all_data: Dict[str, Any], state_info: Dict[str, Any]) -> Dict[str, Any]:
    level = state_info.get("system_level") or state_info.get("系统等级") or state_info.get("bSystemLevel") or "未提供"
    var_5_2 = all_data.get("section_5_2", {}).get("var_5_2_table_1", {})
    var_6 = all_data.get("section_6", {})
    counts_5_2 = summarize_section_5_2_counts(var_5_2)
    counts_6 = summarize_section_6_risk_counts(var_6)
    issue = build_risk_reconciliation_issue(counts_5_2, counts_6)
    payload = {
        "v1": str(level),
        "v2": counts_5_2["total"],
        "v3": counts_5_2["not_applicable"],
        "v4": counts_5_2["special"],
        "v5": counts_5_2["compliant"],
        "v6": counts_5_2["partial"],
        "v7": counts_5_2["non_compliant"],
        "v8": counts_6["high"],
        "v9": counts_6["medium"],
        "v10": counts_6["low"],
    }
    result: Dict[str, Any] = {"var_0_context_3_1": payload, "_section_5_2_summary_counts": counts_5_2}
    if issue:
        result["_consistency_issues"] = [issue]
    return result

def calculate_front_overall_3_10(all_data: Dict[str, Any], state_info: Dict[str, Any]) -> Dict[str, Any]:
    system_name = (
        all_data.get("section_7", {}).get("var_7_content_1", {}).get("v2")
        or state_info.get("系统名称")
    )
    if not system_name:
        raise ValueError("system name is required for front_overall_3_10")
    conclusion = all_data.get("section_7", {}).get("var_7_content_1", {}).get("v5")
    if not conclusion:
        raise ValueError("section_7 conclusion is required for front_overall_3_10")
    return {"var_0_context_3_10": {
        "v1": system_name,
        "v2": conclusion,
        "v3": "三",
    }}


def _normalize_level_text(value: Any) -> str:
    text = _text(value, "").strip()
    if not text:
        return "三"
    text = text.replace("第", "").replace("级别", "").replace("等级", "").replace("级", "").strip()
    mapping = {"1": "一", "2": "二", "3": "三", "4": "四", "5": "五"}
    return mapping.get(text, text)


OVERALL_PROBLEM_MARKERS = ("存在问题：", "存在问题:", "建议：", "建议:", "风险：", "风险:", "风险分析：", "风险分析:", "整改建议：", "整改建议:", "不符合原因")


def detect_overall_problem_markers(text: Any) -> list[str]:
    content = "" if text is None else str(text)
    return [marker for marker in OVERALL_PROBLEM_MARKERS if marker in content]


def build_overall_problem_issue(chapter_id: str, text: Any) -> Dict[str, Any] | None:
    markers = detect_overall_problem_markers(text)
    if not markers:
        return None
    return {
        "code": "overall_evaluation_contains_problem_detail",
        "message": f"{chapter_id} 总体评价包含问题/建议/风险表述：{', '.join(markers)}",
        "chapter_id": chapter_id,
        "markers": markers,
    }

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
    """Attach the authoritative 5.2 counts to a generated overall-layer evaluation."""
    layer_idx = get_layer_idx_from_chapter(chapter_id)
    if layer_idx not in LAYER_MAPPING: return data
    en_key, _ = LAYER_MAPPING[layer_idx]
    
    rooms = all_data.get("section_5_2", {}).get("var_5_2_table_1", {}).get(en_key, {}).get("rooms")
    if not isinstance(rooms, list) or len(rooms) != 1 or not isinstance(rooms[0], dict):
        raise ValueError(f"section_5_2.{en_key}.rooms must contain exactly one object")
    layer_data = rooms[0]
    v1_sum = v2_sum = v3_sum = v4_sum = 0
    for i in range(1, 40, 5):
        if f"v{i}" in layer_data:
            v1_sum += int(layer_data.get(f"v{i}", 0))
            v2_sum += int(layer_data.get(f"v{i+1}", 0))
            v3_sum += int(layer_data.get(f"v{i+2}", 0))
            v4_sum += int(layer_data.get(f"v{i+3}", 0))
    
    out_key = f"var_0_context_3_{layer_idx + 1}"
    if not isinstance(data.get(out_key), dict) or not data[out_key].get("v1"):
        raise ValueError(f"generated chapter is missing required evaluation text: {out_key}.v1")
        
    data[out_key].update({"v2": v1_sum, "v3": v2_sum, "v4": v3_sum, "v5": v4_sum})
    issue = build_overall_problem_issue(chapter_id, data[out_key].get("v1"))
    if issue:
        data["_consistency_issues"] = [*data.get("_consistency_issues", []), issue]
    return data


def _required_value(payload: dict[str, Any], field: str) -> Any:
    value = payload.get(field)
    if value is None or (isinstance(value, str) and not value.strip()):
        raise ValueError(f"required field is missing: {field}")
    return value
