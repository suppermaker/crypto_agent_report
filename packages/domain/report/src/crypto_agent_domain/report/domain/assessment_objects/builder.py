from __future__ import annotations

import json
import re
from typing import Any, Iterable

from .types import AssessmentMethod, AssessmentObject, AssessmentObjectRegistry


def build_assessment_objects(state: dict[str, Any], all_data: dict[str, Any] | None = None) -> dict[str, Any]:
    existing = (all_data or {}).get("assessment_objects")
    if isinstance(existing, dict) and isinstance(existing.get("assessment_objects"), dict):
        return existing

    facts = _collect_facts(state)
    registry = AssessmentObjectRegistry(
        physical=_build_physical(facts),
        applications=_build_applications(facts),
        device_computing=_build_device_computing(facts),
    )
    registry.network_channels = _build_network_channels(facts, registry.applications, registry.device_computing)
    registry.app_users = _build_app_users(facts, registry.applications)
    registry.important_data = _build_important_data(facts, registry.applications)
    registry.non_repudiation_scenarios = _build_non_repudiation(facts, registry.applications)
    return {"assessment_objects": registry.model_dump(mode="json")}


def _collect_facts(state: dict[str, Any]) -> dict[str, Any]:
    merged: dict[str, Any] = {}
    for payload in (
        state.get("key_info"),
        state.get("core_info"),
        _flatten_sections(state.get("key_info_chapter")),
        _flatten_sections(state.get("system_key_info_chapter2")),
    ):
        if not isinstance(payload, dict):
            continue
        for key, value in payload.items():
            if _present(value) and not _present(merged.get(str(key))):
                merged[str(key)] = value
    return merged


def _flatten_sections(payload: Any) -> dict[str, Any]:
    flattened: dict[str, Any] = {}
    if not isinstance(payload, dict):
        return flattened
    for section_id, section_payload in payload.items():
        if isinstance(section_payload, dict):
            for key, value in section_payload.items():
                if _present(value):
                    flattened[str(key)] = value
        elif _present(section_payload):
            flattened[str(section_id)] = section_payload
    return flattened


def _build_physical(facts: dict[str, Any]) -> list[AssessmentObject]:
    names = _physical_asset_names(facts.get("dSystemAssetPhysicalEnvironment"))
    names.extend(_physical_names_from_text(facts.get("dSystemAssetPhysicalEnvironmentName")))
    names.extend(_physical_names_from_text(facts.get("安全区域")))
    names.extend(_physical_names_from_text(facts.get("部署环境")))
    if not names:
        env = _text(facts.get("部署环境"))
        if _contains_any(env, ["云", "托管"]):
            names.append("云平台数据中心机房")
        else:
            names.append("数据中心机房")
    return _objects_from_names(
        "physical",
        _dedupe_physical_names(names),
        source=["section_2_4_1", "deployment_environment"],
        methods=AssessmentMethod(interview=True, doc=True, site=not _is_cloud(facts), config=True, tool=True),
        object_type="physical_environment",
    )


def _build_applications(facts: dict[str, Any]) -> list[AssessmentObject]:
    names = _asset_names(facts.get("dSystemAssetCriticalBusinessApplications"))
    system_name = _first_text(facts, "系统名称", "bSystemName")
    if system_name:
        names.insert(0, system_name)
    names.extend(_application_names_from_text(facts.get("主要功能")))
    names = _dedupe_application_names(names)
    if not names:
        names.append("被测系统")
    return _objects_from_names(
        "app",
        names,
        source=["section_2_4_7", "system_name"],
        methods=AssessmentMethod(interview=True, doc=True, site=not _is_cloud(facts), config=True, tool=False),
        object_type="application",
    )


