# 마크다운(.md) → Word(.docx) 간단 변환기. 사용: python md2docx.py <md 파일...>  (같은 폴더에 같은 이름의 .docx)
import sys, io, re, pathlib
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn

def font(run, size=None, bold=None, color=None, mono=False):
    run.font.name = 'Consolas' if mono else '맑은 고딕'
    run._element.rPr.rFonts.set(qn('w:eastAsia'), 'Consolas' if mono else '맑은 고딕')
    if size: run.font.size = Pt(size)
    if bold is not None: run.bold = bold
    if color: run.font.color.rgb = RGBColor(*color)

def inline(par, text, size=10, color=None):
    # **굵게**, `코드` 만 처리
    pos = 0
    for m in re.finditer(r'\*\*(.+?)\*\*|`([^`]+)`', text):
        if m.start() > pos: font(par.add_run(text[pos:m.start()]), size, color=color)
        if m.group(1) is not None: font(par.add_run(m.group(1)), size, True, color=color)
        else: font(par.add_run(m.group(2)), size - 0.5, color=color, mono=True)
        pos = m.end()
    if pos < len(text): font(par.add_run(text[pos:]), size, color=color)

def cells(line): return [c.strip() for c in line.strip().strip('|').split('|')]

def convert(md):
    md = pathlib.Path(md); L = io.open(md, encoding='utf-8').read().split('\n')
    doc = Document()
    st = doc.styles['Normal']; st.font.name = '맑은 고딕'; st.element.rPr.rFonts.set(qn('w:eastAsia'), '맑은 고딕'); st.font.size = Pt(10)
    for s in doc.sections: s.left_margin = s.right_margin = Cm(2.2); s.top_margin = s.bottom_margin = Cm(2)
    i, n = 0, len(L)
    while i < n:
        s = L[i]
        if not s.strip(): i += 1; continue
        if s.strip().startswith('```'):
            i += 1
            while i < n and not L[i].strip().startswith('```'):
                p = doc.add_paragraph(); p.paragraph_format.space_after = Pt(0); font(p.add_run(L[i] or ' '), 8.5, mono=True); i += 1
            i += 1; continue
        if s.strip().startswith('|') and i + 1 < n and re.match(r'^\s*\|?\s*:?-{2,}', L[i + 1]):
            head = cells(s); i += 2; rows = []
            while i < n and L[i].strip().startswith('|'): rows.append(cells(L[i])); i += 1
            t = doc.add_table(rows=1 + len(rows), cols=len(head)); t.style = 'Table Grid'; t.alignment = WD_TABLE_ALIGNMENT.CENTER
            for ci, h in enumerate(head):
                c = t.rows[0].cells[ci]; c.text = ''; inline(c.paragraphs[0], '**' + h + '**', 9)
            for ri, r in enumerate(rows, 1):
                for ci in range(len(head)):
                    c = t.rows[ri].cells[ci]; c.text = ''; inline(c.paragraphs[0], r[ci] if ci < len(r) else '', 9)
            doc.add_paragraph(); continue
        m = re.match(r'^(#{1,4})\s+(.*)$', s)
        if m:
            lv = len(m.group(1)); h = doc.add_heading(level=lv); h.text = ''
            font(h.add_run(m.group(2).strip()), {1: 16, 2: 13, 3: 11.5, 4: 10.5}[lv], True, color=(0x1F, 0x3A, 0x5F)); i += 1; continue
        if re.match(r'^\s*---+\s*$', s): i += 1; continue
        if s.lstrip().startswith('>'):
            buf = []
            while i < n and L[i].lstrip().startswith('>'):
                buf.append(L[i].lstrip()[1:].strip()); i += 1
            for b in buf:
                if not b: continue
                p = doc.add_paragraph(); p.paragraph_format.left_indent = Cm(.8); p.paragraph_format.space_after = Pt(2)
                inline(p, re.sub(r'^[-*]\s+', '• ', b), 9, color=(0x44, 0x44, 0x44))
            continue
        # 글머리·번호 목록: Word 자동 번호를 쓰지 않고 글자 그대로 적는다(자동 번호는 문서 전체에서 이어져 호 번호가 어긋난다)
        m = re.match(r'^(\s*)[-*]\s+(.*)$', s)
        if m:
            d = min(len(m.group(1)) // 2, 2); p = doc.add_paragraph()
            p.paragraph_format.left_indent = Cm(0.6 + 0.6 * d); p.paragraph_format.first_line_indent = Cm(-0.4); p.paragraph_format.space_after = Pt(2)
            inline(p, '• ' + m.group(2)); i += 1; continue
        m = re.match(r'^(\s*)(\d+[.)])\s+(.*)$', s)
        if m:
            d = min(len(m.group(1)) // 2, 2); p = doc.add_paragraph()
            p.paragraph_format.left_indent = Cm(0.9 + 0.6 * d); p.paragraph_format.first_line_indent = Cm(-0.6); p.paragraph_format.space_after = Pt(2)
            inline(p, m.group(2) + ' ' + m.group(3)); i += 1; continue
        m = re.match(r'^(\s*)([가-하]\.)\s+(.*)$', s)
        if m:
            p = doc.add_paragraph(); p.paragraph_format.left_indent = Cm(1.5); p.paragraph_format.first_line_indent = Cm(-0.6); p.paragraph_format.space_after = Pt(2)
            inline(p, m.group(2) + ' ' + m.group(3)); i += 1; continue
        if re.match(r'^\*\*제\d+조', s):
            p = doc.add_paragraph(); p.paragraph_format.space_before = Pt(6); p.paragraph_format.space_after = Pt(3); inline(p, s.strip()); i += 1; continue
        if re.match(r'^[①-⑮]', s.strip()):
            p = doc.add_paragraph(); p.paragraph_format.left_indent = Cm(0.3); p.paragraph_format.space_after = Pt(3); inline(p, s.strip()); i += 1; continue
        buf = [s.strip()]; i += 1
        while i < n and L[i].strip() and not re.match(r'^(#{1,4}\s|\s*[-*]\s|\s*\d+[.)]\s|\s*[가-하]\.\s|\||```|>|\s*---+\s*$|\*\*제\d+조|[①-⑮])', L[i]):
            buf.append(L[i].strip()); i += 1
        p = doc.add_paragraph(); p.paragraph_format.space_after = Pt(6); inline(p, ' '.join(buf))
    out = md.with_suffix('.docx'); doc.save(out); print('saved:', out.name)

if __name__ == '__main__':
    for a in sys.argv[1:]: convert(a)
