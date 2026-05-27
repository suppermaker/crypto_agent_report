from __future__ import annotations

import json
import re
from typing import Any, Dict, List, Tuple


SECTION_6_UNITS = [
    (
        "appendix_a_1",
        "physical_environment",
        "物理和环境安全",
        [
            ("identity", "身份鉴别", "TP1"),
            ("access_integrity", "电子门禁记录数据存储完整性", "TP2"),
            ("surveillance_integrity", "视频监控记录数据存储完整性", "TP2"),
        ],
    ),
    (
        "appendix_a_2",
        "network_communications",
        "网络和通信安全",
        [
            ("identity", "身份鉴别", "TN1"),
            ("comm_integrity", "通信数据完整性", "TN2"),
            ("data_confidentiality", "通信过程中重要数据的机密性", "TN2"),
            ("nac_integrity", "网络边界访问控制信息的完整性", "TN3"),
            ("access_auth", "安全接入认证", "TN3"),
        ],
    ),
    (
        "appendix_a_3",
        "devices_computing",
        "设备和计算安全",
        [
            ("identity", "身份鉴别", "TD1"),
            ("channel_sercurity", "远程管理通道安全", "TD2"),
            ("information_integrity", "系统资源访问控制信息完整性", "TD3"),
            ("label_integrity", "重要信息资源安全标记完整性", "TD4"),
            ("log_integrity", "日志记录完整性", "TD5"),
            ("program_integrity", "重要可执行程序完整性、重要可执行程序来源真实性", "TD6"),
        ],
    ),
    (
        "appendix_a_4",
        "applications_data",
        "应用和数据安全",
        [
            ("identity", "身份鉴别", "TA1"),
            ("control_integrity", "访问控制信息完整性", "TA2"),
            ("label_integrity", "重要信息资源安全标记完整性", "TA3"),
            ("transmission_confidentiality", "重要数据传输机密性", "TA4"),
            ("storage_confidentiality", "重要数据存储机密性", "TA4"),
            ("transmission_integrity", "重要数据传输完整性", "TA4"),
            ("storage_integrity", "重要数据存储完整性", "TA4"),
            ("non_repudiation", "不可否认性", "TA6"),
        ],
    ),
    (
        "appendix_a_5",
        "management_system",
        "管理制度",
        [
            ("security_management", "具备密码应用安全管理制度", "TK7"),
            ("key_management", "密钥管理规则", "TK7"),
            ("operate_procedure", "建立操作规程", "TK7"),
            ("revision_policy", "定期修订安全管理制度", "TK7"),
            ("release_process", "明确管理制度发布流程", "TK7"),
            ("record_retention", "制度执行过程记录留存", "TK7"),
        ],
    ),
    (
        "appendix_a_6",
        "personnal_management",
        "人员管理",
        [
            ("understand_system", "了解并遵守密码相关法律法规和密码管理制度", "TK7"),
            ("job_responsibility", "建立密码应用岗位责任制度", "TK7"),
            ("train_evaluation", "建立上岗人员培训制度", "TK7"),
            ("personnel_evaluation", "定期进行安全岗位人员考核", "TK7"),
            ("confidentiality_departure", "建立关键岗位人员保密制度和调离制度", "TK7"),
        ],
    ),
    (
        "appendix_a_7",
        "construction_operations",
        "建设运行",
        [
            ("application_plan", "制定密码应用方案", "TK7"),
            ("management_strategy", "制定密钥安全管理策略", "TK7"),
            ("implementation_plan", "制定实施方案", "TK7"),
            ("security_assessment", "投入运行前进行密码应用安全性评估", "TK7"),
            ("attack_defense", "定期开展密码应用安全性评估及攻防对抗演习", "TK7"),
        ],
    ),
    (
        "appendix_a_8",
        "emergency_response",
        "应急处置",
        [
            ("emergency_strategy", "应急策略", "TK7"),
            ("incident_handle", "事件处置", "TK7"),
            ("report_situation", "向有关主管部门上报处置情况", "TK7"),
        ],
    ),
]


