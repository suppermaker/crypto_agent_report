from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
import re



# 图编号正则：图 + [A-G] + . + [0-9] + - + [0-100]
# 题注：**整段以**“图A.1-1”开头的才视为图题，避免正文里“……如图A.1-1所示”这类引用被误判成题注
FIGURE_CAPTION_PATTERN = re.compile(
    r"^图([A-G])\.([0-9])-(100|[0-9]|[1-9][0-9])(?:\s+|$)"
)
# 引用：段落中包含“A.1-1”（如 A.1-1、B.2-10）则把该处替换为 REF 字段，显示为“图A.1-1”
FIGURE_REF_PATTERN = re.compile(
    r"([A-G])\.([0-9])-(100|[0-9]|[1-9][0-9])"
)


def _figure_label_to_bookmark_name(letter: str, num1: str, num2: str) -> str:
    """例：A, 1, 1 -> fig_A_1_1（Word 书签名仅允许字母数字下划线）"""
    return f"fig_{letter}_{num1}_{num2}"


def add_bookmark_to_paragraph(paragraph, bookmark_name: str, bookmark_id: int) -> None:
    """
    在指定段落中加一个书签，只包住该段落里的纯文本 run（w:t），
    不把同一段落中的图片、绘图等对象算进书签范围，避免在 Word 中看起来像是“整格/整表格”都被加了标签。
    """
    p = paragraph._p  # 底层 w:p
    # 收集当前段落中，真正包含文本（w:t）的 run 节点，忽略图片等非文本内容
    text_runs = []
    for el in p.iter():
        # 只关心 run 节点（w:r）
        if not el.tag.endswith("}r"):
            continue
        # 这个 run 下面是否有非空的 w:t
        has_text = False
        for t in el.iter():
            if t.tag.endswith("}t") and (t.text is not None):
                has_text = True
                break
        if has_text:
            text_runs.append(el)

    if not text_runs:
        return

    # bookmarkStart
    bookmark_start = OxmlElement("w:bookmarkStart")
    bookmark_start.set(qn("w:id"), str(bookmark_id))
    bookmark_start.set(qn("w:name"), bookmark_name)

    # bookmarkEnd
    bookmark_end = OxmlElement("w:bookmarkEnd")
    bookmark_end.set(qn("w:id"), str(bookmark_id))

    # 只包住当前段落内的“有文字的 run”，不跨到段落/表格外
    first_run = text_runs[0]
    last_run = text_runs[-1]
    first_run.addprevious(bookmark_start)
    last_run.addnext(bookmark_end)

def replace_para_with_ref_field(paragraph, bookmark_name: str, display_text: str) -> None:
    """
    把段落内容替换成一个 REF 书签的字段（Ctrl+单击可跳转）。
    """
    p = paragraph._p

    # 清空原有子元素（run 等）
    for child in list(p):
        p.remove(child)

    # <w:fldSimple w:instr=" REF bookmarkName \h ">
    fld_simple = OxmlElement("w:fldSimple")
    fld_simple.set(qn("w:instr"), f" REF {bookmark_name} \\h ")

    r = OxmlElement("w:r")
    t = OxmlElement("w:t")
    t.text = display_text
    r.append(t)
    fld_simple.append(r)

    p.append(fld_simple)


def _append_run(p, text: str) -> None:
    """在段落 p 末尾追加一个 w:r，内容为 text。"""
    if not text:
        return
    r = OxmlElement("w:r")
    t = OxmlElement("w:t")
    t.text = text
    r.append(t)
    p.append(r)


def _append_ref_field(p, bookmark_name: str, display_text: str) -> None:
    """在段落 p 末尾追加一个 REF 字段（Ctrl+单击可跳转）。"""
    fld_simple = OxmlElement("w:fldSimple")
    fld_simple.set(qn("w:instr"), f" REF {bookmark_name} \\h ")
    r = OxmlElement("w:r")
    t = OxmlElement("w:t")
    t.text = display_text
    r.append(t)
    fld_simple.append(r)
    p.append(fld_simple)


