from __future__ import annotations

import argparse
from pathlib import Path
from typing import Any

from docx import Document

from evals.real_material_benchmark import (
    PILOT_FIELDS,
    AnnotationDataset,
    BenchmarkConfig,
    CaseAnnotations,
    CaseSpec,
    EvidenceReference,
    FieldAnnotation,
    SourceSpec,
    _pilot_kind,
)


CASE_VALUES: tuple[dict[str, Any], ...] = (
    {
        "系统名称": "海州市政务服务协同管理系统",
        "部署环境": "海州市电子政务云生产区",
        "主要功能": "事项受理、审批流转、进度查询和结果送达",
        "核心信息表-aUnitName": "海州市大数据管理中心",
        "核心信息表-bSystemName": "海州市政务服务协同管理系统",
        "核心信息表-bIsCloudDepend": "是",
        "核心信息表-bCloudPlatformName": "海州政务云",
        "核心信息表-bLevelFilingStatus": "已定级备案",
        "核心信息表-bLevelGrade": 3,
        "核心信息表-bPwdSchemeStatus": "有且通过评审",
        "核心信息表-bPwdProductStatus": "使用",
        "核心信息表-bPwdProductTotal": 6,
        "核心信息表-bPwdProductCert": 6,
        "核心信息表-bServiceUserNum": 12860,
        "核心信息表-bIsRunning": "是",
        "核心信息表-bCyberEvaluateStatus": "未测评",
        "被测系统核心信息-aBusinessSituation": "承载市级政务服务事项的网上申报与审批协同业务",
        "被测系统核心信息-bNetworkTopology": "网络划分为互联网接入区、应用服务区和数据区",
    },
    {
        "系统名称": "临江市医疗保障综合业务平台",
        "部署环境": "临江市政务外网数据中心",
        "主要功能": "医保参保管理、费用结算和基金监管",
        "核心信息表-aUnitName": "临江市医疗保障局",
        "核心信息表-bSystemName": "临江市医疗保障综合业务平台",
        "核心信息表-bIsCloudDepend": "否",
        "核心信息表-bLevelFilingStatus": "已定级备案",
        "核心信息表-bLevelGrade": 3,
        "核心信息表-bPwdSchemeStatus": "有且通过评审",
        "核心信息表-bPwdProductStatus": "使用",
        "核心信息表-bPwdProductTotal": 4,
        "核心信息表-bPwdProductCert": 4,
        "核心信息表-bServiceUserNum": 8300,
        "核心信息表-bIsRunning": "是",
        "核心信息表-bCyberEvaluateStatus": "未测评",
        "被测系统核心信息-aBusinessSituation": "承载医保参保、结算审核和基金风险监测业务",
        "被测系统核心信息-bNetworkTopology": "系统由接入区、业务区和数据库区组成",
    },
    {
        "系统名称": "青岭市公共资源交易平台",
        "部署环境": "青岭市公共资源交易中心机房",
        "主要功能": "项目登记、在线开评标和交易结果公示",
        "核心信息表-aUnitName": "青岭市公共资源交易中心",
        "核心信息表-bSystemName": "青岭市公共资源交易平台",
        "核心信息表-bIsCloudDepend": "否",
        "核心信息表-bLevelFilingStatus": "已定级备案",
        "核心信息表-bLevelGrade": 3,
        "核心信息表-bPwdSchemeStatus": "有且通过评审",
        "核心信息表-bPwdProductStatus": "使用",
        "核心信息表-bPwdProductTotal": 5,
        "核心信息表-bPwdProductCert": 5,
        "核心信息表-bServiceUserNum": 4200,
        "核心信息表-bIsRunning": "是",
        "核心信息表-bCyberEvaluateStatus": "未测评",
        "被测系统核心信息-aBusinessSituation": "承载工程建设和政府采购项目的电子化交易业务",
        "被测系统核心信息-bNetworkTopology": "网络包括互联网服务区、核心业务区和运维管理区",
    },
)

