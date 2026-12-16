#!/usr/bin/env python3
"""운영 기획안 md(전용 마크업) → docx. 국민의힘 측 계획안 v9(12. 8.)의 모양을 흉내 낸다.
사용: python3 -I build_docx.py <원고.md> <출력.docx>
마크업: %TITLE/%SUBTITLE/%TAG/%SLOGAN, '# 절', '- (머리) 본문', '  - 하위', ':::box 제목 … :::',
'*! 가운데 주석', '%COLS a,b,c' + '| 표 |'('|# 진한 구분 행', '|## 옅은 구분 행'), '%PAGEBREAK', '%REF 제목'.
"""
import re
import sys

from docx import Document
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Mm, Pt, RGBColor

FONT = "맑은 고딕"
BLUE = RGBColor(0x2E, 0x54, 0xC9)
NAVY = RGBColor(0x1F, 0x38, 0x64)
GREY = RGBColor(0x59, 0x59, 0x59)
BODY_PT = 11
TABLE_PT = 9.5


def set_font(run, size=None, bold=None, color=None, underline=None, italic=None):
    run.font.name = FONT
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.insert(0, rfonts)
    for k in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
        rfonts.set(qn(k), FONT)
    if size:
        run.font.size = Pt(size)
    if bold is not None:
        run.font.bold = bold
    if color is not None:
        run.font.color.rgb = color
    if underline is not None:
        run.font.underline = underline
    if italic is not None:
        run.font.italic = italic


def para_fmt(p, before=0, after=0, line=1.38, align=None, left=None, hanging=None):
    pf = p.paragraph_format
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    pf.line_spacing_rule = WD_LINE_SPACING.MULTIPLE
    pf.line_spacing = line
    if align is not None:
        p.alignment = align
    if left is not None:
        pf.left_indent = Cm(left)
    if hanging is not None:
        pf.first_line_indent = Cm(-hanging)
    # 한글 단어 단위 줄바꿈(어절 끊김 방지)
    ppr = p._p.get_or_add_pPr()
    for tag in ("w:wordWrap", "w:autoSpaceDE", "w:autoSpaceDN"):
        if ppr.find(qn(tag)) is None:
            e = OxmlElement(tag)
            e.set(qn("w:val"), "0")
            ppr.append(e)


def add_inline(p, text, size, bold=False, color=None):
    """**굵게**와 <br>을 처리해 run을 붙인다."""
    parts = re.split(r"(<br>|\*\*.+?\*\*)", text)
    for part in parts:
        if not part:
            continue
        if part == "<br>":
            r = p.add_run()
            r.add_break(WD_BREAK.LINE)
            continue
        if part.startswith("**") and part.endswith("**"):
            r = p.add_run(part[2:-2])
            set_font(r, size, True, color)
        else:
            r = p.add_run(part)
            set_font(r, size, bold, color)


def border(el_pr, tag, sides, val="single", sz=4, color="000000"):
    b = el_pr.find(qn(tag))
    if b is None:
        b = OxmlElement(tag)
        el_pr.append(b)
    for side in sides:
        e = OxmlElement(f"w:{side}")
        e.set(qn("w:val"), val)
        e.set(qn("w:sz"), str(sz))
        e.set(qn("w:space"), "1")
        e.set(qn("w:color"), color)
        b.append(e)


def shade(cell, fill):
    tcpr = cell._tc.get_or_add_tcPr()
    s = OxmlElement("w:shd")
    s.set(qn("w:val"), "clear")
    s.set(qn("w:color"), "auto")
    s.set(qn("w:fill"), fill)
    tcpr.append(s)


def cell_borders(cell, **sides):
    tcpr = cell._tc.get_or_add_tcPr()
    tb = OxmlElement("w:tcBorders")
    for side, (val, sz, color) in sides.items():
        e = OxmlElement(f"w:{side}")
        e.set(qn("w:val"), val)
        e.set(qn("w:sz"), str(sz))
        e.set(qn("w:space"), "0")
        e.set(qn("w:color"), color)
        tb.append(e)
    tcpr.append(tb)