def replace_paragraph_refs_with_fields(paragraph, pattern: re.Pattern, text: str | None = None) -> None:
    """
    若段落文本中包含 pattern 匹配的“图X.Y-Z”，则把每一处匹配替换为 REF 字段，其余文字保留。
    pattern 需带捕获组 (letter, num1, num2)。
    text: 若已事先取好段落文本可传入，避免重复访问 paragraph.text。
    """
    if text is None:
        text = paragraph.text
    parts = []  # [(start, end, None)|(start, end, (letter, num1, num2))]
    last_end = 0
    for m in pattern.finditer(text):
        if m.start() > last_end:
            parts.append((last_end, m.start(), None))
        parts.append((m.start(), m.end(), (m.group(1), m.group(2), m.group(3))))
        last_end = m.end()
    if last_end < len(text):
        parts.append((last_end, len(text), None))

    if not parts:
        return

    p = paragraph._p
    for child in list(p):
        p.remove(child)

    for start, end, ref in parts:
        if ref is None:
            _append_run(p, text[start:end])
        else:
            letter, num1, num2 = ref
            bookmark_name = _figure_label_to_bookmark_name(letter, num1, num2)
            display = f"{letter}.{num1}-{num2}"  # 不再额外加“图”字，保持与原匹配文本一致
            _append_ref_field(p, bookmark_name, display)


def iter_table_paragraphs(doc):
    """遍历文档中所有表格内的段落（用于只处理表格中的图编号）。"""
    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                for para in cell.paragraphs:
                    yield para


def process_table_figure_refs(doc: Document, bookmark_id_start: int = 200) -> int:
    """
    仅处理表格中的“图A.1-1”形式：
    - 段落中包含“图A.1-1 ”（末尾有空格）-> 在该段落上加书签；
    - 段落中包含“A.1-1”-> 把该处替换为 REF 字段，Ctrl+点击跳转到该书签。
    图编号正则：图 + [A-G] + . + [0-9] + - + [0-100]。
    返回下一个可用的 bookmark_id。
    """
    next_id = bookmark_id_start
    # 第一遍：取一次 text，加书签，并缓存 (para, text) 供第二遍使用，避免第二遍再算 para.text
    paras_with_text = []
    for para in iter_table_paragraphs(doc):
        text = para.text
        paras_with_text.append((para, text))
        m = FIGURE_CAPTION_PATTERN.search(text)
        if m:
            letter, num1, num2 = m.group(1), m.group(2), m.group(3)
            bookmark_name = _figure_label_to_bookmark_name(letter, num1, num2)
            add_bookmark_to_paragraph(para, bookmark_name, next_id)
            next_id += 1

    # 第二遍：用缓存的 text 判断，只对需要替换的段落调用替换（并传入缓存的 text）
    for para, text in paras_with_text:
        if FIGURE_CAPTION_PATTERN.search(text):
            continue
        if FIGURE_REF_PATTERN.search(text):
            replace_paragraph_refs_with_fields(para, FIGURE_REF_PATTERN, text=text)

    return next_id


def post_process_with_python_docx(TEMPLATE_PATH: str, FINAL_OUTPUT_PATH: str | None = None) -> None:
    """
    打开 docx，对表格中的“图A.1-1”题注加书签、引用改为 REF 字段，然后保存。

    可以是同一路径：FINAL_OUTPUT_PATH 不传或与 TEMPLATE_PATH 相同时，将原地修改并覆盖原文件。
    """
    doc = Document(TEMPLATE_PATH)

    process_table_figure_refs(doc)

    out_path = FINAL_OUTPUT_PATH if FINAL_OUTPUT_PATH is not None else TEMPLATE_PATH
    doc.save(out_path)
    print(f"✅ 图片交叉引用处理完成。")

if __name__ == "__main__":
    post_process_with_python_docx("./generated_report/crypto_report_20260304_215720.docx")