from __future__ import annotations

import pytest

from crypto_agent_domain.report.domain.assessment_objects import build_assessment_objects
from crypto_agent_domain.report.domain.assessment_objects.validation import (
    AssessmentObjectConsistencyError,
    validate_assessment_object_consistency,
)


def _registry(state: dict) -> dict:
    return build_assessment_objects(state, {})["assessment_objects"]


def test_build_assessment_objects_uses_structured_assets_without_inferring_from_prose() -> None:
    state = {
        "core_info": {
            "bIsCloudDepend": "是",
            "dSystemAssetPhysicalEnvironment": [{"name": "济南政务云平台机房"}],
            "dSystemAssetCriticalBusinessApplications": [
                {"name": "济南市残联信息化平台（智慧残联）"},
                {"name": "泉城辅具和家改服务平台"},
            ],
            "dSystemAssetPasswordProducts": [{"name": "深信服VPN网关"}, {"name": "云服务器密码机"}],
            "dSystemAssetServers": [{"name": "应用服务器"}, {"name": "数据库服务器"}],
            "dSystemAssetNetworkChannels": [
                {"name": "互联网普通用户终端与智慧残联之间的通信信道", "relatedAssets": ["深信服VPN网关"]}
            ],
            "dSystemAssetApplicationUsers": [{"name": "管理用户"}, {"name": "普通用户"}],
            "dSystemAssetSystemImportantData": [
                {"name": "鉴别信息"},
                {"name": "个人敏感信息"},
                {"name": "重要业务信息"},
                {"name": "审计信息"},
            ],
        }
    }

    registry = _registry(state)

    assert registry["physical"][0]["name"] == "济南政务云平台机房"
    assert {item["name"] for item in registry["applications"]} >= {"济南市残联信息化平台（智慧残联）", "泉城辅具和家改服务平台"}
    device_names = {item["name"] for item in registry["device_computing"]}
    assert "深信服VPN网关" in device_names
    assert "云服务器密码机" in device_names
    assert "应用服务器" in device_names
    channel_names = [item["name"] for item in registry["network_channels"]]
    assert any("通信信道" in name for name in channel_names)
    assert "深信服VPN网关" not in channel_names
    assert any("深信服VPN网关" in item["related_assets"] for item in registry["network_channels"])
    assert {item["name"] for item in registry["important_data"]} >= {"鉴别信息", "个人敏感信息", "重要业务信息", "审计信息"}
    assert {item["name"] for item in registry["app_users"]} >= {"管理用户", "普通用户"}


def test_build_physical_uses_structured_room_name() -> None:
    state = {
        "assessment_object_registry": {
            "physical": [{"id": "physical_1", "name": "专用机房"}],
            "applications": [{"id": "app_1", "name": "系统A"}],
            "network_channels": [{"id": "network_1", "name": "用户终端与系统A通信信道"}],
            "app_users": [{"id": "user_1", "name": "系统用户"}],
            "important_data": [{"id": "data_1", "name": "业务数据"}],
        },
    }

    registry = _registry(state)

    assert [item["name"] for item in registry["physical"]] == ["专用机房"]


def test_build_assessment_objects_accepts_legacy_snapshot_without_new_collections() -> None:
    registry = _registry({"core_info": {"bSystemName": "历史系统"}})

    assert [item["name"] for item in registry["applications"]] == ["历史系统"]
    assert registry["network_channels"] == []
    assert registry["app_users"] == []
    assert registry["important_data"] == []


def test_build_device_computing_uses_only_structured_asset_lists() -> None:
    state = {
        "key_info": {
            "系统名称": "XX政务信息管理系统",
            "dSystemAssetPasswordProducts": [
                {"name": "商用加密网关"},
                {"name": "国密UKey"},
                {"name": "加密服务器"},
                {"name": "电子印章系统"},
                {"name": "时间戳服务器"},
            ],
            "dSystemAssetServers": [
                {"name": "核心应用服务器"},
                {"name": "数据库服务器"},
                {"name": "日志审计服务器", "isEvaluation": "否"},
                {"name": "监控服务器", "isEvaluation": "否"},
            ],
            "dSystemAssetNetworkSecurityDevices": [
                {"name": "防火墙"},
                {"name": "加密网关", "isEvaluation": "否"},
                {"name": "入侵检测系统", "isEvaluation": "否"},
                {"name": "核心交换机", "isEvaluation": "否"},
                {"name": "汇聚交换机", "isEvaluation": "否"},
                {"name": "接入交换机", "isEvaluation": "否"},
            ],
            "dSystemAssetDatabaseManagementSystem": [{"name": "MySQL"}],
            "dSystemAssetCriticalBusinessApplications": [{"name": "XX政务信息管理系统"}],
            "dSystemAssetNetworkChannels": [{"name": "用户终端与系统通信信道"}],
            "dSystemAssetApplicationUsers": [{"name": "系统用户"}],
            "dSystemAssetSystemImportantData": [{"name": "业务数据"}],
        }
    }

    registry = _registry(state)
    device_names = [item["name"] for item in registry["device_computing"]]

    assert set(device_names) >= {
        "商用加密网关",
        "国密UKey",
        "加密服务器",
        "电子印章系统",
        "时间戳服务器",
        "核心应用服务器",
        "数据库服务器",
        "防火墙",
        "MySQL",
    }
    assert not {
        '{"name":"MySQL"',
        '"version":"8.0.36"',
        "审核",
        "归档",
        "查询",
        "SM2非对称加密算法（身份认证）",
        "HTTPS协议使用TLS1.3版本",
        "AES算法",
        "远程管理会话超时时间设置为15分钟",
        "超时后自动登出",
        "入侵检测系统",
        "核心交换机",
        "汇聚交换机",
        "接入交换机",
        "日志审计服务器",
        "监控服务器",
        "加密网关",
    } & set(device_names)
    assert all("算法" not in name and "协议" not in name for name in device_names)