def _build_device_computing(facts: dict[str, Any]) -> list[AssessmentObject]:
    entries: list[tuple[str, str]] = []
    for key, source in (
        ("dSystemAssetPasswordProducts", "section_2_4_3"),
        ("dSystemAssetServers", "section_2_4_4"),
        ("dSystemAssetNetworkSecurityDevices", "section_2_4_5"),
        ("dSystemAssetDatabaseManagementSystem", "section_2_4_6"),
    ):
        entries.extend((name, source) for name in _asset_names(facts.get(key)))

    entries.extend((name, "password_products_text") for name in _device_names_from_text(facts.get("系统使用了哪些密码产品，是否具备《商用密码产品认证证书》")))
    entries.extend((name, "servers_text") for name in _device_names_from_text(facts.get("服务器部署")))
    entries.extend((name, "remote_management_text") for name in _device_names_from_text(facts.get("设备远程管理（SSH、HTTPS等）使用的协议版本及加密算法")))
    entries.extend((name, "network_text") for name in _vpn_names_from_text(facts.get("网络拓扑图中，哪些边界部署了VPN或加密网关")))

    normalized_entries = [
        (name, source)
        for raw_name, source in entries
        if (name := _normalize_device_text_name(raw_name)) and _valid_device_object_name(name, source)
    ]
    specific_names = {name for name, source in normalized_entries if source != "servers_text"}
    seen: set[str] = set()
    objects: list[AssessmentObject] = []
    for name, source in normalized_entries:
        if name in seen or _is_redundant_device_name(name, source, specific_names, seen):
            continue
        seen.add(name)
        lower = name.lower()
        is_password = _contains_any(name, ["密码机", "签名验签", "密码服务", "证书认证", "CA", "VPN", "网关"])
        is_cloud_device = _is_cloud(facts) or _contains_any(name, ["云"])
        objects.append(
            AssessmentObject(
                id=f"device_{len(objects) + 1}",
                name=name,
                source=[source],
                object_type=_device_type(name),
                methods=AssessmentMethod(
                    interview=True,
                    doc=True,
                    site=not is_cloud_device,
                    config=not _contains_any(name, ["UKey", "智能密码钥匙", "智能IC卡"]),
                    tool=is_password and "堡垒" not in name and "ukey" not in lower,
                ),
            )
        )
    return objects


def _build_network_channels(
    facts: dict[str, Any], applications: list[AssessmentObject], devices: list[AssessmentObject]
) -> list[AssessmentObject]:
    system_name = _app_name(applications)
    text = _joined_fact_text(facts)
    channels: list[tuple[str, str]] = []
    if _contains_any(text, ["政务外网", "专网"]):
        channels.append((f"政务外网管理用户终端与{system_name}之间的通信信道", "management_access"))
    if _contains_any(text, ["互联网", "公众", "普通用户", "业务用户", "门户", "网站"]):
        channels.append((f"互联网业务用户终端与{system_name}之间的通信信道", "business_access"))
    if _contains_any(text, ["管理用户", "管理员", "后台"]):
        name = f"管理用户终端与{system_name}之间的通信信道"
        if not any("管理用户终端" in item[0] for item in channels):
            channels.append((name, "management_access"))
    for vpn_name in _vpn_names_from_text(text):
        channels.append((f"运维终端与{vpn_name}之间的运维通信信道", "operations_vpn"))
    if _contains_any(text, ["移动端", "手机APP", "小程序", "爱山东", "APP"]):
        app_label = _mobile_label(text)
        if app_label:
            channels.append((f"互联网移动终端（{app_label}）与{system_name}之间的通信信道", "mobile_access"))
        else:
            channels.append((f"移动终端与{system_name}之间的通信信道", "mobile_access"))
    if not channels:
        channels.append((f"用户终端与{system_name}之间的通信信道", "business_access"))

    related_assets = [item.name for item in devices if _contains_any(item.name, ["VPN", "网关", "防火墙", "堡垒"])]
    objects: list[AssessmentObject] = []
    seen: set[str] = set()
    for name, channel_type in channels:
        name = _clean_name(name)
        if not name or name in seen:
            continue
        seen.add(name)
        objects.append(
            AssessmentObject(
                id=f"network_{len(objects) + 1}",
                name=name,
                source=["network_structure", "access_path"],
                channel_type=channel_type,
                related_assets=related_assets,
                methods=AssessmentMethod(interview=True, doc=True, site=not _is_cloud(facts), config=True, tool=True),
            )
        )
    return objects


def _build_app_users(facts: dict[str, Any], applications: list[AssessmentObject]) -> list[AssessmentObject]:
    text = _application_user_text(facts)
    names: list[str] = []
    if _contains_any(text, ["管理用户", "管理员用户", "后台"]):
        names.append("管理用户")
    if _contains_any(text, ["普通用户", "业务用户", "公众用户"]):
        names.append("普通用户" if "普通用户" in text else "业务用户")
    if _contains_any(text, ["系统用户"]) and not names:
        names.append("系统用户")
    if not names:
        names.append("系统用户")
    return _objects_from_names(
        "app_user",
        names,
        source=["application_login"],
        object_type="app_user",
        application=_app_name(applications),
    )


def _build_important_data(facts: dict[str, Any], applications: list[AssessmentObject]) -> list[AssessmentObject]:
    text = _joined_fact_text(facts)
    names = _important_data_names(facts.get("dSystemAssetSystemImportantData"), text)
    if not names:
        names = ["鉴别信息", "个人敏感信息", "重要业务信息", "审计信息"]
    return _objects_from_names(
        "data",
        names,
        source=["section_2_4_8", "important_data"],
        object_type="important_data",
        application=_app_name(applications),
        requirements=["传输机密性", "存储机密性", "传输完整性", "存储完整性"],
    )


