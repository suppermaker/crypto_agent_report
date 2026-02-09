#!/usr/bin/env python3
"""
Convert Markdown to DOCX using the pre-configured reference template.

Usage:
    python convert_to_docx.py <input.md> [output.docx]

If output.docx is not specified, it will use the same name as input with .docx extension.
"""

import subprocess
import sys
import os


def get_template_path():
    """Get the absolute path to the reference template."""
    script_dir = os.path.dirname(os.path.abspath(__file__))
    skill_dir = os.path.dirname(script_dir)
    template_path = os.path.join(skill_dir, 'templates', 'reference.docx')
    return template_path


def convert_md_to_docx(input_md, output_docx=None):
    """
    Convert Markdown file to DOCX using pandoc with the reference template.

    Args:
        input_md: Path to input Markdown file
        output_docx: Path to output DOCX file (optional, auto-generated if not provided)

    Returns:
        Path to the generated DOCX file
    """
    # Validate input file
    if not os.path.exists(input_md):
        print(f"Error: Input file not found: {input_md}")
        sys.exit(1)

    # Generate output path if not provided
    if output_docx is None:
        output_docx = os.path.splitext(input_md)[0] + '.docx'

    # Get template path
    template_path = get_template_path()

    if not os.path.exists(template_path):
        print(f"Error: Reference template not found: {template_path}")
        print("Please run create_chinese_template.py first to create the template.")
        sys.exit(1)

    # Build pandoc command
    cmd = [
        'pandoc',
        input_md,
        '-o', output_docx,
        f'--reference-doc={template_path}',
        '--toc',
        '--toc-depth=3',
        '--number-sections',
        '--highlight-style=kate'
    ]

    print(f"Converting: {input_md}")
    print(f"Template:   {template_path}")
    print(f"Output:     {output_docx}")
    print()

    # Execute pandoc
    try:
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode != 0:
            print(f"Error: pandoc failed with exit code {result.returncode}")
            if result.stderr:
                print(f"stderr: {result.stderr}")
            sys.exit(1)

        print(f"[OK] Successfully created: {output_docx}")
        return output_docx

    except FileNotFoundError:
        print("Error: pandoc is not installed or not in PATH")
        print("Install with: winget install JohnMacFarlane.Pandoc")
        sys.exit(1)


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)

    input_md = sys.argv[1]
    output_docx = sys.argv[2] if len(sys.argv) > 2 else None

    convert_md_to_docx(input_md, output_docx)


if __name__ == '__main__':
    main()