def test_build_important_data_preserves_structured_asset_names() -> None:
    state = {
        "key_info": {
            "系统名称": "XX政务信息管理系统",
            "dSystemAssetSystemImportantData": [
                {"name": "身份证号"},
                {"name": "手机号"},
                {"name": "核心业务参数"},
                {"name": "密码哈希值"},
                {"name": "审批单据"},
                {"name": "归档报告"},
                {"name": "权限配置文件"},
                {"name": "日志数据"},
                {"name": "监控数据"},
            ],
            "dSystemAssetCriticalBusinessApplications": [{"name": "XX政务信息管理系统"}],
            "dSystemAssetNetworkChannels": [{"name": "用户终端与系统通信信道"}],
            "dSystemAssetApplicationUsers": [{"name": "系统用户"}],
        }
    }

    registry = _registry(state)

    assert [item["name"] for item in registry["important_data"]] == [
        "身份证号",
        "手机号",
        "核心业务参数",
        "密码哈希值",
        "审批单据",
        "归档报告",
        "权限配置文件",
        "日志数据",
        "监控数据",
    ]


def test_build_a4_objects_do_not_infer_users_or_scenarios_from_prose() -> None:
    state = {
        "key_info": {
            "系统名称": "德州市公安局数字资源一本账管理平台系统",
            "主要功能": "德州市公安局数字资源一本账管理平台提供项目、应用系统、数据、算力、组件等资源统一管理。",
            "业务系统登录页面的身份鉴别机制（是否使用UKey、数字证书、国密SSL协议等）": "用户通过智慧公安统一认证平台单点登录该系统，统一门户采用智能密码钥匙+PIN码相结合的方式。",
            "服务器、数据库、网络设备登录时，是否采用了双因子认证": "密钥管理员职责包括双因子认证管理。",
            "业务流程中是否涉及电子签名、电子印章或时间戳": "系统在用户身份鉴别、数据完整性保护及密码服务中使用了基于SM2算法的数字签名技术，但未明确提及电子印章或时间戳的使用。",
            "dSystemAssetCriticalBusinessApplications": [{"name": "德州市公安局数字资源一本账管理平台系统"}],
            "dSystemAssetNetworkChannels": [{"name": "用户终端与一本账平台通信信道"}],
            "dSystemAssetApplicationUsers": [{"name": "系统用户"}],
            "dSystemAssetSystemImportantData": [{"name": "业务数据"}],
        }
    }

    registry = _registry(state)

    assert [item["name"] for item in registry["applications"]] == ["德州市公安局数字资源一本账管理平台系统"]
    assert [item["name"] for item in registry["app_users"]] == ["系统用户"]
    assert registry["non_repudiation_scenarios"] == []


def test_validate_a2_requires_each_unit_to_reuse_network_channel_names() -> None:
    all_data = {
        "assessment_objects": {
            "assessment_objects": {
                "network_channels": [{"name": "A通信信道"}, {"name": "B通信信道"}],
            }
        }
    }
    valid = {
        "var_A_2_table_1": {
            unit: {"rooms": [{"name": "A通信信道"}, {"name": "B通信信道"}]}
            for unit in ["identity", "comm_integrity", "data_confidentiality", "nac_integrity", "access_auth"]
        }
    }
    validate_assessment_object_consistency("appendix_a_2", valid, all_data)

    invalid = {"var_A_2_table_1": {"identity": {"rooms": [{"name": "A通信信道"}]}}}
    with pytest.raises(AssessmentObjectConsistencyError):
        validate_assessment_object_consistency("appendix_a_2", invalid, all_data)


def test_validate_a4_uses_unit_specific_object_types() -> None:
    all_data = {
        "assessment_objects": {
            "assessment_objects": {
                "applications": [{"name": "业务系统"}],
                "app_users": [{"name": "管理用户"}],
                "important_data": [{"name": "鉴别信息"}],
                "non_repudiation_scenarios": [],
            }
        }
    }
    payload = {
        "var_A_4_table_1": {
            "identity": {"rooms": [{"name": "管理用户"}]},
            "control_integrity": {"rooms": [{"name": "业务系统"}]},
            "label_integrity": {"rooms": [{"name": "业务系统"}]},
            "transmission_confidentiality": {"rooms": [{"name": "鉴别信息"}]},
            "storage_confidentiality": {"rooms": [{"name": "鉴别信息"}]},
            "transmission_integrity": {"rooms": [{"name": "鉴别信息"}]},
            "storage_integrity": {"rooms": [{"name": "鉴别信息"}]},
            "non_repudiation": {"rooms": [{"name": "不适用"}]},
        }
    }
    validate_assessment_object_consistency("appendix_a_4", payload, all_data)