LABELS = {
    "系统名称": "系统名称",
    "部署环境": "部署环境",
    "主要功能": "主要功能",
    "核心信息表-aUnitName": "被测单位名称",
    "核心信息表-bSystemName": "被测信息系统名称",
    "核心信息表-bIsCloudDepend": "是否依赖云平台",
    "核心信息表-bCloudPlatformName": "云平台名称",
    "核心信息表-bLevelFilingStatus": "定级备案状态",
    "核心信息表-bLevelGrade": "安全保护等级",
    "核心信息表-bPwdSchemeStatus": "密码应用方案状态",
    "核心信息表-bPwdProductStatus": "是否使用密码产品",
    "核心信息表-bPwdProductTotal": "密码产品总数",
    "核心信息表-bPwdProductCert": "取得认证证书的密码产品数量",
    "核心信息表-bServiceUserNum": "服务用户数量",
    "核心信息表-bIsRunning": "是否正式运行",
    "核心信息表-bCyberEvaluateStatus": "等级保护测评状态",
    "被测系统核心信息-aBusinessSituation": "承载业务情况",
    "被测系统核心信息-bNetworkTopology": "网络拓扑情况",
}


def _display(value: Any) -> str:
    return str(value)


def _write_docx(path: Path, values: dict[str, Any]) -> None:
    document = Document()
    document.add_heading("密码应用安全性评估基础材料", level=1)
    document.add_paragraph("以下信息由被测单位确认，用于密评报告材料抽取测试。")
    table = document.add_table(rows=1, cols=2)
    table.style = "Table Grid"
    table.rows[0].cells[0].text = "字段"
    table.rows[0].cells[1].text = "确认值"
    for field_path, value in values.items():
        cells = table.add_row().cells
        cells[0].text = LABELS[field_path]
        cells[1].text = _display(value)
    document.add_heading("补充说明", level=2)
    document.add_paragraph("制度文件、资产清单和访谈记录另行归档；未在本材料中出现的字段应判定为缺失。")
    path.parent.mkdir(parents=True, exist_ok=True)
    document.save(path)


def build(output_root: Path) -> tuple[BenchmarkConfig, AnnotationDataset]:
    cases: list[CaseSpec] = []
    annotations: list[CaseAnnotations] = []
    for index, values in enumerate(CASE_VALUES, start=1):
        case_id = f"semi_{index:02d}"
        source_key = "entry_material"
        source_path = output_root / "materials" / f"{case_id}.docx"
        _write_docx(source_path, values)
        cases.append(CaseSpec(case_id=case_id, sources=(SourceSpec(
            source_key=source_key,
            path=str(source_path.resolve()),
            document_role="entry_material",
            usage="extraction_input",
        ),)))
        fields = []
        for field_path in PILOT_FIELDS:
            if field_path in values:
                fields.append(FieldAnnotation(
                    field_path=field_path,
                    field_kind=_pilot_kind(field_path),
                    status="supported",
                    value=values[field_path],
                    evidence=(EvidenceReference(source_key=source_key, quote=_display(values[field_path])),),
                    annotator_note="Programmatic gold from a generated DOCX table cell.",
                ))
            else:
                fields.append(FieldAnnotation(
                    field_path=field_path,
                    field_kind=_pilot_kind(field_path),
                    status="absent_in_bundle",
                    annotator_note="Field intentionally omitted from the generated source.",
                ))
        annotations.append(CaseAnnotations(case_id=case_id, fields=tuple(fields)))
    return BenchmarkConfig(cases=tuple(cases)), AnnotationDataset(cases=tuple(annotations))


def main() -> None:
    parser = argparse.ArgumentParser(description="Build a reproducible semi-synthetic DOCX extraction benchmark")
    parser.add_argument("--output-root", type=Path, required=True)
    args = parser.parse_args()
    config, gold = build(args.output_root)
    args.output_root.mkdir(parents=True, exist_ok=True)
    (args.output_root / "benchmark.json").write_text(config.model_dump_json(indent=2), encoding="utf-8")
    (args.output_root / "gold.json").write_text(gold.model_dump_json(indent=2), encoding="utf-8")
    print(f"built {len(config.cases)} cases under {args.output_root}")


if __name__ == "__main__":
    main()
