#!/usr/bin/env python3
"""
Create a professional Word template for block cipher security analysis reports.
This template is used with pandoc's --reference-doc option.
"""

from docx import Document
from docx.shared import Pt, Inches, Cm, RGBColor
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import os

def set_chinese_font(run, font_name='Microsoft YaHei', font_name_ascii='Times New Roman'):
    """Set font for both Chinese and English characters."""
    run.font.name = font_name_ascii
    r = run._element
    rPr = r.get_or_add_rPr()
    rFonts = rPr.get_or_add_rFonts()
    rFonts.set(qn('w:eastAsia'), font_name)

def create_professional_template(output_path):
    """Create a professional Word template with custom styles."""
    doc = Document()

    # ========== Page Setup ==========
    sections = doc.sections
    for section in sections:
        section.page_width = Inches(8.5)
        section.page_height = Inches(11)
        section.left_margin = Inches(1)
        section.right_margin = Inches(1)
        section.top_margin = Inches(1)
        section.bottom_margin = Inches(1)

    # ========== Define Styles ==========
    styles = doc.styles

    # ----- Title Style (报告标题) -----
    title_style = styles['Title']
    title_style.font.size = Pt(22)
    title_style.font.bold = True
    title_style.font.color.rgb = RGBColor(0, 51, 102)  # Dark blue
    title_style.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title_style.paragraph_format.space_before = Pt(0)
    title_style.paragraph_format.space_after = Pt(24)

    # ----- Heading 1 Style (一级标题) -----
    h1_style = styles['Heading 1']
    h1_style.font.size = Pt(16)
    h1_style.font.bold = True
    h1_style.font.color.rgb = RGBColor(0, 51, 102)  # Dark blue
    h1_style.paragraph_format.space_before = Pt(18)
    h1_style.paragraph_format.space_after = Pt(12)
    h1_style.paragraph_format.keep_with_next = True
    # Add bottom border
    pPr = h1_style.element.get_or_add_pPr()
    pBdr = OxmlElement('w:pBdr')
    bottom = OxmlElement('w:bottom')
    bottom.set(qn('w:val'), 'single')
    bottom.set(qn('w:sz'), '12')  # 1.5pt
    bottom.set(qn('w:color'), '003366')
    pBdr.append(bottom)
    pPr.append(pBdr)

    # ----- Heading 2 Style (二级标题) -----
    h2_style = styles['Heading 2']
    h2_style.font.size = Pt(14)
    h2_style.font.bold = True
    h2_style.font.color.rgb = RGBColor(0, 82, 147)  # Medium blue
    h2_style.paragraph_format.space_before = Pt(14)
    h2_style.paragraph_format.space_after = Pt(8)
    h2_style.paragraph_format.keep_with_next = True

    # ----- Heading 3 Style (三级标题) -----
    h3_style = styles['Heading 3']
    h3_style.font.size = Pt(12)
    h3_style.font.bold = True
    h3_style.font.color.rgb = RGBColor(51, 102, 153)  # Light blue
    h3_style.paragraph_format.space_before = Pt(12)
    h3_style.paragraph_format.space_after = Pt(6)
    h3_style.paragraph_format.keep_with_next = True

    # ----- Heading 4 Style (四级标题) -----
    h4_style = styles['Heading 4']
    h4_style.font.size = Pt(11)
    h4_style.font.bold = True
    h4_style.font.italic = False
    h4_style.font.color.rgb = RGBColor(68, 68, 68)  # Dark gray
    h4_style.paragraph_format.space_before = Pt(10)
    h4_style.paragraph_format.space_after = Pt(4)

    # ----- Normal Style (正文) -----
    normal_style = styles['Normal']
    normal_style.font.size = Pt(11)
    normal_style.font.name = 'Times New Roman'
    normal_style.paragraph_format.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
    normal_style.paragraph_format.space_after = Pt(8)
    normal_style.paragraph_format.first_line_indent = Pt(0)
    # Set Chinese font
    rPr = normal_style.element.get_or_add_rPr()
    rFonts = rPr.get_or_add_rFonts()
    rFonts.set(qn('w:eastAsia'), 'SimSun')  # 宋体 for body text

    # ----- Block Quote Style -----
    try:
        quote_style = styles.add_style('Block Quote', WD_STYLE_TYPE.PARAGRAPH)
    except:
        quote_style = styles['Block Quote']
    quote_style.font.size = Pt(10)
    quote_style.font.italic = True
    quote_style.font.color.rgb = RGBColor(102, 102, 102)
    quote_style.paragraph_format.left_indent = Inches(0.5)
    quote_style.paragraph_format.right_indent = Inches(0.5)
    quote_style.paragraph_format.space_before = Pt(6)
    quote_style.paragraph_format.space_after = Pt(6)

    # ----- Table Style -----
    # Note: Table styles in python-docx are limited, but we set defaults

    # ----- Code Style -----
    try:
        code_style = styles.add_style('Code', WD_STYLE_TYPE.PARAGRAPH)
    except:
        code_style = styles['Code']
    code_style.font.name = 'Consolas'
    code_style.font.size = Pt(9)
    code_style.paragraph_format.space_before = Pt(6)
    code_style.paragraph_format.space_after = Pt(6)

    # ----- TOC Heading Style -----
    toc_style = styles['TOC Heading']
    toc_style.font.size = Pt(16)
    toc_style.font.bold = True
    toc_style.font.color.rgb = RGBColor(0, 51, 102)

    # ========== Add Sample Content for Style Reference ==========
    # This content helps pandoc understand the styles

    # Title
    title = doc.add_paragraph('Report Title', style='Title')

    # Heading 1
    h1 = doc.add_paragraph('1. First Level Heading', style='Heading 1')

    # Normal paragraph
    p = doc.add_paragraph('This is normal body text. ', style='Normal')
    p.add_run('This text is bold.').bold = True
    p.add_run(' This text is normal. ')
    p.add_run('This text is italic.').italic = True

    # Heading 2
    h2 = doc.add_paragraph('1.1 Second Level Heading', style='Heading 2')

    # Another paragraph
    doc.add_paragraph('Additional body text with sample content for reference.', style='Normal')

    # Heading 3
    h3 = doc.add_paragraph('1.1.1 Third Level Heading', style='Heading 3')

    # Heading 4
    h4 = doc.add_paragraph('1.1.1.1 Fourth Level Heading', style='Heading 4')

    # Sample table
    table = doc.add_table(rows=3, cols=4)
    table.style = 'Table Grid'
    table.alignment = WD_TABLE_ALIGNMENT.CENTER

    # Set table header
    header_cells = table.rows[0].cells
    headers = ['Attack Type', 'Time Complexity', 'Data Complexity', 'Feasibility']
    for i, header in enumerate(headers):
        header_cells[i].text = header
        # Bold header
        for paragraph in header_cells[i].paragraphs:
            for run in paragraph.runs:
                run.bold = True
            paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER

    # Sample data rows
    data = [
        ['Differential', '2^47', '2^47 CP', 'Low'],
        ['Linear', '2^43', '2^43 KP', 'Medium'],
    ]
    for row_idx, row_data in enumerate(data):
        row = table.rows[row_idx + 1]
        for col_idx, cell_text in enumerate(row_data):
            row.cells[col_idx].text = cell_text
            for paragraph in row.cells[col_idx].paragraphs:
                paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER

    # Set column widths
    for row in table.rows:
        row.cells[0].width = Inches(1.5)
        row.cells[1].width = Inches(1.5)
        row.cells[2].width = Inches(1.5)
        row.cells[3].width = Inches(1.2)

    # Bullet list
    doc.add_paragraph('Sample bullet point 1', style='List Bullet')
    doc.add_paragraph('Sample bullet point 2', style='List Bullet')

    # Numbered list
    doc.add_paragraph('Sample numbered item 1', style='List Number')
    doc.add_paragraph('Sample numbered item 2', style='List Number')

    # Save document
    doc.save(output_path)
    print(f"Template created: {output_path}")

def main():
    # Get the script directory
    script_dir = os.path.dirname(os.path.abspath(__file__))
    templates_dir = os.path.join(os.path.dirname(script_dir), 'templates')

    # Ensure templates directory exists
    os.makedirs(templates_dir, exist_ok=True)

    # Create template
    output_path = os.path.join(templates_dir, 'reference.docx')
    create_professional_template(output_path)

    print("\n✓ Professional Word template created successfully!")
    print(f"  Location: {output_path}")
    print("\n  Usage with pandoc:")
    print(f"  pandoc input.md -o output.docx --reference-doc={output_path}")

if __name__ == '__main__':
    main()
