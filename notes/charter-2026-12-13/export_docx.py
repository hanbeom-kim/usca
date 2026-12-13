# 세칙·규정 12 종(v2), 현행 강령·규약, 정관 통합안 v2를 docx로 내보낸다.
# 정관 최종 작업본·대비표 docx는 notes/charter-2026-12-03/export.py가 만든다(같은 서식).
# 사용: python3 -I export_docx.py <usca 루트> <출력 폴더> <날짜 YYYY-MM-DD> [<docs/charter 기준 md> <이름>]
#   md·이름을 주면 그 문서 하나만 만든다(예: 2026-12-13_정관통합안_v2_조문만.md 정관통합안_v2_조문만)
import html, io, os, re, subprocess, sys
import docx
from docx.shared import Pt, Cm
from docx.enum.section import WD_ORIENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

root, out, day = sys.argv[1:4]
C = os.path.join(root, 'docs/charter')
WORK = os.path.join(out, '_work'); os.makedirs(WORK, exist_ok=True)
R = '2026-11-23_하위규정_v2/'
DOCS = [(R + f + '.md', '세칙규정_' + n + '_v2') for f, n in [
    ('02_회의운영규정', '02_회의운영규정'), ('03_선거규정', '03_선거규정'), ('04_재정규정', '04_재정규정'),
    ('05_감사규정', '05_감사규정'), ('06_사무국규정', '06_사무국규정'), ('07_징계불신임절차규정', '07_징계불신임절차규정'),
    ('08_자문위원회규정', '08_자문위원회규정'), ('09_준회원규정', '09_준회원규정'), ('10_회원등록서식세칙', '10_회원등록서식세칙'),
    ('11_권역운영준칙', '11_권역운영준칙'), ('12_대외활동명의사용세칙', '12_대외활동명의사용세칙'),
    ('13_기록규정집세칙', '13_기록규정집세칙')]]
DOCS += [('2026-11-23_정관전부개정안_통합안_v2.md', '정관통합안_v2'),
         ('2026-10-26_개정안원문/00_현행_강령규약.md', '현행강령규약')]


def make_ref(path):  # export.py(2026-12-03)와 같은 세로 서식: 맑은 고딕, A4, 여백 2 cm
    base = os.path.join(WORK, 'pandoc_ref.docx')
    subprocess.run(['pandoc', '-o', base, '--print-default-data-file', 'reference.docx'], check=True)
    d = docx.Document(base)
    for st in d.styles:
        try:
            if st.type != 1: continue
        except Exception:
            continue
        rpr = st.element.get_or_add_rPr()
        rf = rpr.find(qn('w:rFonts'))
        if rf is None:
            rf = rpr.makeelement(qn('w:rFonts'), {}); rpr.append(rf)
        for k in ('w:ascii', 'w:hAnsi', 'w:eastAsia', 'w:cs'):
            rf.set(qn(k), '맑은 고딕')
        for k in ('w:asciiTheme', 'w:hAnsiTheme', 'w:eastAsiaTheme', 'w:cstheme'):
            if rf.get(qn(k)) is not None: del rf.attrib[qn(k)]
        if st.name in ('Normal', 'Body Text', 'First Paragraph', 'Compact'):
            st.font.size = Pt(10.5)
        if st.name.startswith('Heading'):
            st.font.color.rgb = None
    for name, size in (('Title', 18), ('Heading 1', 16), ('Heading 2', 13.5), ('Heading 3', 11.5)):
        try: d.styles[name].font.size = Pt(size)
        except KeyError: pass
    s = d.sections[0]
    s.orientation = WD_ORIENT.PORTRAIT; s.page_width, s.page_height = Cm(21.0), Cm(29.7)
    s.left_margin = s.right_margin = s.top_margin = s.bottom_margin = Cm(2.0)
    d.save(path)


def finish(path):  # 표 테두리·머리글 반복
    d = docx.Document(path)
    for tb in d.tables:
        tblPr = tb._tbl.tblPr
        b = tblPr.find(qn('w:tblBorders'))
        if b is None:
            b = OxmlElement('w:tblBorders'); tblPr.append(b)
        for side in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'):
            e = b.find(qn('w:' + side))
            if e is None:
                e = OxmlElement('w:' + side); b.append(e)
            e.set(qn('w:val'), 'single'); e.set(qn('w:sz'), '4'); e.set(qn('w:space'), '0'); e.set(qn('w:color'), '888888')
        if tb.rows:
            trPr = tb.rows[0]._tr.get_or_add_trPr()
            h = OxmlElement('w:tblHeader'); h.set(qn('w:val'), 'true'); trPr.append(h)
    d.save(path)


def prep(src):
    """항·호·목을 한 줄씩 문단으로, '1.' 자동 목록은 글자 그대로(export.py와 같은 처리). 코드 블록 안은 그대로."""
    lines, fence = [], False
    for l in src.split('\n'):
        s = l.rstrip()
        if s.lstrip().startswith('```'):
            fence = not fence; lines.append(s); continue
        if fence:
            lines.append(s); continue
        s2 = s.lstrip()
        if re.match(r'^\d+\.\s', s2): s2 = re.sub(r'^(\d+)\.', r'\1\\.', s2)
        if s2.startswith('- ') and s != s2: s2 = s2  # 들여쓴 글머리표도 문단으로
        if s2 and not s.startswith(('|', '#', '>')) and s != s2:
            s = s2
        elif s.startswith(('|', '#', '>')) or not s2:
            pass
        else:
            s = s2
        lines.append(s)
        if s and not s.startswith(('|', '#', '>')):
            lines.append('')
    return re.sub(r'\n{3,}', '\n\n', '\n'.join(lines))


def prep_current(src):
    """현행 강령·규약: 제목 없는 원문을 장은 제목, 조는 굵게, 나머지는 한 줄 한 문단으로."""
    head, rest = src.split('\n---', 1)
    out = [head.strip(), '']
    for l in rest.split('\n'):
        s = re.sub(r'\s+', ' ', l).strip()
        if not s: continue
        if re.match(r'^(강 령|규 약|제 ?\d+ ?장.*|부 칙|부칙)$', s):
            out += ['## ' + s, '']
        elif re.match(r'^제 ?\d+ ?조 ?\(', s):
            out += ['**' + re.sub(r'^제 ?(\d+) ?조 ?', r'제\1조', s) + '**', '']
        else:
            out += [re.sub(r'^(\d+)\.', r'\1\\.', s).replace('*', '\\*'), '']
    return '\n'.join(out)


if len(sys.argv) > 5:
    DOCS = [(sys.argv[4], sys.argv[5])]
ref = os.path.join(WORK, 'ref_portrait.docx'); make_ref(ref)
for fn, name in DOCS:
    src = io.open(os.path.join(C, fn), encoding='utf-8').read()
    md = prep_current(src) if '현행' in name else prep(src)
    mp = os.path.join(WORK, name + '.md'); io.open(mp, 'w', encoding='utf-8').write(md)
    o = os.path.join(out, '%s_정관개정_%s.docx' % (day, name))
    subprocess.run(['pandoc', '-f', 'gfm', '-t', 'docx', mp, '--reference-doc', ref, '-o', o], check=True)
    finish(o)
    print(os.path.basename(o), os.path.getsize(o))