def _build_non_repudiation(facts: dict[str, Any], applications: list[AssessmentObject]) -> list[AssessmentObject]:
    text = _text(facts.get("业务流程中是否涉及电子签名、电子印章或时间戳"))
    if not text or _contains_any(text, ["不涉及", "无", "未涉及", "未明确", "未提及"]):
        return []
    if not _contains_any(text, ["电子签名", "电子印章", "时间戳", "不可否认"]):
        return []
    return _objects_from_names(
        "non_repudiation",
        ["数据原发行为和接收行为"],
        source=["non_repudiation"],
        object_type="non_repudiation_scenario",
        application=_app_name(applications),
    )


def _objects_from_names(
    prefix: str,
    names: Iterable[str],
    *,
    source: list[str],
    methods: AssessmentMethod | None = None,
    object_type: str | None = None,
    application: str | None = None,
    requirements: list[str] | None = None,
) -> list[AssessmentObject]:
    seen: set[str] = set()
    objects: list[AssessmentObject] = []
    for raw_name in names:
        name = _clean_name(raw_name)
        if not name or name in seen:
            continue
        seen.add(name)
        objects.append(
            AssessmentObject(
                id=f"{prefix}_{len(objects) + 1}",
                name=name,
                source=source,
                methods=methods or AssessmentMethod(),
                object_type=object_type,
                application=application,
                requirements=requirements or [],
            )
        )
    return objects


def _physical_asset_names(value: Any) -> list[str]:
    parsed = _parse_jsonish(value)
    if isinstance(parsed, dict):
        return [str(parsed["name"])] if _present(parsed.get("name")) else []
    if isinstance(parsed, list):
        return [str(item["name"]) for item in parsed if isinstance(item, dict) and _present(item.get("name"))]
    return _physical_names_from_text(value)


def _asset_names(value: Any) -> list[str]:
    parsed = _parse_jsonish(value)
    if isinstance(parsed, dict):
        return [str(parsed["name"])] if _present(parsed.get("name")) else []
    if isinstance(parsed, list):
        names = []
        for item in parsed:
            if isinstance(item, dict) and _present(item.get("name")):
                names.append(str(item["name"]))
        return names
    if _looks_jsonish_text(value):
        return []
    return _names_from_text(value)


def _parse_jsonish(value: Any) -> Any:
    if isinstance(value, (list, dict)):
        return value
    if not isinstance(value, str):
        return None
    text = value.strip()
    if not text or text[0] not in "[{":
        return None
    try:
        return json.loads(text)
    except Exception:
        return None


def _looks_jsonish_text(value: Any) -> bool:
    if not isinstance(value, str):
        return False
    text = value.strip()
    return text.startswith(('[', '{')) or bool(re.search(r'"(?:name|version|location|function|note|order|isEvaluation|importance)"\s*:', text))


def _physical_names_from_text(value: Any) -> list[str]:
    text = _text(value)
    matches = re.findall(r"[\u4e00-\u9fffA-Za-z0-9（）()]{0,30}(?:机房|数据中心)", text)
    if not matches and _contains_any(text, ["云平台", "政务云"]):
        matches = re.findall(r"[\u4e00-\u9fffA-Za-z0-9（）()]{0,30}(?:云平台|政务云)", text)
    return [_normalize_physical_name(name) for name in matches if _normalize_physical_name(name)]


def _normalize_physical_name(name: str) -> str:
    name = _clean_name(name)
    for marker in ("名称为", "名称：", "名称:", "位于", "位置在", "部署于"):
        if marker in name:
            name = name.split(marker, 1)[1]
    name = re.sub(r"^(?:系统|机房物理环境|物理环境|部署环境|安全区域)", "", name)
    name = re.sub(r"^(?:内部安全区域|内网虚拟化环境|该机房)$", "", name)
    return name


def _dedupe_physical_names(names: Iterable[str]) -> list[str]:
    result: list[str] = []
    for raw_name in names:
        name = _normalize_physical_name(raw_name)
        if not name:
            continue
        if any(name == existing or name in existing for existing in result):
            continue
        result = [existing for existing in result if existing not in name]
        result.append(name)
    return result


def _dedupe_application_names(names: Iterable[str]) -> list[str]:
    cleaned = [_clean_name(name) for name in names if _clean_name(name)]
    result: list[str] = []
    for name in cleaned:
        if name in {"应用系统", "业务系统", "被测系统"} and any(existing not in {"应用系统", "业务系统", "被测系统"} for existing in result):
            continue
        if any(name == existing or name in existing for existing in result):
            continue
        result = [existing for existing in result if existing not in name]
        result.append(name)
    return result


