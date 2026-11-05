from __future__ import annotations

import argparse
from pathlib import Path
from typing import Any

from docx import Document

from evals.real_material_benchmark import (
    PILOT_FIELDS, AnnotationDataset, BenchmarkConfig, CaseAnnotations, CaseSpec,
    EvidenceReference, FieldAnnotation, SourceSpec, _pilot_kind,
)


LABELS = {
    "系统名称": "系统名称", "部署环境": "部署环境", "主要功能": "主要功能",
    "核心信息表-aUnitName": "被测单位名称", "核心信息表-bSystemName": "被测信息系统名称",
    "核心信息表-bIsCloudDepend": "是否依赖云平台", "核心信息表-bCloudPlatformName": "云平台名称",
    "核心信息表-bLevelFilingStatus": "定级备案状态", "核心信息表-bLevelGrade": "安全保护等级",
    "核心信息表-bPwdSchemeStatus": "密码应用方案状态", "核心信息表-bPwdProductStatus": "密码产品使用状态",
    "核心信息表-bPwdProductTotal": "密码产品总数", "核心信息表-bPwdProductCert": "认证密码产品数量",
    "核心信息表-bServiceUserNum": "服务用户数量", "核心信息表-bIsRunning": "是否正式运行",
    "核心信息表-bCyberEvaluateStatus": "等级保护测评状态",
    "被测系统核心信息-aBusinessSituation": "承载业务情况", "被测系统核心信息-bNetworkTopology": "网络拓扑情况",
    "被测系统核心信息-dSystemAssetPasswordProducts": "密码产品资产",
    "被测系统核心信息-dSystemAssetServers": "服务器资产",
    "被测系统核心信息-dSystemAssetDatabaseManagementSystem": "数据库资产",
    "被测系统核心信息-dSystemAssetCriticalBusinessApplications": "关键业务应用",
    "被测系统核心信息-dSystemAssetNetworkChannels": "通信信道",
    "被测系统核心信息-dSystemAssetSystemImportantData": "系统重要数据",
    "被测系统核心信息-dSystemAssetSecurityManagementDocuments": "安全管理文档",
}

ENTITIES = (
    ("海州市", "政务服务协同管理系统", "大数据管理中心", "海州政务云", 12860, 6),
    ("临江市", "医疗保障综合业务平台", "医疗保障局", "临江政务云", 8300, 4),
    ("青岭市", "公共资源交易平台", "公共资源交易中心", "青岭政务云", 4200, 5),
    ("云川市", "公共信用信息平台", "发展改革委员会", "云川政务云", 9600, 7),
    ("东浦市", "城市运行管理平台", "城市管理局", "东浦城市云", 15600, 8),
    ("南湖市", "教育综合管理平台", "教育局", "南湖政务云", 22100, 5),
)


def values_for(index: int) -> dict[str, Any]:
    city, system, unit, cloud, users, product_count = ENTITIES[index]
    full_system = city + system
    values: dict[str, Any] = {
        "系统名称": full_system,
        "部署环境": city + "电子政务外网生产区",
        "主要功能": "统一受理、业务流转、进度查询和统计分析",
        "核心信息表-aUnitName": city + unit,
        "核心信息表-bSystemName": full_system,
        "核心信息表-bIsCloudDepend": "是" if index not in {1, 4} else "否",
        "核心信息表-bLevelFilingStatus": "已定级备案",
        "核心信息表-bLevelGrade": 3,
        "核心信息表-bPwdSchemeStatus": "有且通过评审",
        "核心信息表-bPwdProductStatus": "使用",
        "核心信息表-bPwdProductTotal": product_count,
        "核心信息表-bPwdProductCert": product_count,
        "核心信息表-bServiceUserNum": users,
        "核心信息表-bIsRunning": "是",
        "核心信息表-bCyberEvaluateStatus": "未测评",
        "被测系统核心信息-aBusinessSituation": "承载市级公共服务事项的在线办理和跨部门协同业务",
        "被测系统核心信息-bNetworkTopology": "网络划分为接入区、应用服务区、数据区和运维管理区",
        "被测系统核心信息-dSystemAssetPasswordProducts": [{"name": city + "服务器密码机"}],
        "被测系统核心信息-dSystemAssetServers": [{"name": city + "核心应用服务器"}],
        "被测系统核心信息-dSystemAssetDatabaseManagementSystem": [{"name": city + "业务数据库"}],
        "被测系统核心信息-dSystemAssetCriticalBusinessApplications": [{"name": full_system + "业务应用"}],
        "被测系统核心信息-dSystemAssetNetworkChannels": [{"name": "互联网用户端至" + full_system + "接入网关"}],
        "被测系统核心信息-dSystemAssetSystemImportantData": [{"name": city + "用户身份与业务办理数据"}],
        "被测系统核心信息-dSystemAssetSecurityManagementDocuments": [{"name": full_system + "密码安全管理制度"}],
    }
    if values["核心信息表-bIsCloudDepend"] == "是":
        values["核心信息表-bCloudPlatformName"] = cloud
    if index == 3:
        values.pop("被测系统核心信息-dSystemAssetNetworkChannels")
    if index == 5:
        values.pop("被测系统核心信息-dSystemAssetSecurityManagementDocuments")
    return values


