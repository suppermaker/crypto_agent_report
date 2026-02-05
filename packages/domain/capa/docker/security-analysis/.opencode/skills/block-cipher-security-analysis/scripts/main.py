"""
Block Cipher Security Analysis Skill
Generates comprehensive security analysis reports for block cipher algorithms.

When invoked, this skill will:
1. Collect user preferences via AskUserQuestion (学历、分析方向、分析维度、时间范围)
2. Search DBLP for cryptographic research papers
3. Generate a customized security analysis report
4. Save the report to a Markdown file in ./reports/ directory (project root)
5. Optionally convert to DOCX using pandoc
"""

import os
import subprocess
from datetime import datetime


def save_report(cipher_name, content, preferences):
    """
    Save report to working directory ./reports/{cipher}_{timestamp}.md

    IMPORTANT: Always saves to {working_directory}/reports/,
    NOT to .opencode/skills/.../reports/

    Example:
    - Working dir: C:/Users/user/projects/myproject/
    - Saves to: C:/Users/user/projects/myproject/reports/DES_security_analysis.md
    """
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{cipher_name}_security_analysis_{timestamp}.md"

    # 使用当前工作目录（用户执行命令的地方）
    working_dir = os.getcwd()
    reports_dir = os.path.join(working_dir, "reports")
    os.makedirs(reports_dir, exist_ok=True)

    filepath = os.path.join(reports_dir, filename)

    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(content)

    # 返回相对路径
    return os.path.join("reports", filename)


def convert_md_to_docx(md_file_path):
    """
    使用 pandoc 将 Markdown 文件转换为美化的 DOCX。

    用法: convert_md_to_docx("reports/DES_security_analysis.md")
    返回: DOCX 文件路径，如 "reports/DES_security_analysis.docx"

    美化选项:
    - 使用更大的字体 (12pt)
    - 设置页边距
    - 启用目录
    - 美化表格样式
    """
    # 检查文件是否存在
    if not os.path.exists(md_file_path):
        raise FileNotFoundError(f"文件不存在: {md_file_path}")

    # 生成输出文件名
    docx_path = md_file_path.replace('.md', '.docx')

    # 调用 pandoc，添加美化选项
    cmd = [
        'pandoc',
        md_file_path,
        '-o', docx_path,
        '--from', 'markdown',
        '--to', 'docx',
        # 美化选项
        '--toc',  # 生成目录
        '--toc-depth=2',  # 目录深度到二级标题
        '--number-sections',  # 自动编号章节
        '-V', 'fontsize=12pt',  # 字体大小
        '-V', 'geometry:margin=1in',  # 页边距
        '-V', 'linestretch=1.25',  # 行距
    ]

    try:
        subprocess.run(cmd, capture_output=True, text=True, check=True)
        return docx_path
    except FileNotFoundError:
        raise RuntimeError("pandoc 未安装。请先安装: winget install JohnMacFarlane.Pandoc")
    except subprocess.CalledProcessError as e:
        raise RuntimeError(f"转换失败: {e.stderr}")