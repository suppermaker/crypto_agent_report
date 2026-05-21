import os
import re
from typing import Any
# 确保安装了 python-docx
from docx import Document 
from crypto_agent_domain.report.tools.report_tools.score_summary_tool.section_6_risk import audit_section_6_risk_level_consistency

def _get_all_text_from_docx(docx_path: str) -> str:
    """
    辅助函数：提取 Word 文档中的所有文本（包括段落和表格）
    """
    try:
        doc = Document(docx_path)
        full_text = []
        
        # 1. 提取正文段落
        for para in doc.paragraphs:
            full_text.append(para.text)
            
        # 2. 提取表格内容
        for table in doc.tables:
            for row in table.rows:
                for cell in row.cells:
                    for para in cell.paragraphs:
                        full_text.append(para.text)
                        
        return "\n".join(full_text)
    except Exception as e:
        print(f"[Tool: Reader] 读取文档失败: {e}")
        return ""



OVERALL_PROBLEM_MARKERS = ("存在问题：", "存在问题:", "建议：", "建议:", "风险：", "风险:", "风险分析：", "风险分析:", "整改建议：", "整改建议:", "不符合原因")


def _add_overall_evaluation_boundary_issues(result: dict, key_info: dict) -> None:
    if not isinstance(key_info, dict):
        return
    for index in range(2, 10):
        chapter_id = f"front_overall_3_{index}"
        chapter = key_info.get(chapter_id, {})
        if not isinstance(chapter, dict):
            continue
        out_key = f"var_0_context_3_{index}"
        payload = chapter.get(out_key, chapter)
        if not isinstance(payload, dict):
            continue
        text = str(payload.get("v1", ""))
        markers = [marker for marker in OVERALL_PROBLEM_MARKERS if marker in text]
        if markers:
            result["issues"].append(f"{chapter_id} 总体评价包含问题/建议/风险表述：{', '.join(markers)}")

def _to_int(value: Any, default: int = 0) -> int | None:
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
            return None
    return default


def _add_count_consistency_issues(result: dict, key_info: dict) -> None:
    section_5_2 = key_info.get("section_5_2", {}) if isinstance(key_info, dict) else {}
    if isinstance(section_5_2, dict):
        section_5_2 = section_5_2.get("var_5_2_table_1", section_5_2)
    section_6 = key_info.get("section_6", {}) if isinstance(key_info, dict) else {}
    front = key_info.get("front_overall_3_1", {}) if isinstance(key_info, dict) else {}
    if isinstance(front, dict):
        front = front.get("var_0_context_3_1", front)

    if not isinstance(section_5_2, dict):
        section_5_2 = {}
    if not isinstance(section_6, dict):
        section_6 = {}
    if not isinstance(front, dict):
        front = {}

    compliant = _to_int(section_5_2.get("v1"))
    partial = _to_int(section_5_2.get("v2"))
    non_compliant = _to_int(section_5_2.get("v3"))
    not_applicable = _to_int(section_5_2.get("v4"))
    if None not in {compliant, partial, non_compliant, not_applicable}:
        expected_total = compliant + partial + non_compliant + not_applicable
        expected_front = {
            "v2": expected_total,
            "v3": not_applicable,
            "v5": compliant,
            "v6": partial,
            "v7": non_compliant,
        }
        mismatches = []
        for key, expected in expected_front.items():
            actual = _to_int(front.get(key), None) if front and key in front else None
            if actual is not None and actual != expected:
                mismatches.append(f"{key}: 总体评价={actual}, 5.2={expected}")
        if mismatches:
            result["issues"].append("总体评价统计与 5.2 合计不一致：" + "；".join(mismatches))

        defect_count = partial + non_compliant
        table = section_6.get("var_6_table_1", {}) if isinstance(section_6.get("var_6_table_1"), dict) else {}
        rooms = table.get("rooms")
        if isinstance(rooms, list):
            risk_count = len([room for room in rooms if isinstance(room, dict)])
        else:
            content = section_6.get("var_6_content_1", {}) if isinstance(section_6.get("var_6_content_1"), dict) else {}
            risk_values = [_to_int(content.get(key), None) for key in ("v1", "v2", "v3")]
            risk_count = sum(risk_values) if None not in risk_values else None
        if risk_count is not None and defect_count != risk_count:
            diff = defect_count - risk_count
            result["issues"].append(f"section_5_2 缺陷项数为 {defect_count}，section_6 风险项数为 {risk_count}，差异为 {diff}")

    for chapter_id in ("section_6", "front_overall_3_1"):
        chapter = key_info.get(chapter_id, {}) if isinstance(key_info, dict) else {}
        issues = chapter.get("_consistency_issues", []) if isinstance(chapter, dict) else []
        if isinstance(issues, list):
            for issue in issues:
                if isinstance(issue, dict) and issue.get("message"):
                    message = str(issue["message"])
                    if message not in result["issues"]:
                        result["issues"].append(message)

    for issue in audit_section_6_risk_level_consistency(section_6):
        if issue not in result["issues"]:
            result["issues"].append(issue)

def integrity_check(path: str) -> dict:
    """
    完整性检查
    返回格式必须是字典: {"passed": bool, "issues": list}
    """
    print(f"[Tool: Integrity] 正在检查文件完整性: {path}")
    
    result = {
        "passed": False,
        "issues": []
    }

    # 1. 文件系统检查
    if not path or not os.path.exists(path):
        result["issues"].append("文件路径不存在")
        return result # 返回字典
    
    if os.path.getsize(path) == 0:
        result["issues"].append("生成的文件大小为 0 字节")
        return result # 返回字典

    # 2. 模板渲染残留检查
    try:
        content = _get_all_text_from_docx(path)
        
        # 检查是否包含 {{...}} 或 {%...%}
        unrendered_vars = re.findall(r'\{\{.*?\}\}', content)
        unrendered_logic = re.findall(r'\{%.*?%\}', content)
        
        if unrendered_vars:
            result["issues"].append(f"发现 {len(unrendered_vars)} 个未渲染的变量标签")
        
        if unrendered_logic:
            result["issues"].append(f"发现 {len(unrendered_logic)} 个未渲染的逻辑标签")
            
    except Exception as e:
        result["issues"].append(f"文档读取异常: {str(e)}")

    # 判定结果
    if not result["issues"]:
        result["passed"] = True
        
    return result # 关键：必须返回字典

def consistency_check(path: str, key_info: dict) -> dict:
    """
    一致性检查
    返回格式必须是字典: {"passed": bool, "issues": list}
    """
    print(f"[Tool: Consistency] 正在检查内容一致性...")
    
    result = {
        "passed": False,
        "issues": []
    }
    
    try:
        content = _get_all_text_from_docx(path)
        system_name = key_info.get("system_name", "")
        
        # 1. 系统名称检查
        if system_name and system_name not in content:
            result["issues"].append(f"文档中未检测到被测系统名称: '{system_name}'")
        
        # 2. 关键词检查
        if "符合" not in content and "不符合" not in content:
            result["issues"].append("文档中未检测到测评结论关键词(符合/不符合)")

        _add_count_consistency_issues(result, key_info)
        _add_overall_evaluation_boundary_issues(result, key_info)
            
    except Exception as e:
        result["issues"].append(f"一致性检查异常: {str(e)}")

    if not result["issues"]:
        result["passed"] = True
        
    return result # 关键：必须返回字典

def core_check(path: str) -> dict:
    # 占位函数：核心信息（被测系统、等级）一致性检查
    result = {
            "passed": False,
            "issues": []
            }
    result["passed"] = True
    return result