def cell_margins(table, top=60, bottom=60, left=90, right=90):
    tblpr = table._tbl.tblPr
    m = OxmlElement("w:tblCellMar")
    for side, v in (("top", top), ("left", left), ("bottom", bottom), ("right", right)):
        e = OxmlElement(f"w:{side}")
        e.set(qn("w:w"), str(v))
        e.set(qn("w:type"), "dxa")
        m.append(e)
    tblpr.append(m)


def table_width(table, widths_cm):
    table.autofit = False
    tblpr = table._tbl.tblPr
    lay = OxmlElement("w:tblLayout")
    lay.set(qn("w:type"), "fixed")
    tblpr.append(lay)
    for row in table.rows:
        for i, w in enumerate(widths_cm):
            if i < len(row.cells):
                row.cells[i].width = Cm(w)
    grid = table._tbl.tblGrid
    for i, gc in enumerate(grid.findall(qn("w:gridCol"))):
        gc.set(qn("w:w"), str(int(widths_cm[i] / 2.54 * 1440)))


def repeat_header(row):
    trpr = row._tr.get_or_add_trPr()
    e = OxmlElement("w:tblHeader")
    e.set(qn("w:val"), "true")
    trpr.append(e)


def cant_split(row):
    trpr = row._tr.get_or_add_trPr()
    e = OxmlElement("w:cantSplit")
    e.set(qn("w:val"), "true")
    trpr.append(e)