def quote_for(value: Any) -> str:
    if isinstance(value, list):
        return str(value[0]["name"])
    return str(value)


def render_value(value: Any) -> str:
    if isinstance(value, list):
        return str(value[0]["name"])
    return str(value)


def add_noise(document: Document) -> None:
    document.add_heading("背景与过程记录", level=2)
    for text in (
        "项目组召开启动会议并确认了测评范围，但本段不作为系统字段依据。",
        "机房访问、日志留存和备份恢复按照内部制度执行。",
        "材料模板同时出现系统、云平台、服务器、数据库和用户等通用词。",
        "未明确填写的字段应保持缺失，不得根据行业经验补全。",
    ):
        document.add_paragraph(text)


def write_table(document: Document, fields: list[tuple[str, Any]]) -> None:
    table = document.add_table(rows=1, cols=2)
    table.style = "Table Grid"
    table.rows[0].cells[0].text = "信息项"
    table.rows[0].cells[1].text = "确认内容"
    for field_path, value in fields:
        cells = table.add_row().cells
        cells[0].text = LABELS[field_path]
        cells[1].text = render_value(value)


def write_paragraphs(document: Document, fields: list[tuple[str, Any]]) -> None:
    for position, (field_path, value) in enumerate(fields, start=1):
        prefix = ("经被测单位确认，" if position % 2 else "访谈及材料显示，")
        document.add_paragraph(f"{prefix}{LABELS[field_path]}为{render_value(value)}。")


def build_case(output_root: Path, index: int, values: dict[str, Any]) -> tuple[CaseSpec, CaseAnnotations]:
    case_id = f"complex_{index + 1:02d}"
    items = list(values.items())
    source_for: dict[str, str] = {}
    sources: list[SourceSpec] = []

    if index in {2, 5}:
        groups = [("original_record", items[:13]), ("user_message_export", items[13:])]
    else:
        groups = [("entry_material", items)]

    for source_position, (source_key, fields) in enumerate(groups):
        path = output_root / "materials" / f"{case_id}_{source_key}.docx"
        document = Document()
        document.add_heading("密码应用安全性评估材料", level=1)
        document.add_paragraph(f"案例编号：{case_id}。以下信息由材料提供方确认。")
        add_noise(document)
        if index % 3 == 0:
            write_table(document, fields)
        elif index % 3 == 1:
            write_paragraphs(document, fields)
        else:
            midpoint = len(fields) // 2
            write_paragraphs(document, fields[:midpoint])
            document.add_heading("资产及补充信息", level=2)
            write_table(document, fields[midpoint:])
        if source_position == 0:
            document.add_paragraph("注意：历史草稿中的示例值均已废止，不得作为当前事实。")
        path.parent.mkdir(parents=True, exist_ok=True)
        document.save(path)
        sources.append(SourceSpec(
            source_key=source_key,
            path=str(path.resolve()),
            document_role="original_record" if source_key == "original_record" else (
                "user_message_export" if source_key == "user_message_export" else "entry_material"
            ),
            usage="extraction_input",
        ))
        for field_path, _ in fields:
            source_for[field_path] = source_key

    annotations = []
    for field_path in PILOT_FIELDS:
        if field_path in values:
            annotations.append(FieldAnnotation(
                field_path=field_path,
                field_kind=_pilot_kind(field_path),
                status="supported",
                value=values[field_path],
                evidence=(EvidenceReference(
                    source_key=source_for[field_path], quote=quote_for(values[field_path])
                ),),
                annotator_note="Programmatic gold from a mixed-layout DOCX benchmark.",
            ))
        else:
            annotations.append(FieldAnnotation(
                field_path=field_path,
                field_kind=_pilot_kind(field_path),
                status="absent_in_bundle",
                annotator_note="Field intentionally absent from all case sources.",
            ))
    return CaseSpec(case_id=case_id, sources=tuple(sources)), CaseAnnotations(
        case_id=case_id, fields=tuple(annotations)
    )


def build(output_root: Path) -> tuple[BenchmarkConfig, AnnotationDataset]:
    cases = []
    annotations = []
    for index in range(len(ENTITIES)):
        case, gold = build_case(output_root, index, values_for(index))
        cases.append(case)
        annotations.append(gold)
    return BenchmarkConfig(cases=tuple(cases)), AnnotationDataset(cases=tuple(annotations))


def main() -> None:
    parser = argparse.ArgumentParser(description="Build mixed-layout semi-synthetic DOCX benchmark")
    parser.add_argument("--output-root", type=Path, required=True)
    args = parser.parse_args()
    config, gold = build(args.output_root)
    args.output_root.mkdir(parents=True, exist_ok=True)
    (args.output_root / "benchmark.json").write_text(config.model_dump_json(indent=2), encoding="utf-8")
    (args.output_root / "gold.json").write_text(gold.model_dump_json(indent=2), encoding="utf-8")
    print(f"built {len(config.cases)} complex cases under {args.output_root}")


if __name__ == "__main__":
    main()