THREAT_DESCRIPTIONS = {
    "TP1": "非法人员进入物理环境，对软硬件设备和数据进行直接破坏",
    "TP2": "物理进出记录和视频记录遭到篡改，以掩盖非法人员进出情况",
    "TN1": "非法通信实体接入网络",
    "TN2": "通信数据在信息系统外部被非授权的截取、篡改",
    "TN3": "非法设备从外部接入内部网络，或网络边界被破坏",
    "TD1": "设备被非法人员登录",
    "TD2": "搭建的远程管理通道被非法使用，或传输的管理数据被非授权获取和篡改",
    "TD3": "设备资源被登录设备的其他用户获取",
    "TD4": "重要信息资源安全标记被非授权获取和篡改",
    "TD5": "设备日志记录被非法篡改，以掩盖非法操作",
    "TD6": "设备内重要程序和文件的来源不可信",
    "TA1": "应用被非法人员登录",
    "TA2": "应用资源被登录应用的其他用户获取",
    "TA3": "重要信息资源安全标记被非授权获取和篡改",
    "TA4": "传输或存储的数据被外部攻击者非法获取和/或篡改",
    "TA5": "某个应用传输或存储的数据被其他应用获取",
    "TA6": "数据发送者或接收者不承认发送或接受到数据，或者否认所做的操作和交易",
    "TK1": "生成的密钥缺少随机性，被攻击者猜测",
    "TK2": "密钥被非法获取",
    "TK3": "密钥被非法篡改，或密钥与实体之间的关联关系被非法篡改",
    "TK4": "密钥被非法使用",
    "TK5": "密钥备份和归档机制不健全，导致密钥泄露，或密钥被恢复到非法的设备中",
    "TK6": "密钥销毁不及时导致密钥泄露，或销毁的密钥被恶意恢复",
    "TK7": "安全管理制度和密钥管理策略等不完善，管理流程不健全，执行不到位，职责不明确，导致密钥泄露、数据泄露等风险",
}

RISK_LEVELS = {"高", "中", "低"}
RISK_LEVEL_PATTERN = re.compile(r"风险等级为\s*([高中低])")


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


def _appendix_table(all_data: Dict[str, Any], appendix_id: str) -> Dict[str, Any]:
    appendix_raw = all_data.get(appendix_id, {})
    if not isinstance(appendix_raw, dict):
        return {}
    table_key = next((key for key in appendix_raw if key.startswith("var_A_")), None)
    table = appendix_raw.get(table_key, {}) if table_key else {}
    return table if isinstance(table, dict) else {}


def _format_threat(threat_code: str) -> str:
    description = THREAT_DESCRIPTIONS.get(threat_code)
    if description:
        return f"{threat_code}（{description}）"
    return threat_code


def risk_flags(level: str) -> Tuple[int, int, int]:
    if level == "高":
        return 1, 0, 0
    if level == "低":
        return 0, 0, 1
    return 0, 1, 0


def extract_risk_level_from_text(text: Any) -> str | None:
    if not isinstance(text, str):
        return None
    match = RISK_LEVEL_PATTERN.search(text)
    return match.group(1) if match else None


