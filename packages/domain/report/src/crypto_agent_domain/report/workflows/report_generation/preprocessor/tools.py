from typing import List, Dict, Any

def parse_docs(files: List[str]) -> Dict[str, Any]:
    print(f"[Tool: DocParser] 解析文档: {files}")
    # 模拟解析结果
    return {
        "text": "系统名为AlphaPay，版本V1.0，采用私有云部署...",
        "meta": {"author": "admin"}
    }

def validate_info(raw_data: Dict) -> Dict[str, Any]:
    print(f"[Tool: Validator] 校验关键信息完整性...")
    # 模拟校验：构造一个完整的数据返回
    return {
        "system_name": "AlphaPay支付系统",
        "version": "V1.0",
        "deployment_mode": "私有云",
        "crypto_protocols": ["SM2", "SM4"],
        "is_complete": True, # 若设为False，主控会中断流程
        "missing_fields": []
    }

# 放在 parse_user_info 前后均可（模块级）

_CHAPTER2_CORE_INFO_MAP = {
    "aBusinessSituation": "section_2_1",
    "bNetworkTopology": "section_2_2",
    "cPhysicalEnvironmentSecurity": "section_2_3_1",
    "cNetworkCommunicationSecurity": "section_2_3_2",
    "cDeviceComputingSecurity": "section_2_3_3",
    "cApplicationDataSecurity": "section_2_3_4",
    "dSystemAssetPhysicalEnvironmentName": "section_2_4_1",
    "dSystemAssetPhysicalEnvironment": "section_2_4_1",
    "dSystemAssetSecurityFacilities": "section_2_4_2",
    "dSystemAssetPasswordProducts": "section_2_4_3",
    "dSystemAssetServers": "section_2_4_4",
    "dSystemAssetNetworkSecurityDevices": "section_2_4_5",
    "dSystemAssetDatabaseManagementSystem": "section_2_4_6",
    "dSystemAssetCriticalBusinessApplications": "section_2_4_7",
    "dSystemAssetSystemImportantData": "section_2_4_8",
    "dSystemAssetSecurityManagementDocuments": "section_2_4_9",
    "dSystemAssetPersonnelManagement": "section_2_4_10",
    "eSystemAssetPasswordServiceProvider": "section_2_5",
    "fPreviousPasswordAssessment": "section_2_7",
}


def _extract_system_key_info_chapter2(merged_info: Dict[str, Any]) -> Dict[str, Dict[str, Any]]:
    result: Dict[str, Dict[str, Any]] = {}
    prefix = "被测系统核心信息-"

    for raw_key, val in merged_info.items():
        if not isinstance(raw_key, str):
            continue
        if not raw_key.startswith(prefix):
            continue

        sub_key = raw_key[len(prefix):]
        chapter_id = _CHAPTER2_CORE_INFO_MAP.get(sub_key)
        if not chapter_id:
            continue

        result.setdefault(chapter_id, {})
        result[chapter_id][sub_key] = val

    return result