class Builder:
    def __init__(self):
        self.doc = Document()
        sec = self.doc.sections[0]
        sec.page_width, sec.page_height = Mm(210), Mm(297)
        sec.left_margin = sec.right_margin = Mm(20)
        sec.top_margin, sec.bottom_margin = Mm(18), Mm(16)
        sec.footer_distance = Mm(8)
        self.text_w = 17.0  # cm
        st = self.doc.styles["Normal"]
        st.font.name = FONT
        st.font.size = Pt(BODY_PT)
        st.element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
        # 기본값: 한국어, 한글·숫자 사이 자동 간격 끔
        dd = self.doc.styles.element.find(qn("w:docDefaults"))
        lang = dd.find(".//" + qn("w:lang"))
        if lang is not None:
            lang.set(qn("w:eastAsia"), "ko-KR")
            lang.set(qn("w:val"), "ko-KR")
        ppr = dd.find(".//" + qn("w:pPrDefault")).find(qn("w:pPr"))
        for tag in ("w:autoSpaceDE", "w:autoSpaceDN"):
            e = OxmlElement(tag)
            e.set(qn("w:val"), "0")
            ppr.insert(0, e)
        self.meta = {}
        self.cols = None
        self._footer()
        # 기본 빈 문단 제거
        body = self.doc.element.body
        for p in list(body.findall(qn("w:p"))):
            body.remove(p)

    def _footer(self):
        p = self.doc.sections[0].footer.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run("- ")
        set_font(r, 9.5, color=GREY)
        r = p.add_run()
        set_font(r, 9.5, color=GREY)
        for tag, txt in (("begin", None), (None, " PAGE "), ("end", None)):
            if tag:
                f = OxmlElement("w:fldChar")
                f.set(qn("w:fldCharType"), tag)
                r._element.append(f)
            else:
                t = OxmlElement("w:instrText")
                t.set(qn("xml:space"), "preserve")
                t.text = txt
                r._element.append(t)
        r = p.add_run(" -")
        set_font(r, 9.5, color=GREY)

    # ---- 블록 ----
    def title_block(self):
        m = self.meta
        p = self.doc.add_paragraph()
        para_fmt(p, before=0, after=0, line=1.25, align=WD_ALIGN_PARAGRAPH.CENTER)
        border(p._p.get_or_add_pPr(), "w:pBdr", ["top"], sz=24, color="3B5FC0")
        p.paragraph_format.space_before = Pt(2)
        add_inline(p, m.get("TITLE", ""), 18, bold=True)
        if m.get("SUBTITLE"):
            p2 = self.doc.add_paragraph()
            para_fmt(p2, before=2, after=0, line=1.25, align=WD_ALIGN_PARAGRAPH.CENTER)
            border(p2._p.get_or_add_pPr(), "w:pBdr", ["bottom"], sz=24, color="3B5FC0")
            add_inline(p2, m["SUBTITLE"], 18, bold=True, color=BLUE)
        if m.get("SLOGAN"):
            p3 = self.doc.add_paragraph()
            para_fmt(p3, before=8, after=0, line=1.3, align=WD_ALIGN_PARAGRAPH.CENTER)
            add_inline(p3, f"“{m['SLOGAN']}”", 11, color=GREY)
        if m.get("TAG"):
            p4 = self.doc.add_paragraph()
            para_fmt(p4, before=2, after=4, line=1.3, align=WD_ALIGN_PARAGRAPH.RIGHT)
            add_inline(p4, m["TAG"], 9.5, color=GREY)

    def heading(self, text):
        p = self.doc.add_paragraph()
        para_fmt(p, before=14, after=4, line=1.3)
        p.paragraph_format.keep_with_next = True
        add_inline(p, text, 13.5, bold=True)

    def bullet(self, text, level):
        p = self.doc.add_paragraph()
        if level == 1:
            para_fmt(p, before=3, after=1, left=0.75, hanging=0.6)
            r = p.add_run()
            sym = OxmlElement("w:sym")
            sym.set(qn("w:font"), "Wingdings")
            sym.set(qn("w:char"), "F06D")
            r._element.append(sym)
            r.font.size = Pt(BODY_PT)
            sp = p.add_run("\t")
            set_font(sp, BODY_PT)
            tabs = p.paragraph_format.tab_stops
            tabs.add_tab_stop(Cm(0.75))
            m = re.match(r"^\(([^)]{1,14})\)\s*(.*)$", text)
            if m:
                rh = p.add_run(f"({m.group(1)})")
                set_font(rh, BODY_PT, True, BLUE)
                add_inline(p, " " + m.group(2), BODY_PT)
            else:
                add_inline(p, text, BODY_PT)
        else:
            para_fmt(p, before=0, after=1, left=1.25, hanging=0.4, line=1.4)
            add_inline(p, "- " + text, BODY_PT - 0.5)

    def plain(self, text):
        p = self.doc.add_paragraph()
        para_fmt(p, before=2, after=2)
        add_inline(p, text, BODY_PT)

    def note(self, text):
        p = self.doc.add_paragraph()
        para_fmt(p, before=8, after=4, align=WD_ALIGN_PARAGRAPH.CENTER)
        r = p.add_run("* " + text)
        set_font(r, 10.5, True, underline=True)

    def box(self, title, lines):
        t = self.doc.add_table(rows=1, cols=1)
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        table_width(t, [self.text_w])
        cell_margins(t, 80, 80, 160, 160)
        c = t.rows[0].cells[0]
        cell_borders(c, top=("dotted", 6, "7F7F7F"), bottom=("dotted", 6, "7F7F7F"),
                     left=("dotted", 6, "7F7F7F"), right=("dotted", 6, "7F7F7F"))
        p = c.paragraphs[0]
        para_fmt(p, before=0, after=3, line=1.3, align=WD_ALIGN_PARAGRAPH.CENTER)
        r = p.add_run(f" {title} ")
        set_font(r, 10.5, True)
        rpr = r._element.get_or_add_rPr()
        hl = OxmlElement("w:shd")
        hl.set(qn("w:val"), "clear")
        hl.set(qn("w:color"), "auto")
        hl.set(qn("w:fill"), "FFF2B3")
        rpr.append(hl)
        for ln in lines:
            p = c.add_paragraph()
            if ln.startswith(" - ") or ln.startswith("- "):
                para_fmt(p, line=1.3, left=0.5)
                add_inline(p, "– " + ln.strip()[2:], 10)
            else:
                para_fmt(p, before=2, line=1.3)
                add_inline(p, ln.strip(), 10.5, bold=True)
        self.doc.add_paragraph().paragraph_format.space_after = Pt(0)

    def ref(self, title):
        t = self.doc.add_table(rows=1, cols=3)
        table_width(t, [2.6, 0.4, self.text_w - 3.0])
        cell_margins(t, 50, 50, 100, 100)
        bd = ("single", 12, "000000")
        no = ("nil", 0, "auto")
        a, gap, b = t.rows[0].cells
        cell_borders(a, top=bd, bottom=bd, left=bd, right=bd)
        cell_borders(gap, top=no, bottom=no, left=bd, right=bd)
        cell_borders(b, top=bd, bottom=bd, left=bd, right=bd)
        for c, txt, col in ((a, "참 고", NAVY), (b, title, None)):
            p = c.paragraphs[0]
            para_fmt(p, line=1.2, align=WD_ALIGN_PARAGRAPH.CENTER)
            r = p.add_run(txt)
            set_font(r, 13, True, col)
            c.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        p = self.doc.add_paragraph()
        para_fmt(p, after=2)

    def table(self, rows):
        header = rows[0]
        ncol = len(header)
        ratios = self.cols or [100 / ncol] * ncol
        widths = [self.text_w * r / sum(ratios) for r in ratios]
        schedule = header[0].strip() == "시간"
        t = self.doc.add_table(rows=0, cols=ncol)
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        cell_margins(t)
        line = ("single", 4, "BFBFBF")
        thick = ("single", 14, "000000")
        for ri, cells in enumerate(rows):
            row = t.add_row()
            cant_split(row)
            first = cells[0]
            if first.startswith("#"):
                lvl = 1 if not first.startswith("##") else 2
                txt = first.lstrip("#").strip()
                merged = row.cells[0].merge(row.cells[-1])
                shade(merged, "1F3864" if lvl == 1 else "DCE4F5")
                cell_borders(merged, top=line, bottom=line, left=("nil", 0, "auto"), right=("nil", 0, "auto"))
                p = merged.paragraphs[0]
                para_fmt(p, line=1.25, align=WD_ALIGN_PARAGRAPH.LEFT, left=0.1)
                add_inline(p, txt, TABLE_PT + 0.5, bold=True,
                           color=RGBColor(0xFF, 0xFF, 0xFF) if lvl == 1 else NAVY)
                merged.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
                continue
            for ci in range(ncol):
                c = row.cells[ci]
                txt = cells[ci] if ci < len(cells) else ""
                p = c.paragraphs[0]
                if ri == 0:
                    shade(c, "C9D3F0")
                    cell_borders(c, top=("single", 6, "7F7F7F"), bottom=thick,
                                 left=line, right=line)
                    para_fmt(p, line=1.25, align=WD_ALIGN_PARAGRAPH.CENTER)
                    add_inline(p, txt, TABLE_PT + 0.5, bold=True)
                else:
                    cell_borders(c, top=line, bottom=line, left=line, right=line)
                    center = schedule or ci == 0 or (ci == ncol - 1 and len(txt) <= 14)
                    para_fmt(p, line=1.3, align=WD_ALIGN_PARAGRAPH.CENTER if center else WD_ALIGN_PARAGRAPH.LEFT)
                    add_inline(p, txt, TABLE_PT, bold=False)
                c.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            if ri == 0:
                repeat_header(row)
        # 표 바닥 굵은 선
        last = t.rows[-1]
        for c in last.cells:
            tcpr = c._tc.get_or_add_tcPr()
            tb = tcpr.find(qn("w:tcBorders"))
            if tb is not None:
                for e in tb.findall(qn("w:bottom")):
                    tb.remove(e)
                b = OxmlElement("w:bottom")
                b.set(qn("w:val"), "single")
                b.set(qn("w:sz"), "14")
                b.set(qn("w:space"), "0")
                b.set(qn("w:color"), "000000")
                tb.append(b)
        table_width(t, widths)
        self.cols = None
        p = self.doc.add_paragraph()
        para_fmt(p, after=2, line=1.0)

    def pagebreak(self):
        p = self.doc.add_paragraph()
        para_fmt(p, line=1.0)
        p.add_run().add_break(WD_BREAK.PAGE)


