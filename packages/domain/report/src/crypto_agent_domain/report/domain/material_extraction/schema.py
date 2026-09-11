from __future__ import annotations

import json
from typing import Any

from crypto_agent_domain.report.domain.report_preprocessor.schemas import schema as LEGACY_SCHEMA

from .types import FieldDefinition, FieldGroup

SCHEMA_VERSION = "material-extraction-schema/v1"

# Every legacy leaf is assigned once. Keeping this manifest explicit makes group changes reviewable.
FIELD_GROUP_MANIFEST: tuple[tuple[str, str, tuple[str, ...]], ...] = (
    ("general_overview", "通用信息：系统概况", ("系统名称", "部署环境", "主要功能", "网络结构", "服务器部署", "安全区域")),
    ("general_physical", "通用信息：物理环境", ("是否有物理环境、外部接入、数据存储", "是否有密码技术进行物理访问身份鉴别", "是否有电子门禁，电子门禁的类型和关键技术", "是否有视频监控记录，视频记录完整性", "电子门禁和视频监控系统的后台存储日志，是否通过密码技术（如摘要、签名）防止被篡改")),
    ("general_network", "通用信息：网络通信", ("网络拓扑图中，哪些边界部署了VPN或加密网关", "对外部设备接入内部网络，是否有证书认证或其他密码身份鉴别手段", "防火墙或网关的访问控制策略列表是否做了完整性保护", "数据在互联网或内网传输时，采用何种加密协议")),
    ("general_device", "通用信息：设备计算", ("服务器、数据库、网络设备登录时，是否采用了双因子认证", "设备远程管理（SSH、HTTPS等）使用的协议版本及加密算法", "系统日志、安全标记、重要可执行程序（如内核文件、关键服务）是否定期生成哈希值或签名以检测完整性")),
    ("general_application_data", "通用信息：应用数据", ("业务系统登录页面的身份鉴别机制（是否使用UKey、数字证书、国密SSL协议等）", "应用层权限表（ACL）和安全标记是否进行了防篡改保护", "数据库中敏感字段（或文件系统）是否加密，存储在什么介质上", "重要数据存储和传输时，是否附带了MAC（消息鉴别码）或电子签名", "业务流程中是否涉及电子签名、电子印章或时间戳")),
    ("general_products_management", "通用信息：产品与管理", ("系统使用了哪些密码产品，是否具备《商用密码产品认证证书》", "密钥管理制度", "是否有专门的密钥管理规程文档", "全套密码安全管理制度")),
    ("core_unit", "核心信息表：被测单位", ("aUnitName", "aUnitAddress", "aZipCode", "aPwdManageDept", "aContactName", "aContactTitle", "aContactDept", "aOfficeTel", "aMobileTel", "aEmail")),
    ("core_filing_assessment", "核心信息表：备案测评", ("bSystemName", "bIsKeyInfra", "bKeyInfraDept", "bLevelFilingStatus", "bLevelGrade", "bLevelCode", "bFilingCertNo", "bIsSystemSame", "bSystemSameDesc", "bSystemLevel", "bCyberEvaluateStatus", "bEvaluateOrg", "bEvaluateTime", "bEvaluateResult")),
    ("core_service_network", "核心信息表：服务与网络", ("bServiceScope", "bServiceScopeCount", "bServiceScopeOther", "bServiceField", "bServiceFieldOther", "bServiceObject", "bServiceObjectOther", "bNetCoverage", "bNetCoverageOther", "bNetType", "bNetTypeOther", "bServiceUserNum", "bIsRunning", "bRunningStartTime", "bSystemConnect", "bSystemConnectOther", "bConnectSystemName")),
    ("core_cloud", "核心信息表：云平台", ("bIsCloudDepend", "bCloudPlatformName", "bCloudEvaluateStatus", "bCloudEvaluateOrg", "bCloudEvaluateTime", "bCloudEvaluateResult")),
    ("core_password_scheme", "核心信息表：密码方案", ("bPwdSchemeStatus", "bPwdSchemePassTime", "bPwdSchemeEvaluateType", "bPwdSchemeEvaluateOrg")),
    ("core_product_statistics", "核心信息表：产品统计", ("bPwdProductStatus", "bPwdProductTotal", "bPwdProductIndep", "bPwdProductShare", "bPwdProductCert", "bPwdProductNoCertCn", "bPwdProductForeign")),
    ("core_algorithms", "核心信息表：算法", ("bAlgGroup", "bAlgGroupOther", "bAlgAsym", "bAlgAsymOther", "bAlgHash", "bAlgHashOther", "bAlgSeries", "bAlgSeriesOther", "bAlgOther")),
    ("core_assessment_org", "核心信息表：密评机构", ("cOrgName", "cOrgAddress", "cZipCode", "cContactName", "cContactTitle", "cContactDept", "cOfficeTel", "cMobileTel", "cEmail", "cEditor", "cEditorDate", "cChecker", "cCheckerDate", "cApprover", "cApproverDate")),
    ("system_overview", "被测系统核心信息：系统概述", ("aBusinessSituation", "bNetworkTopology", "cPhysicalEnvironmentSecurity", "cNetworkCommunicationSecurity", "cDeviceComputingSecurity", "cApplicationDataSecurity")),
    ("system_physical_assets", "被测系统核心信息：物理资产", ("dSystemAssetPhysicalEnvironmentName", "dSystemAssetPhysicalEnvironment", "dSystemAssetSecurityFacilities")),
    ("system_infrastructure_assets", "被测系统核心信息：基础设施资产", ("dSystemAssetPasswordProducts", "dSystemAssetServers", "dSystemAssetNetworkSecurityDevices", "dSystemAssetDatabaseManagementSystem", "dSystemAssetCriticalBusinessApplications")),
    ("system_application_data", "被测系统核心信息：应用与数据对象", ("dSystemAssetNetworkChannels", "dSystemAssetApplicationUsers", "dSystemAssetSystemImportantData", "dSystemAssetNonRepudiationScenarios")),
    ("system_management_history", "被测系统核心信息：管理服务与历史", ("dSystemAssetSecurityManagementDocuments", "dSystemAssetPersonnelManagement", "eSystemAssetPasswordServiceProvider", "fPreviousPasswordAssessment")),
    ("process_preparation", "测评过程：准备", ("preparation_process_start_date", "preparation_process_end_date", "preparation_process_description", "preparation_work_content_project_initiation", "preparation_work_content_information_collection_analysis", "preparation_work_content_tools_form_preparation")),
    ("process_plan", "测评过程：方案编制", ("plan_development_process_start_date", "plan_development_process_end_date", "plan_development_process_description", "plan_development_work_content_assessment_object_determination", "plan_development_work_content_assessment_indicator_determination", "plan_development_work_content_assessment_checkpoint_determination", "plan_development_work_content_assessment_content_determination", "plan_development_work_content_assessment_plan_development")),
    ("process_on_site", "测评过程：现场测评", ("on_site_assessment_process_start_date", "on_site_assessment_process_end_date", "on_site_assessment_work_content_preparation", "on_site_assessment_work_content_execution_and_recording", "on_site_assessment_work_content_result_confirmation_and_document_return")),
    ("process_analysis_reporting", "测评过程：分析与报告", ("analysis_reporting_process_start_date", "analysis_reporting_process_end_date", "analysis_reporting_work_content_unit_assessment", "analysis_reporting_work_content_overall_assessment", "analysis_reporting_work_content_quantitative_evaluation", "analysis_reporting_work_content_risk_analysis", "analysis_reporting_work_content_conclusion_formation", "analysis_reporting_work_content_report_development")),
    ("assessment_team", "测评项目组成员", ("assessment_team_member_name", "assessment_team_member_roles", "assessment_team_member_task_allocation", "assessment_team_member_exam_passed", "assessment_team_member_exam_pass_time", "assessment_team_member_certificate_file", "assessment_team_member_sort_order")),
)