def _application_user_text(facts: dict[str, Any]) -> str:
    return "\n".join(
        _text(facts.get(key))
        for key in (
            "业务系统登录页面的身份鉴别机制（是否使用UKey、数字证书、国密SSL协议等）",
            "主要功能",
            "网络结构",
        )
        if _present(facts.get(key))
    )


def _application_names_from_text(value: Any) -> list[str]:
    text = _text(value)
    names = re.findall(r"[\u4e00-\u9fffA-Za-z0-9（）()]+(?:平台|系统|网站|APP|小程序)", text)
    cleaned: list[str] = []
    for name in names:
        name = re.sub(r"^(?:包含|包括|以及|和|与)", "", name)
        cleaned.append(name)
    return cleaned


def _device_names_from_text(value: Any) -> list[str]:
    text = _text(value)
    patterns = [
        r"(?:[\u4e00-\u9fffA-Za-z0-9（）()\-]{1,20})?(?:服务器密码机|云服务器密码机|密码机|签名验签服务器|密码服务平台|数字证书认证系统|电子印章系统|时间戳服务器|VPN(?:安全)?网关|加密网关|堡垒机|防火墙|入侵检测系统|IDS|核心交换机|汇聚交换机|接入交换机|数据库服务器|应用服务器|文件服务器|日志审计服务器|监控服务器|WEB服务器|Web服务器)",
        r"(?:Oracle|MySQL|瀚高|Highgo|海量)数据库",
    ]
    names: list[str] = []
    for pattern in patterns:
        names.extend(re.findall(pattern, text, flags=re.IGNORECASE))
    for generic in (
        "应用服务器",
        "数据库服务器",
        "文件服务器",
        "WEB服务器",
        "Web服务器",
        "防火墙",
        "入侵检测系统",
        "核心交换机",
        "汇聚交换机",
        "接入交换机",
    ):
        if generic in text and generic not in names:
            names.append(generic)
    return [_normalize_device_text_name(name) for name in names]


def _vpn_names_from_text(value: Any) -> list[str]:
    text = _text(value)
    names = re.findall(r"(?:[\u4e00-\u9fffA-Za-z0-9（）()\-]{1,20})?VPN(?:安全)?网关", text, flags=re.IGNORECASE)
    if "VPN" in text.upper() and not names:
        names.append("VPN设备")
    return [_normalize_device_text_name(name) for name in names]


def _names_from_text(value: Any) -> list[str]:
    text = _text(value)
    if not text:
        return []
    parts = re.split(r"[、,，;；\n]+", text)
    return [part.strip() for part in parts if part.strip() and len(part.strip()) <= 80]


def _important_data_names(value: Any, all_text: str) -> list[str]:
    raw_names = _asset_names(value)
    names: list[str] = []
    for raw_name in raw_names:
        category = _important_data_category(raw_name)
        if category:
            names.append(category)
    for candidate in ("鉴别信息", "鉴别数据", "个人敏感信息", "重要业务信息", "重要业务数据", "审计信息", "重要审计数据"):
        if candidate in all_text:
            names.append(_important_data_category(candidate) or candidate)
    return names


def _important_data_category(name: str) -> str:
    if _contains_any(name, ["密码", "口令", "账户", "账号", "PIN", "证书", "鉴别"]):
        return "鉴别信息"
    if _contains_any(name, ["身份证", "手机号", "手机", "个人", "姓名", "联系方式"]):
        return "个人敏感信息"
    if _contains_any(name, ["审计", "日志", "操作记录", "监控数据"]):
        return "审计信息"
    if _contains_any(name, ["业务", "审批", "归档", "单据", "核心业务", "权限配置", "访问控制"]):
        return "重要业务信息"
    return name if name in {"鉴别信息", "鉴别数据", "个人敏感信息", "重要业务信息", "重要业务数据", "审计信息", "重要审计数据"} else ""


