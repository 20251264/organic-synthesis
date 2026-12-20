# -*- coding: utf-8 -*-
"""
Convert the authored Markdown report to DOCX.

This script only applies layout, fonts, tables, images, and page numbering.
It does not edit, summarize, or add report content.
"""

import argparse
import re
from pathlib import Path

from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.enum.section import WD_ORIENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

FONT = "Malgun Gothic"
NAVY = "1F3864"
LIGHT = "D9E2F3"
ALT = "F2F5FA"
GREY = "595959"


# Report models permitted for this project. The manuscript must name exactly one
# of them, and the DOCX author metadata is set from whichever it names.
def picture_width_cm(path: str) -> float:
    """Page width to give a figure, chosen so no figure grows too tall.

    Width is capped at the text column and otherwise set by the figure's own
    proportions against a maximum height, so a wide route scheme or chart fills
    the column while a near-square structure drawing stays a readable block
    rather than running down the page.
    """
    max_width, max_height, min_width = 15.5, 7.5, 6.0
    try:
        from PIL import Image

        with Image.open(path) as img:
            w, h = img.size
    except Exception:
        return max_width if "route" in path else 9.0
    if h == 0:
        return 9.0
    return max(min_width, min(max_width, max_height * (w / h)))


REPORT_MODELS = (
    ("Solar Pro 4", "solar-pro4"),
    ("Solar Mini 4.5", "solar-mini-4-5"),
)


def set_run_font(run, size=9.5, bold=None, italic=None, color=None):
    run.font.name = FONT
    run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold
    if italic is not None:
        run.italic = italic
    if color is not None:
        run.font.color.rgb = RGBColor.from_string(color)
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.append(rfonts)
    rfonts.set(qn("w:eastAsia"), FONT)


def set_cell_bg(cell, hex_color):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hex_color)
    tc_pr.append(shd)