_GROUP_SECTION = {
    **{group_id: "" for group_id, _, _ in FIELD_GROUP_MANIFEST[:6]},
    **{group_id: "核心信息表" for group_id, _, _ in FIELD_GROUP_MANIFEST[6:14]},
    **{group_id: "被测系统核心信息" for group_id, _, _ in FIELD_GROUP_MANIFEST[14:19]},
    **{group_id: "测评过程" for group_id, _, _ in FIELD_GROUP_MANIFEST[19:23]},
    "assessment_team": "测评项目组成员",
}

_ENTITY_IDENTITIES: dict[str, tuple[str, ...]] = {
    "dSystemAssetPhysicalEnvironment": ("name", "location"),
    "dSystemAssetSecurityFacilities": ("name", "model", "environment"),
    "dSystemAssetPasswordProducts": ("name", "manufacturer", "certificateNumber"),
    "dSystemAssetServers": ("name", "manufacturer", "model"),
    "dSystemAssetNetworkSecurityDevices": ("name", "manufacturer", "model"),
    "dSystemAssetDatabaseManagementSystem": ("name", "version", "location"),
    "dSystemAssetCriticalBusinessApplications": ("name", "version"),
    "dSystemAssetNetworkChannels": ("name",),
    "dSystemAssetApplicationUsers": ("name", "application"),
    "dSystemAssetSystemImportantData": ("name", "application", "storageLocation"),
    "dSystemAssetNonRepudiationScenarios": ("name", "application"),
    "dSystemAssetSecurityManagementDocuments": ("name",),
    "dSystemAssetPersonnelManagement": ("name", "role"),
    "eSystemAssetPasswordServiceProvider": ("name", "provider"),
}