def _valid_device_object_name(name: str, source: str = "") -> bool:
    if not name or _looks_jsonish_text(name):
        return False
    if _contains_any(name, ["日志审计服务器", "监控服务器"]):
        return False
    if source == "section_2_4_5" and not _contains_any(name, ["VPN", "网关", "堡垒机", "防火墙"]):
        return False
    if _contains_any(
        name,
        [
            "算法",
            "协议",
            "证书编号",
            "标准",
            "有效期",
            "会话",
            "超时",
            "登录",
            "远程管理",
            "禁止",
            "符合",
            "替代",
            "配置为",
            "内存",
            "硬盘",
            "敏感字段",
            "加密密钥",
            "均具备",
            "具体如下",
            "共使用",
        ],
    ):
        return False
    return _contains_any(
        name,
        [
            "密码机",
            "UKey",
            "智能密码钥匙",
            "签名验签服务器",
            "密码服务平台",
            "数字证书认证系统",
            "电子印章系统",
            "时间戳服务器",
            "服务器",
            "数据库",
            "VPN",
            "网关",
            "堡垒机",
            "防火墙",
            "入侵检测系统",
            "IDS",
            "交换机",
        ],
    )


def _normalize_device_text_name(name: str) -> str:
    name = _clean_name(name)
    name = re.sub(r"^.*[:：]", "", name)
    name = re.sub(r"^(?:边界部署|部署|通过|采用|使用|其中)?[0-9]*[台类]?", "", name)
    name = re.sub(r"^[0-9]+[.、]", "", name)
    name = re.sub(r"（型号[:：].*$", "", name)
    known_suffixes = [
        "云服务器密码机",
        "服务器密码机",
        "签名验签服务器",
        "密码服务平台",
        "数字证书认证系统",
        "电子印章系统",
        "时间戳服务器",
        "VPN安全网关",
        "VPN网关",
        "加密网关",
        "堡垒机",
        "防火墙",
        "入侵检测系统",
        "核心交换机",
        "汇聚交换机",
        "接入交换机",
        "数据库服务器",
        "应用服务器",
        "文件服务器",
        "日志审计服务器",
        "监控服务器",
        "WEB服务器",
        "Web服务器",
        "密码机",
    ]
    for suffix in known_suffixes:
        if name.endswith(suffix) and name != suffix:
            prefix = name[: -len(suffix)]
            if _contains_any(prefix, ["类", "合规", "产品", "具备", "如下", "部署", "使用", "采用", "其中", "包括", "和", "与"]):
                return suffix
    return name


def _is_redundant_device_name(name: str, source: str, specific_names: set[str], seen: set[str]) -> bool:
    if source == "servers_text" and any(name != existing and name in existing for existing in specific_names):
        return True
    if name == "VPN设备" and any("VPN" in existing and existing != name for existing in specific_names | seen):
        return True
    if name == "加密网关" and any(existing.endswith("加密网关") and existing != name for existing in seen):
        return True
    if name.endswith("加密网关") and "加密网关" in seen:
        seen.remove("加密网关")
    return False


def _device_type(name: str) -> str:
    if _contains_any(name, ["密码机", "签名验签", "密码服务", "证书认证", "UKey", "智能密码钥匙", "电子印章", "时间戳"]):
        return "password_product"
    if _contains_any(name, ["数据库"]):
        return "database"
    if _contains_any(name, ["服务器"]):
        return "server"
    if _contains_any(name, ["VPN", "堡垒", "网关", "防火墙", "入侵检测", "IDS", "交换机"]):
        return "network_security_device"
    return "device"


def _first_text(facts: dict[str, Any], *keys: str) -> str:
    for key in keys:
        value = _text(facts.get(key))
        if value:
            return value
    return ""


def _app_name(applications: list[AssessmentObject]) -> str:
    if applications:
        return applications[0].name
    return "被测系统"


def _mobile_label(text: str) -> str:
    for candidate in ("爱山东", "手机APP", "APP", "小程序"):
        if candidate in text:
            return candidate
    return ""


def _joined_fact_text(facts: dict[str, Any]) -> str:
    return "\n".join(_text(value) for value in facts.values() if _present(value))


def _is_cloud(facts: dict[str, Any]) -> bool:
    return _contains_any(_joined_fact_text(facts), ["云", "虚拟化", "托管"])


def _contains_any(text: str, needles: Iterable[str]) -> bool:
    return any(needle.lower() in text.lower() for needle in needles if needle)


def _clean_name(value: Any) -> str:
    text = _text(value)
    text = re.sub(r"\s+", "", text)
    text = text.strip(" ：:，,。；;、")
    return text


def _text(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, str):
        return value.strip()
    if isinstance(value, (list, tuple, set)):
        return "、".join(_text(item) for item in value if _present(item))
    if isinstance(value, dict):
        return json.dumps(value, ensure_ascii=False)
    return str(value).strip()


def _present(value: Any) -> bool:
    if value is None:
        return False
    if isinstance(value, str):
        return bool(value.strip()) and value.strip() not in {"/", "未提供", "无"}
    if isinstance(value, (list, tuple, set, dict)):
        return bool(value)
    return True
