#!/usr/bin/env python3
"""
修改 pandoc reference.docx 模板，设置符合中国人审美的专业样式

使用方法:
1. pip install python-docx
2. python create_chinese_template.py
"""

import os
import sys

# 自动安装依赖
try:
    from docx import Document
    from docx.shared import Pt, Cm, RGBColor
    from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
    from docx.oxml.ns import qn
    from docx.oxml import OxmlElement
except ImportError:
    print("正在安装 python-docx...")
    import subprocess
    subprocess.check_call([sys.executable, "-m", "pip", "install", "python-docx", "-q"])
    from docx import Document
    from docx.shared import Pt, Cm, RGBColor
    from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
    from docx.oxml.ns import qn
    from docx.oxml import OxmlElement


def add_bottom_border(style, color='003366', size='8'):
    """为段落样式添加底部边框"""
    pPr = style.element.get_or_add_pPr()
    pBdr = OxmlElement('w:pBdr')
    bottom = OxmlElement('w:bottom')
    bottom.set(qn('w:val'), 'single')
    bottom.set(qn('w:sz'), size)
    bottom.set(qn('w:color'), color)
    bottom.set(qn('w:space'), '1')
    pBdr.append(bottom)
    pPr.append(pBdr)


def set_style_font(style, en_font, cn_font, size_pt, color_rgb=None, bold=False, italic=False):
    """设置样式的字体"""
    font = style.font
    font.name = en_font
    font.size = Pt(size_pt)
    font.bold = bold
    font.italic = italic
    if color_rgb:
        font.color.rgb = color_rgb

    # 设置中文字体 - 需要同时设置多个属性
    rPr = style.element.get_or_add_rPr()
    rFonts = rPr.get_or_add_rFonts()

    # 关键：必须先移除主题字体设置，否则主题字体会覆盖具体字体
    # Remove theme font attributes that override explicit fonts
    for attr in ['asciiTheme', 'hAnsiTheme', 'eastAsiaTheme', 'cstheme']:
        attrib_name = qn(f'w:{attr}')
        if attrib_name in rFonts.attrib:
            del rFonts.attrib[attrib_name]

    # 设置具体字体
    rFonts.set(qn('w:ascii'), en_font)
    rFonts.set(qn('w:hAnsi'), en_font)
    rFonts.set(qn('w:eastAsia'), cn_font)
    rFonts.set(qn('w:cs'), en_font)