_ENUM_FIELDS: dict[str, tuple[str, ...]] = {
    "bIsKeyInfra": ("已认定", "未认定"),
    "bLevelFilingStatus": ("已定级备案", "未定级"),
    "bIsSystemSame": ("是", "否"),
    "bCyberEvaluateStatus": ("已测评", "正在测评", "未测评"),
    "bServiceObject": ("单位内部人员", "社会公众人员", "两者均包括", "其他"),
    "bNetCoverage": ("局域网", "城域网", "广域网", "其他"),
    "bIsRunning": ("是", "否"),
    "bIsCloudDepend": ("是", "否"),
    "bCloudEvaluateStatus": ("已评估", "正在评估", "未评估"),
    "bPwdSchemeStatus": ("有且通过评审", "有未通过评审", "无"),
    "bPwdSchemeEvaluateType": ("专家评审", "委托机构评审"),
    "bPwdProductStatus": ("使用", "未使用"),
}
_MULTI_ENUM_FIELDS: dict[str, tuple[str, ...]] = {
    "bServiceField": (
        "电信", "广电", "经营性公众互联网", "铁路", "银行", "海关", "税务", "民航", "电力",
        "证券", "保险", "国防科技工业", "公安", "财政", "人事劳动和社会保障", "审计", "商业贸易",
        "国土资源", "能源", "交通", "统计", "工商行政管理", "邮政", "教育", "文化", "卫生", "农业",
        "水利", "外交", "发展改革", "科技", "宣传", "质量监督检验检疫", "其他",
    ),
    "bNetType": ("业务专网", "互联网", "其他"),
    "bSystemConnect": ("与其他行业系统连接", "与本行业其他单位系统连接", "与本单位其他系统连接", "其他"),
    "bAlgGroup": ("SM1", "SM4", "SM7", "AES", "DES", "3DES", "其他"),
    "bAlgAsym": ("SM2", "SM9", "RSA1024", "RSA2048", "其他"),
    "bAlgHash": ("SM3", "SHA-1", "SHA-256", "SHA-384", "SHA-512", "MD5", "其他"),
    "bAlgSeries": ("ZUC", "其他"),
}
_INTEGER_FIELDS = {
    "bLevelGrade", "bSystemLevel", "bServiceScopeCount", "bServiceUserNum",
    "bPwdProductTotal", "bPwdProductIndep", "bPwdProductShare", "bPwdProductCert",
    "bPwdProductNoCertCn", "bPwdProductForeign", "assessment_team_member_sort_order",
}
_FIELD_CONSTRAINTS: dict[str, tuple[dict[str, Any], ...]] = {
    "bKeyInfraDept": ({"kind": "requires_value", "field_path": "核心信息表-bIsKeyInfra", "allowed": ["已认定"]},),
    "bSystemSameDesc": ({"kind": "requires_value", "field_path": "核心信息表-bIsSystemSame", "allowed": ["否"]},),
    "bCloudPlatformName": ({"kind": "requires_value", "field_path": "核心信息表-bIsCloudDepend", "allowed": ["是"]},),
    "bPwdProductTotal": ({"kind": "requires_value", "field_path": "核心信息表-bPwdProductStatus", "allowed": ["使用"]},),
    "bServiceObjectOther": ({"kind": "requires_value", "field_path": "核心信息表-bServiceObject", "allowed": ["其他"]},),
    "bNetCoverageOther": ({"kind": "requires_value", "field_path": "核心信息表-bNetCoverage", "allowed": ["其他"]},),
    "bNetTypeOther": ({"kind": "contains_value", "field_path": "核心信息表-bNetType", "allowed": ["其他"]},),
    "bSystemConnectOther": ({"kind": "contains_value", "field_path": "核心信息表-bSystemConnect", "allowed": ["其他"]},),
    "bPwdSchemeEvaluateOrg": ({"kind": "requires_value", "field_path": "核心信息表-bPwdSchemeEvaluateType", "allowed": ["委托机构评审"]},),
    "bEvaluateOrg": ({"kind": "requires_value", "field_path": "核心信息表-bCyberEvaluateStatus", "allowed": ["已测评", "正在测评"]},),
    "bEvaluateTime": ({"kind": "requires_value", "field_path": "核心信息表-bCyberEvaluateStatus", "allowed": ["已测评"]},),
    "bEvaluateResult": ({"kind": "requires_value", "field_path": "核心信息表-bCyberEvaluateStatus", "allowed": ["已测评"]},),
    "bLevelGrade": ({"kind": "requires_value", "field_path": "核心信息表-bLevelFilingStatus", "allowed": ["已定级备案"]},),
    "bLevelCode": ({"kind": "requires_value", "field_path": "核心信息表-bLevelFilingStatus", "allowed": ["已定级备案"]},),
    "bFilingCertNo": ({"kind": "requires_value", "field_path": "核心信息表-bLevelFilingStatus", "allowed": ["已定级备案"]},),
    "bSystemLevel": ({"kind": "requires_value", "field_path": "核心信息表-bLevelFilingStatus", "allowed": ["未定级"]},),
    "bServiceScopeOther": ({"kind": "requires_value", "field_path": "核心信息表-bServiceScope", "allowed": ["其他"]},),
    "bServiceScopeCount": ({
        "kind": "integer_capture_equals",
        "field_path": "核心信息表-bServiceScope",
        "pattern": r"^(?:跨省（区、市）|跨地（市、区）)跨(?P<value>\d+)个$",
    },),
    "bServiceFieldOther": ({"kind": "contains_value", "field_path": "核心信息表-bServiceField", "allowed": ["其他"]},),
    "bRunningStartTime": ({"kind": "requires_value", "field_path": "核心信息表-bIsRunning", "allowed": ["是"]},),
    "bCloudEvaluateOrg": ({"kind": "requires_value", "field_path": "核心信息表-bCloudEvaluateStatus", "allowed": ["已评估"]},),
    "bCloudEvaluateTime": ({"kind": "requires_value", "field_path": "核心信息表-bCloudEvaluateStatus", "allowed": ["已评估"]},),
    "bCloudEvaluateResult": ({"kind": "requires_value", "field_path": "核心信息表-bCloudEvaluateStatus", "allowed": ["已评估"]},),
    "bPwdSchemePassTime": ({"kind": "requires_value", "field_path": "核心信息表-bPwdSchemeStatus", "allowed": ["有且通过评审"]},),
    "bAlgGroupOther": ({"kind": "contains_value", "field_path": "核心信息表-bAlgGroup", "allowed": ["其他"]},),
    "bAlgAsymOther": ({"kind": "contains_value", "field_path": "核心信息表-bAlgAsym", "allowed": ["其他"]},),
    "bAlgHashOther": ({"kind": "contains_value", "field_path": "核心信息表-bAlgHash", "allowed": ["其他"]},),
    "bAlgSeriesOther": ({"kind": "contains_value", "field_path": "核心信息表-bAlgSeries", "allowed": ["其他"]},),
}