def build_section_6_canonical_records(all_data: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Build one authoritative risk record per defective 5.2 measurement unit."""
    var_5_2 = all_data.get("section_5_2", {}).get("var_5_2_table_1", {})
    if not isinstance(var_5_2, dict):
        return []

    records: List[Dict[str, Any]] = []
    idx = 1
    for appendix_id, layer_key, layer_name, units in SECTION_6_UNITS:
        layer_data = var_5_2.get(layer_key, {})
        rooms = layer_data.get("rooms", []) if isinstance(layer_data, dict) else []
        room = rooms[0] if rooms and isinstance(rooms[0], dict) else {}
        appendix_table = _appendix_table(all_data, appendix_id)

        for unit_index, (unit_key, unit_name, threat_code) in enumerate(units):
            offset = unit_index * 5
            partial_count = _to_int(room.get(f"v{offset + 2}"))
            non_compliant_count = _to_int(room.get(f"v{offset + 3}"))
            if partial_count <= 0 and non_compliant_count <= 0:
                continue
            records.append(
                {
                    "idx": idx,
                    "layer": layer_name,
                    "appendix_id": appendix_id,
                    "appendix_label": appendix_id.replace("appendix_a_", "A."),
                    "unit_key": unit_key,
                    "unit_name": unit_name,
                    "status": "不符合" if non_compliant_count > 0 else "部分符合",
                    "partial_count": partial_count,
                    "non_compliant_count": non_compliant_count,
                    "appendix_detail": appendix_table.get(unit_key, {}),
                    "threat_code": threat_code,
                    "threat": _format_threat(threat_code),
                }
            )
            idx += 1
    return records


def format_section_6_text_context(all_data: Dict[str, Any]) -> str:
    records = build_section_6_canonical_records(all_data)
    context = {
        "risk_count": len(records),
        "instructions": "仅为 records 中每条记录生成 idx、v1、v3、risk_level、risk_basis；不得新增、删除、合并、拆分或重排记录。",
        "allowed_risk_levels": sorted(RISK_LEVELS),
        "records": records,
    }
    return "【第六章风险文本撰写输入】\n" + json.dumps(context, ensure_ascii=False, indent=2) + "\n"


def assemble_section_6_from_texts(data: Dict[str, Any], all_data: Dict[str, Any]) -> Dict[str, Any]:
    records = build_section_6_canonical_records(all_data)
    text_items = data.get("risk_texts")
    if not isinstance(text_items, list):
        raise ValueError("section_6 writer response must contain risk_texts list.")

    text_by_idx: Dict[int, Dict[str, str]] = {}
    duplicate_ids: List[int] = []
    invalid_items: List[Any] = []
    for item in text_items:
        if not isinstance(item, dict):
            invalid_items.append(item)
            continue
        idx = _to_int(item.get("idx"), default=-1)
        v1 = item.get("v1")
        v3 = item.get("v3")
        risk_level = item.get("risk_level")
        risk_basis = item.get("risk_basis")
        v3_level = extract_risk_level_from_text(v3)
        if (
            idx <= 0
            or not isinstance(v1, str)
            or not v1.strip()
            or not isinstance(v3, str)
            or not v3.strip()
            or risk_level not in RISK_LEVELS
            or v3_level != risk_level
            or (risk_level == "高" and (not isinstance(risk_basis, str) or not risk_basis.strip()))
        ):
            invalid_items.append(item)
            continue
        if idx in text_by_idx:
            duplicate_ids.append(idx)
            continue
        text_by_idx[idx] = {
            "v1": v1.strip(),
            "v3": v3.strip(),
            "risk_level": str(risk_level),
            "risk_basis": risk_basis.strip() if isinstance(risk_basis, str) else "",
        }

    expected_ids = [record["idx"] for record in records]
    actual_ids = sorted(text_by_idx)
    if invalid_items or duplicate_ids or actual_ids != expected_ids:
        raise ValueError(
            "section_6 writer response risk_texts invalid: "
            f"expected={expected_ids}, actual={actual_ids}, duplicates={duplicate_ids}, invalid_count={len(invalid_items)}"
        )

    rooms = []
    high = medium = low = 0
    enriched_records = []
    for record in records:
        text = text_by_idx[record["idx"]]
        v4, v5, v6 = risk_flags(text["risk_level"])
        high += v4
        medium += v5
        low += v6
        enriched_records.append({**record, "risk_level": text["risk_level"], "risk_basis": text["risk_basis"], "v4": v4, "v5": v5, "v6": v6})
        rooms.append(
            {
                "idx": record["idx"],
                "layer": record["layer"],
                "v1": text["v1"],
                "v2": record["threat"],
                "v3": text["v3"],
                "v4": v4,
                "v5": v5,
                "v6": v6,
            }
        )

    return {
        "var_6_table_1": {"rooms": rooms, "v1": len(rooms), "v2": high, "v3": medium, "v4": low},
        "var_6_content_1": {"v1": high, "v2": medium, "v3": low},
        "_section_6_canonical_records": enriched_records,
    }


def audit_section_6_risk_level_consistency(section_6: Dict[str, Any]) -> List[str]:
    if not isinstance(section_6, dict):
        return []
    table = section_6.get("var_6_table_1", {}) if isinstance(section_6.get("var_6_table_1"), dict) else {}
    rooms = table.get("rooms")
    if not isinstance(rooms, list):
        return []

    issues: List[str] = []
    high = medium = low = 0
    level_by_flags = {(1, 0, 0): "高", (0, 1, 0): "中", (0, 0, 1): "低"}
    for idx, room in enumerate(rooms, start=1):
        if not isinstance(room, dict):
            issues.append(f"section_6 第 {idx} 条风险不是对象")
            continue
        flags = (_to_int(room.get("v4")), _to_int(room.get("v5")), _to_int(room.get("v6")))
        if flags not in level_by_flags:
            issues.append(f"section_6 第 {idx} 条风险等级标记 v4/v5/v6 不唯一")
            continue
        high += flags[0]
        medium += flags[1]
        low += flags[2]
        text_level = extract_risk_level_from_text(room.get("v3"))
        if text_level and text_level != level_by_flags[flags]:
            issues.append(f"section_6 第 {idx} 条风险分析文本等级为{text_level}，结构化等级为{level_by_flags[flags]}")

    expected_table = {"v2": high, "v3": medium, "v4": low}
    mismatches = []
    for key, expected in expected_table.items():
        actual = _to_int(table.get(key), default=-1)
        if actual != expected:
            mismatches.append(f"{key}: 表级={actual}, 明细={expected}")
    if mismatches:
        issues.append("section_6 风险表级高/中/低统计与明细不一致：" + "；".join(mismatches))

    content = section_6.get("var_6_content_1", {}) if isinstance(section_6.get("var_6_content_1"), dict) else {}
    expected_content = {"v1": high, "v2": medium, "v3": low}
    content_mismatches = []
    for key, expected in expected_content.items():
        actual = _to_int(content.get(key), default=-1)
        if actual != expected:
            content_mismatches.append(f"{key}: 汇总={actual}, 明细={expected}")
    if content_mismatches:
        issues.append("section_6 var_6_content_1 高/中/低统计与明细不一致：" + "；".join(content_mismatches))

    return issues