ORDER = {
    "pPr": "pStyle keepNext keepLines pageBreakBefore framePr widowControl numPr suppressLineNumbers pBdr shd tabs "
           "suppressAutoHyphens kinsoku wordWrap overflowPunct topLinePunct autoSpaceDE autoSpaceDN bidi "
           "adjustRightInd snapToGrid spacing ind contextualSpacing mirrorIndents suppressOverlap jc textDirection "
           "textAlignment textboxTightWrap outlineLvl divId cnfStyle rPr sectPr pPrChange",
    "tcPr": "cnfStyle tcW gridSpan hMerge vMerge tcBorders shd noWrap tcMar textDirection tcFitText vAlign hideMark",
    "tblPr": "tblStyle tblpPr tblOverlap bidiVisual tblStyleRowBandSize tblStyleColBandSize tblW jc tblCellSpacing "
             "tblInd tblBorders shd tblLayout tblCellMar tblLook tblCaption tblDescription",
    "trPr": "cnfStyle divId gridBefore gridAfter wBefore wAfter cantSplit trHeight tblHeader tblCellSpacing jc hidden",
    "rPr": "rStyle rFonts b bCs i iCs caps smallCaps strike dstrike outline shadow emboss imprint noProof snapToGrid "
           "vanish webHidden color spacing w kern position sz szCs highlight u effect bdr shd fitText vertAlign rtl "
           "cs em lang eastAsianLayout specVanish oMath",
}