for _product_count_field in (
    "bPwdProductIndep", "bPwdProductShare", "bPwdProductCert", "bPwdProductNoCertCn", "bPwdProductForeign"
):
    _FIELD_CONSTRAINTS[_product_count_field] = _FIELD_CONSTRAINTS["bPwdProductTotal"]


def field_path(section: str, key: str) -> str:
    return f"{section}-{key}" if section else key


def build_field_groups() -> tuple[FieldGroup, ...]:
    groups: list[FieldGroup] = []
    for group_id, title, keys in FIELD_GROUP_MANIFEST:
        section = _GROUP_SECTION[group_id]
        fields = tuple(_field_definition(group_id, section, key) for key in keys)
        groups.append(FieldGroup(group_id=group_id, title=title, fields=fields))
    return tuple(groups)


def field_definitions() -> dict[str, FieldDefinition]:
    return {field.field_path: field for group in FIELD_GROUPS for field in group.fields}


def assert_manifest_complete() -> None:
    expected = {field_path(section, key) for section, values in LEGACY_SCHEMA.items() for key in values}
    actual = [field_path(_GROUP_SECTION[group_id], key) for group_id, _, keys in FIELD_GROUP_MANIFEST for key in keys]
    duplicates = {path for path in actual if actual.count(path) > 1}
    if duplicates or set(actual) != expected:
        raise RuntimeError(
            f"invalid material extraction manifest: missing={sorted(expected - set(actual))}, "
            f"unknown={sorted(set(actual) - expected)}, duplicates={sorted(duplicates)}"
        )