def modify_template(template_path, output_path):
    """修改模板样式"""

    print(f"正在读取模板: {template_path}")
    doc = Document(template_path)
    styles = doc.styles

    # 颜色定义
    DARK_BLUE = RGBColor(0, 51, 102)      # #003366
    MEDIUM_BLUE = RGBColor(0, 82, 147)    # #005293
    LIGHT_BLUE = RGBColor(51, 102, 153)   # #336699
    DARK_GRAY = RGBColor(68, 68, 68)      # #444444
    BLACK = RGBColor(0, 0, 0)

    # ========== Title 样式 ==========
    print("  设置 Title 样式...")
    title = styles['Title']
    set_style_font(title, 'Times New Roman', '黑体', 22, DARK_BLUE, bold=True)
    title.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title.paragraph_format.space_before = Pt(0)
    title.paragraph_format.space_after = Pt(24)
    title.paragraph_format.line_spacing = 1.5

    # ========== Heading 1 样式 ==========
    print("  设置 Heading 1 样式...")
    h1 = styles['Heading 1']
    set_style_font(h1, 'Times New Roman', '黑体', 16, DARK_BLUE, bold=True)
    h1.paragraph_format.space_before = Pt(24)
    h1.paragraph_format.space_after = Pt(12)
    h1.paragraph_format.line_spacing = 1.5
    h1.paragraph_format.keep_with_next = True
    add_bottom_border(h1, '003366', '8')

    # ========== Heading 2 样式 ==========
    print("  设置 Heading 2 样式...")
    h2 = styles['Heading 2']
    set_style_font(h2, 'Times New Roman', '黑体', 14, MEDIUM_BLUE, bold=True)
    h2.paragraph_format.space_before = Pt(18)
    h2.paragraph_format.space_after = Pt(8)
    h2.paragraph_format.line_spacing = 1.5
    h2.paragraph_format.keep_with_next = True

    # ========== Heading 3 样式 ==========
    print("  设置 Heading 3 样式...")
    h3 = styles['Heading 3']
    set_style_font(h3, 'Times New Roman', '黑体', 12, LIGHT_BLUE, bold=True)
    h3.paragraph_format.space_before = Pt(14)
    h3.paragraph_format.space_after = Pt(6)
    h3.paragraph_format.line_spacing = 1.5
    h3.paragraph_format.keep_with_next = True

    # ========== Heading 4 样式 ==========
    print("  设置 Heading 4 样式...")
    h4 = styles['Heading 4']
    set_style_font(h4, 'Times New Roman', '黑体', 11, DARK_GRAY, bold=True)
    h4.paragraph_format.space_before = Pt(12)
    h4.paragraph_format.space_after = Pt(4)
    h4.paragraph_format.line_spacing = 1.5

    # ========== Body Text 样式 (pandoc用这个作为正文) ==========
    print("  设置 Body Text 样式...")
    body = styles['Body Text']
    set_style_font(body, 'Times New Roman', '宋体', 11, BLACK)
    body.paragraph_format.line_spacing = 1.5
    body.paragraph_format.space_after = Pt(6)
    body.paragraph_format.first_line_indent = None

    # ========== First Paragraph 样式 ==========
    print("  设置 First Paragraph 样式...")
    first_para = styles['First Paragraph']
    set_style_font(first_para, 'Times New Roman', '宋体', 11, BLACK)
    first_para.paragraph_format.line_spacing = 1.5
    first_para.paragraph_format.space_after = Pt(6)

    # ========== TOC Heading 样式 ==========
    print("  设置 TOC Heading 样式...")
    if 'TOC Heading' in styles:
        toc = styles['TOC Heading']
        set_style_font(toc, 'Times New Roman', '黑体', 16, DARK_BLUE, bold=True)

    # ========== Block Text 样式 ==========
    print("  设置 Block Text 样式...")
    if 'Block Text' in styles:
        block = styles['Block Text']
        set_style_font(block, 'Times New Roman', '宋体', 10, DARK_GRAY)
        block.paragraph_format.left_indent = Cm(1)
        block.paragraph_format.line_spacing = 1.3

    # ========== 保存文档 ==========
    doc.save(output_path)
    print(f"\n[OK] Template saved: {output_path}")


def main():
    # 获取路径
    script_dir = os.path.dirname(os.path.abspath(__file__))
    skill_dir = os.path.dirname(script_dir)
    templates_dir = os.path.join(skill_dir, 'templates')

    template_path = os.path.join(templates_dir, 'reference.docx')
    output_path = os.path.join(templates_dir, 'reference_new.docx')  # 保存到新文件，避免文件锁定问题

    # 检查模板是否存在
    if not os.path.exists(template_path):
        print(f"错误: 找不到模板文件 {template_path}")
        print("请先运行: pandoc -o templates/reference.docx --print-default-data-file reference.docx")
        sys.exit(1)

    # 修改模板
    modify_template(template_path, output_path)

    print()
    print("=" * 60)
    print("样式设置完成！")
    print("=" * 60)
    print()
    print("样式说明:")
    print("  - Title:      22pt 黑体, 深蓝色 #003366, 居中")
    print("  - Heading 1:  16pt 黑体, 深蓝色, 带底部边框")
    print("  - Heading 2:  14pt 黑体, 中蓝色 #005293")
    print("  - Heading 3:  12pt 黑体, 浅蓝色 #336699")
    print("  - Heading 4:  11pt 黑体, 深灰色")
    print("  - Body Text:  11pt 宋体, 1.5倍行距")
    print()
    print("使用方法:")
    print(f"  pandoc input.md -o output.docx --reference-doc=\"{output_path}\" --toc --number-sections")
    print()


if __name__ == '__main__':
    main()