def fix_order(root):
    """Word가 손상 파일로 보지 않도록 속성 요소의 자식 순서를 스키마 순서로 맞춘다."""
    W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
    for name, seq in ORDER.items():
        rank = {f"{W}{t}": i for i, t in enumerate(seq.split())}
        for el in root.iter(f"{W}{name}"):
            kids = list(el)
            if not kids:
                continue
            kids_sorted = sorted(kids, key=lambda k: rank.get(k.tag, 999))
            if kids_sorted != kids:
                for k in kids:
                    el.remove(k)
                for k in kids_sorted:
                    el.append(k)


def split_row(line):
    s = line.strip()
    if s.startswith("|#"):
        return [s[1:].rstrip("|").strip()]
    s = s.strip("|")
    return [c.strip() for c in s.split("|")]


def build(src, out):
    b = Builder()
    lines = open(src, encoding="utf-8").read().splitlines()
    i = 0
    titled = False
    while i < len(lines):
        ln = lines[i]
        s = ln.strip()
        if not s:
            i += 1
            continue
        m = re.match(r"^%(TITLE|SUBTITLE|TAG|SLOGAN)\s+(.*)$", s)
        if m:
            b.meta[m.group(1)] = m.group(2)
            i += 1
            continue
        if not titled:
            b.title_block()
            titled = True
        if s.startswith("%COLS"):
            b.cols = [float(x) for x in s.split()[1].split(",")]
        elif s == "%PAGEBREAK":
            b.pagebreak()
        elif s.startswith("%REF"):
            b.ref(s[4:].strip())
        elif s.startswith(":::box"):
            title = s[6:].strip()
            body = []
            i += 1
            while i < len(lines) and lines[i].strip() != ":::":
                if lines[i].strip():
                    body.append(lines[i])
                i += 1
            b.box(title, body)
        elif s.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                r = lines[i].strip()
                if not re.match(r"^\|[\s:\-|]+\|$", r):  # 구분선 행 무시
                    rows.append(split_row(r))
                i += 1
            b.table(rows)
            continue
        elif s.startswith("# "):
            b.heading(s[2:].strip())
        elif s.startswith("*! "):
            b.note(s[3:].strip())
        elif ln.startswith("  - ") or ln.startswith("    - "):
            b.bullet(s[2:].strip(), 2)
        elif s.startswith("- "):
            b.bullet(s[2:].strip(), 1)
        else:
            b.plain(s)
        i += 1
    if not titled:
        b.title_block()
    fix_order(b.doc.element)
    for sec in b.doc.sections:
        fix_order(sec.footer._element)
    b.doc.save(out)


if __name__ == "__main__":
    build(sys.argv[1], sys.argv[2])
