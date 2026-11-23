# -*- coding: utf-8 -*-
"""Markdown(제한된 문법) -> DOCX 변환기 (python-docx)."""
import re, sys, io, json
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

EA, LAT, MONO = "맑은 고딕", "Malgun Gothic", "Consolas"
def font(run, size=None, bold=None, mono=False, color=None):
    f = run.font; f.name = MONO if mono else LAT
    rpr = run._element.get_or_add_rPr(); rf = rpr.find(qn("w:rFonts"))
    if rf is None: rf = OxmlElement("w:rFonts"); rpr.append(rf)
    for k in ("w:eastAsia", "w:ascii", "w:hAnsi"): rf.set(qn(k), (MONO if mono else (EA if k == "w:eastAsia" else LAT)))
    if size: f.size = Pt(size)
    if bold is not None: f.bold = bold
    if color: f.color.rgb = RGBColor(*color)
INL = re.compile(r"(\*\*[^*]+\*\*|`[^`]+`)")
def inline(par, text, size=10, bold=False, color=None):
    for tok in INL.split(text):
        if not tok: continue
        if tok.startswith("**") and tok.endswith("**"): font(par.add_run(tok[2:-2]), size, True, color=color)
        elif tok.startswith("`") and tok.endswith("`"): font(par.add_run(tok[1:-1]), size - .5, mono=True, color=color)
        else: font(par.add_run(tok), size, bold, color=color)
def shade(cell, fill):
    tcPr = cell._element.get_or_add_tcPr(); s = OxmlElement("w:shd")
    s.set(qn("w:val"), "clear"); s.set(qn("w:color"), "auto"); s.set(qn("w:fill"), fill); tcPr.append(s)
def cells(line): return [c.strip() for c in line.strip().strip("|").split("|")]
def build(paths, out, title, subtitle, meta):
    doc = Document(); sec = doc.sections[0]
    sec.page_width, sec.page_height = Cm(21), Cm(29.7)
    sec.left_margin = sec.right_margin = sec.top_margin = sec.bottom_margin = Cm(2)
    st = doc.styles["Normal"]; st.font.name = LAT; st.font.size = Pt(10); st.element.rPr.rFonts.set(qn("w:eastAsia"), EA)
    for _ in range(6): doc.add_paragraph()
    for txt, sz, col in ((title, 24, (0x1F, 0x3A, 0x5F)), (subtitle, 13, (0x55, 0x55, 0x55))):
        p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; font(p.add_run(txt), sz, sz > 20, color=col)
    for _ in range(8): doc.add_paragraph()
    for m in meta:
        p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; font(p.add_run(m), 11)
    doc.add_page_break()
    for path in paths:
        L = io.open(path, encoding="utf-8").read().splitlines(); i = 0; n = len(L); h1 = False
        while i < n:
            s = L[i].rstrip()
            if not s.strip(): i += 1; continue
            if s.strip().startswith("```"):
                i += 1
                while i < n and not L[i].strip().startswith("```"):
                    p = doc.add_paragraph(); p.paragraph_format.space_after = Pt(0); font(p.add_run(L[i] or " "), 8.5, mono=True); i += 1
                i += 1; continue
            if s.strip().startswith("|") and i + 1 < n and re.match(r"^\s*\|?\s*:?-{2,}", L[i + 1]):
                head = cells(s); i += 2; rows = []
                while i < n and L[i].strip().startswith("|"): rows.append(cells(L[i])); i += 1
                t = doc.add_table(rows=1 + len(rows), cols=len(head)); t.style = "Table Grid"; t.alignment = WD_TABLE_ALIGNMENT.CENTER
                for ci, h in enumerate(head):
                    c = t.rows[0].cells[ci]; c.text = ""; shade(c, "DCE6F1"); inline(c.paragraphs[0], h, 9, True)
                for ri, r in enumerate(rows, 1):
                    for ci in range(len(head)):
                        c = t.rows[ri].cells[ci]; c.text = ""; inline(c.paragraphs[0], r[ci] if ci < len(r) else "", 9)
                doc.add_paragraph(); continue
            m = re.match(r"^(#{1,4})\s+(.*)$", s)
            if m:
                lv = len(m.group(1))
                if lv == 1 and h1: doc.add_page_break()
                if lv == 1: h1 = True
                h = doc.add_heading(level=lv); h.text = ""
                font(h.add_run(m.group(2).strip()), {1: 16, 2: 13, 3: 11.5, 4: 10.5}[lv], True, color=(0x1F, 0x3A, 0x5F)); i += 1; continue
            if re.match(r"^\s*---+\s*$", s): i += 1; continue
            if s.lstrip().startswith(">"):
                p = doc.add_paragraph(); p.paragraph_format.left_indent = Cm(.8); inline(p, s.lstrip()[1:].strip(), 9.5, color=(0x44, 0x44, 0x44)); i += 1; continue
            m = re.match(r"^(\s*)[-*]\s+(.*)$", s)
            if m:
                d = min(len(m.group(1)) // 2, 2); p = doc.add_paragraph(style="List Bullet" if d == 0 else f"List Bullet {d + 1}")
                inline(p, m.group(2)); i += 1; continue
            m = re.match(r"^(\s*)\d+[.)]\s+(.*)$", s)
            if m:
                p = doc.add_paragraph(style="List Number"); inline(p, m.group(2)); i += 1; continue
            buf = [s.strip()]; i += 1
            while i < n and L[i].strip() and not re.match(r"^(#{1,4}\s|\s*[-*]\s|\s*\d+[.)]\s|\||```|>|\s*---+\s*$)", L[i]):
                buf.append(L[i].strip()); i += 1
            p = doc.add_paragraph(); p.paragraph_format.space_after = Pt(6); inline(p, " ".join(buf))
    doc.save(out)
if __name__ == "__main__":
    c = json.load(io.open(sys.argv[1], encoding="utf-8"))
    build(c["md_paths"], c["out_path"], c["title"], c["subtitle"], c["meta_lines"]); print("saved:", c["out_path"])