def set_cell_margins(cell, top=50, start=80, bottom=50, end=80):
    tc_pr = cell._tc.get_or_add_tcPr()
    mar = OxmlElement("w:tcMar")
    for tag, val in (("top", top), ("start", start), ("bottom", bottom), ("end", end)):
        node = OxmlElement(f"w:{tag}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        mar.append(node)
    tc_pr.append(mar)


def set_repeat_header(row):
    tr_pr = row._tr.get_or_add_trPr()
    tbl_header = OxmlElement("w:tblHeader")
    tbl_header.set(qn("w:val"), "true")
    tr_pr.append(tbl_header)


def keep_table_together(table, max_rows=12):
    """Ask Word to keep a short table, and the caption after it, on one page.

    cantSplit stops a single row breaking in half, but a table can still be
    cut between rows at a page boundary. Keeping every paragraph in the table
    with the one after it makes Word move the whole table to the next page
    instead, and carries the caption along with it. A table too tall for one
    page is left alone, since binding it would only push a gap down the page.
    """
    if len(table.rows) > max_rows:
        return
    for row in table.rows:
        for cell in row.cells:
            for para in cell.paragraphs:
                para.paragraph_format.keep_with_next = True


def prevent_row_split(row):
    tr_pr = row._tr.get_or_add_trPr()
    cant_split = OxmlElement("w:cantSplit")
    tr_pr.append(cant_split)


def add_field(paragraph, instr):
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    instr_text = OxmlElement("w:instrText")
    instr_text.set(qn("xml:space"), "preserve")
    instr_text.text = instr
    fld_sep = OxmlElement("w:fldChar")
    fld_sep.set(qn("w:fldCharType"), "separate")
    txt = OxmlElement("w:t")
    txt.text = "1"
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    run = paragraph.add_run()
    run._r.append(fld_begin)
    run._r.append(instr_text)
    run._r.append(fld_sep)
    run._r.append(txt)
    run._r.append(fld_end)


def add_inline(paragraph, text, size=9.5, base_bold=False, color=None):
    """Add text with **bold** and `code` inline formatting."""
    token_re = re.compile(r"(\*\*.+?\*\*|`.+?`)")
    pos = 0
    for match in token_re.finditer(text):
        if match.start() > pos:
            run = paragraph.add_run(text[pos:match.start()])
            set_run_font(run, size=size, bold=base_bold, color=color)
        token = match.group(0)
        if token.startswith("**") and token.endswith("**"):
            run = paragraph.add_run(token[2:-2])
            set_run_font(run, size=size, bold=True, color=color)
        elif token.startswith("`") and token.endswith("`"):
            run = paragraph.add_run(token[1:-1])
            set_run_font(run, size=size - 0.5, bold=False, color="1F3864")
        pos = match.end()
    if pos < len(text):
        run = paragraph.add_run(text[pos:])
        set_run_font(run, size=size, bold=base_bold, color=color)


def write_cell(cell, text, size=7.8, bold=False, color=None, align=None):
    cell.text = ""
    p = cell.paragraphs[0]
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = 1.0
    if align is not None:
        p.alignment = align
    add_inline(p, text, size=size, base_bold=bold, color=color)
    cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    set_cell_margins(cell)


def add_table(doc, headers, rows, font_size=7.3):
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False

    # Allocate widths from content length, bounded for readability.
    def widths_for(data):
        weights = []
        for col in range(len(data[0])):
            longest = max(len(str(row[col])) for row in data)
            weights.append(min(max(longest, 12), 90))
        total = sum(weights)
        widths = [max(2.0, min(6.5, 17.0 * w / total)) for w in weights]
        # Normalize exactly to 17 cm.
        scale = 17.0 / sum(widths)
        return [w * scale for w in widths]

    all_rows = [headers] + rows
    widths = widths_for(all_rows)

    hdr = table.rows[0]
    set_repeat_header(hdr)
    prevent_row_split(hdr)
    for i, (head, width) in enumerate(zip(headers, widths)):
        cell = hdr.cells[i]
        cell.width = Cm(width)
        write_cell(cell, head, size=font_size + 0.2, bold=True, color="FFFFFF",
                   align=WD_ALIGN_PARAGRAPH.CENTER)
        set_cell_bg(cell, NAVY)

    for r_idx, row_data in enumerate(rows):
        row = table.add_row()
        prevent_row_split(row)
        for c_idx, (value, width) in enumerate(zip(row_data, widths)):
            cell = row.cells[c_idx]
            cell.width = Cm(width)
            write_cell(cell, value, size=font_size)
            if r_idx % 2 == 1:
                set_cell_bg(cell, ALT)
    keep_table_together(table)
    return table


def caption(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(6)
    add_inline(p, text, size=7.5, color=GREY)


def body(doc, text, size=9.0, space_after=3, italic=False, color=None):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.05
    add_inline(p, text, size=size, color=color)
    if italic:
        for run in p.runs:
            run.italic = True
    return p


def bullet(doc, text, size=9.0):
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(1)
    p.paragraph_format.line_spacing = 1.05
    add_inline(p, text, size=size)
    return p


def setup_document():
    doc = Document()

    sec = doc.sections[0]
    sec.orientation = WD_ORIENT.PORTRAIT
    sec.page_width = Cm(21.0)
    sec.page_height = Cm(29.7)
    sec.top_margin = Cm(1.8)
    sec.bottom_margin = Cm(1.8)
    sec.left_margin = Cm(2.0)
    sec.right_margin = Cm(2.0)

    normal = doc.styles["Normal"]
    normal.font.name = FONT
    normal.font.size = Pt(9.0)
    normal.element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
    normal.paragraph_format.space_after = Pt(3)

    for style_name in ("List Bullet",):
        style = doc.styles[style_name]
        style.font.name = FONT
        style.font.size = Pt(9.0)
        style.element.rPr.rFonts.set(qn("w:eastAsia"), FONT)

    for name, size in (("Heading 1", 15), ("Heading 2", 11.5)):
        style = doc.styles[name]
        style.font.name = FONT
        style.font.size = Pt(size)
        style.font.bold = True
        style.font.color.rgb = RGBColor.from_string(NAVY)
        style.element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
        style.paragraph_format.space_before = Pt(12)
        style.paragraph_format.space_after = Pt(5)
        style.paragraph_format.keep_with_next = True

    footer = sec.footer
    fp = footer.paragraphs[0]
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = fp.add_run("AI 예측 기반 라세미체 플루옥세틴 합성 분석 | 2026-12-21 | ")
    set_run_font(r, size=8, color=GREY)
    add_field(fp, " PAGE ")
    for run in fp.runs:
        set_run_font(run, size=8, color=GREY)

    return doc


def parse_markdown(path):
    lines = Path(path).read_text(encoding="utf-8").splitlines()
    blocks = []
    i = 0
    while i < len(lines):
        line = lines[i].rstrip()
        if not line.strip():
            i += 1
            continue

        if line.startswith("!["):
            match = re.match(r"!\[(.*?)\]\((.*?)\)$", line.strip())
            if match:
                blocks.append(("image", match.group(1), match.group(2)))
                i += 1
                continue

        if line.startswith("|"):
            table_lines = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                table_lines.append(lines[i].strip())
                i += 1
            # Remove separator row (second line) and parse pipes.
            parsed = []
            for j, tbl_line in enumerate(table_lines):
                if j == 1 and re.match(r"^\|[\s:\-\|]+\|$", tbl_line):
                    continue
                cells = [c.strip() for c in tbl_line.strip("|").split("|")]
                parsed.append(cells)
            if parsed:
                blocks.append(("table", parsed[0], parsed[1:]))
            continue

        if line.startswith("### "):
            blocks.append(("heading2", line[4:].strip()))
            i += 1
            continue
        if line.startswith("## "):
            blocks.append(("heading1", line[3:].strip()))
            i += 1
            continue
        if line.startswith("# "):
            blocks.append(("title", line[2:].strip()))
            i += 1
            continue
        if line.startswith("> "):
            blocks.append(("quote", line[2:].strip()))
            i += 1
            continue
        if line.startswith("- "):
            blocks.append(("bullet", line[2:].strip()))
            i += 1
            continue

        blocks.append(("paragraph", line.strip()))
        i += 1
    return blocks


def main():
    parser = argparse.ArgumentParser(description="Render an authored Markdown report to DOCX.")
    parser.add_argument("--input", default="data/targets/fluoxetine-multistep-validation/report/report_2026-12-21.md")
    parser.add_argument("--output", default="report/report.docx")
    args = parser.parse_args()

    md_path = Path(args.input)
    out_path = Path(args.output)
    blocks = parse_markdown(md_path)

    title_text = next((b[1] for b in blocks if b[0] == "title"), "Synthesis report")
    parts = []
    for b in blocks:
        if b[0] == "table":
            parts.extend(str(x) for x in b[1])
            parts.extend(str(x) for row in b[2] for x in row)
        elif len(b) > 1 and isinstance(b[1], str):
            parts.append(b[1])
    all_text = "\n".join(parts)
    declared = [m for m in REPORT_MODELS if m[0] in all_text and m[1] in all_text]
    if not declared:
        allowed = " or ".join(f"{name} ({ident})" for name, ident in REPORT_MODELS)
        raise SystemExit(f"The manuscript must identify its report model as {allowed}.")
    if len(declared) > 1:
        names = ", ".join(name for name, _ in declared)
        raise SystemExit(f"The manuscript names more than one report model: {names}.")
    report_model = declared[0]

    doc = setup_document()

    first_title = True
    metadata_count = 0
    for block in blocks:
        kind = block[0]
        if kind == "title":
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(10)
            p.paragraph_format.space_after = Pt(4)
            r = p.add_run(block[1])
            set_run_font(r, size=20, bold=True, color=NAVY)
            first_title = False
        elif kind == "heading1":
            doc.add_heading(block[1], level=1)
        elif kind == "heading2":
            doc.add_heading(block[1], level=2)
        elif kind == "quote":
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Cm(0.5)
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(6)
            add_inline(p, block[1], size=9, color="444444")
            for run in p.runs:
                run.italic = True
        elif kind == "bullet":
            bullet(doc, block[1])
        elif kind == "image":
            alt, path = block[1], block[2]
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(4)
            p.paragraph_format.space_after = Pt(1)
            p.add_run().add_picture(path, width=Cm(picture_width_cm(path)))
            caption(doc, alt)
        elif kind == "table":
            headers, rows = block[1], block[2]
            add_table(doc, headers, rows)
            # A table is followed by a caption in the source only when a separate
            # paragraph exists; the Markdown tables above are self-describing.
        else:
            text = block[1]
            if text.startswith("**보고서 작성 모델:**") or text.startswith("**작성일:**") or text.startswith("**대상:**"):
                p = doc.add_paragraph()
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p.paragraph_format.space_after = Pt(1)
                add_inline(p, text, size=9.0)
                metadata_count += 1
            else:
                body(doc, text)

    doc.core_properties.title = title_text
    doc.core_properties.author = f"{report_model[0]} ({report_model[1]})"
    doc.core_properties.subject = "AI-assisted synthesis route, condition, and yield analysis"
    doc.core_properties.comments = "Model predictions and literature/calculation values; not experimental results."

    doc.save(out_path)


if __name__ == "__main__":
    main()
