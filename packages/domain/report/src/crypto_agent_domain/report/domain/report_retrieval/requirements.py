from __future__ import annotations

from .types import EvidenceRequirement


_PROFILES = {
    "physical": "物理环境、机房、门禁、视频监控及相关密码保护措施",
    "network": "网络结构、安全区域、通信边界、传输加密、VPN或密码网关部署情况",
    "device": "服务器、存储、网络设备、登录认证、远程管理和完整性保护情况",
    "application": "业务应用、身份鉴别、重要数据、传输存储加密、签名和时间戳应用情况",
    "policy": "密码安全管理制度、密钥管理制度及制度执行记录",
    "personnel": "密码安全岗位、人员职责、培训、考核和保密管理情况",
    "operation": "系统建设运行、密码应用方案、产品使用和运维管理情况",
    "emergency": "密码安全应急预案、演练、事件处置和整改记录",
    "assets": "测评对象、设备、数据库、应用、数据、人员和安全管理文档清单",
    "products": "密码产品名称、型号、数量、用途、部署位置和认证证书信息",
    "previous": "前次测评结论、发现的问题、整改情况和复测结果",
}

_PROFILE_THRESHOLDS = {
    "physical": 0.62,
    "network": 0.66,
    "device": 0.64,
    "application": 0.64,
    "policy": 0.60,
    "personnel": 0.58,
    "operation": 0.60,
    "emergency": 0.60,
    "assets": 0.56,
    "products": 0.68,
    "previous": 0.58,
}

_CHAPTER_PROFILES = {
    "appendix_a_1": "physical",
    "appendix_a_2": "network",
    "appendix_a_3": "device",
    "appendix_a_4": "application",
    "appendix_a_5": "policy",
    "appendix_a_6": "personnel",
    "appendix_a_7": "operation",
    "appendix_a_8": "emergency",
    "section_2_1": "application",
    "section_2_2": "network",
    "section_2_3_1": "physical",
    "section_2_3_2": "network",
    "section_2_3_3": "device",
    "section_2_3_4": "application",
    "section_2_4_1": "physical",
    "section_2_4_2": "physical",
    "section_2_4_3": "products",
    "section_2_4_4": "device",
    "section_2_4_5": "device",
    "section_2_4_6": "assets",
    "section_2_4_7": "application",
    "section_2_4_8": "application",
    "section_2_4_9": "policy",
    "section_2_4_10": "personnel",
    "section_2_5": "products",
    "section_2_7": "previous",
    "section_4_1_1_2": "physical",
    "section_4_1_2_2": "network",
    "section_4_1_3_2": "device",
    "section_4_1_4_2": "application",
    "section_4_2_1_2": "policy",
    "section_4_2_2_2": "personnel",
    "section_4_2_3_2": "operation",
    "section_4_2_4_2": "emergency",
}


def chapter_evidence_requirements(chapter_id: str) -> list[EvidenceRequirement]:
    profile = _CHAPTER_PROFILES.get(chapter_id)
    if profile is None:
        return []
    return [
        EvidenceRequirement(
            requirement_id=profile,
            description=_PROFILES[profile],
            required=True,
            min_relevance_score=_PROFILE_THRESHOLDS[profile],
        )
    ]