def _field_definition(group_id: str, section: str, key: str) -> FieldDefinition:
    description = str(LEGACY_SCHEMA[section][key])
    value_schema, cardinality = _value_schema(key, description)
    if group_id == "assessment_team":
        cardinality = "entity_property_many"
    query = description.strip() or key
    return FieldDefinition(
        field_path=field_path(section, key),
        legacy_section=section,
        legacy_key=key,
        group_id=group_id,
        description=description,
        value_schema=value_schema,
        cardinality=cardinality,
        constraints=_FIELD_CONSTRAINTS.get(key, ()),
        retrieval_queries=(f"{key}：{query}",),
        entity_identity_fields=_ENTITY_IDENTITIES.get(key, ()),
    )


def _value_schema(key: str, description: str) -> tuple[dict[str, Any], str]:
    stripped = description.strip()
    if stripped.startswith("["):
        exemplar = json.loads(stripped)
        item = exemplar[0]
        properties = {name: _schema_for_property(name, value) for name, value in item.items()}
        item_schema: dict[str, Any] = {
            "type": "object",
            "properties": properties,
            "additionalProperties": False,
        }
        if "name" in properties:
            item_schema["required"] = ["name"]
        return ({"type": "array", "items": item_schema, "minItems": 1}, "many")
    if key == "assessment_team_member_exam_passed":
        return ({"type": "boolean"}, "one")
    if key in _INTEGER_FIELDS:
        return ({"type": "integer", "minimum": 0}, "one")
    if key in _ENUM_FIELDS:
        return ({"type": "string", "enum": list(_ENUM_FIELDS[key])}, "one")
    if key in _MULTI_ENUM_FIELDS:
        return ({"type": "string", "allowedTokens": list(_MULTI_ENUM_FIELDS[key]), "separator": "、"}, "one")
    if key == "bServiceScope":
        return ({"type": "string", "pattern": r"^(全国|跨省（区、市）跨\d+个|全省（区、市）|跨地（市、区）跨\d+个|地（市、区）内|其他)$"}, "one")
    if key.endswith("_date") or key.endswith("Time") or key in {
        "cEditorDate",
        "cCheckerDate",
        "cApproverDate",
        "assessment_team_member_exam_pass_time",
    }:
        return ({"type": "string", "format": "date", "pattern": r"^\d{4}/\d{1,2}/\d{1,2}$"}, "one")
    return ({"type": "string", "minLength": 1}, "one")


def _schema_for_property(name: str, value: Any) -> dict[str, Any]:
    if isinstance(value, list):
        return {"type": "array", "items": {"type": "string", "minLength": 1}, "minItems": 1}
    if name in {"quantity", "order"}:
        return {"type": "integer", "minimum": 0}
    if name in {"isVirtual", "isEvaluation"}:
        return {"type": "string", "enum": ["是", "否"]}
    if name in {"importance", "status"}:
        return {"type": "string", "enum": ["一般", "重要", "非常重要"]}
    return {"type": "string", "minLength": 1}


assert_manifest_complete()
FIELD_GROUPS = build_field_groups()
FIELD_DEFINITIONS = field_definitions()
