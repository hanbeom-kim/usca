#!/usr/bin/env python3
"""기획안 docx 빌더: 원본(재건 11-24 docx)의 문단·표 서식을 복제해 docx-md 원고로 새 docx를 만든다.

사용: python3 -I build_docx.py <원본.docx> <원고.md> <출력.docx> [--pages p1,p2,...]
원고 형식(docx-md):
  %TITLE 제목 / %SUBTITLE 부제 / %COVER ... %END (2열 표) / %TOC (H1으로 목차 자동)
  # H1  (새 쪽에서 시작)      ## H2      ### 굵은 소제목(사례 제목 등)
  일반 줄 = 본문 문단(**굵게** 가능)   ** 로 시작·끝나는 줄 = 굵은 문단
  - 글머리(•)   -- 하위 글머리(–)   1. 번호 항목(번호 그대로)   [] 체크 항목(□)
  > 출처 줄(9pt 회색)   !! 주석 제목(굵은 10pt, ※ 등)
  :::label [w1,w2]  | a | b |  ... :::   (첫 열 굵게, 머리 행 없음)
  :::header [w1,w2,..] | h1 | h2 | ... :::  (첫 행 회색 머리, 첫 열 굵게)
  셀 안 줄바꿈은 <br>, 링크는 [글](url)
"""
import copy, re, sys, zipfile
from lxml import etree

W = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
R = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'
PR = 'http://schemas.openxmlformats.org/package/2006/relationships'
def q(t): return '{%s}%s' % (W, t)
NS = {'w': W}

src, mdpath, out = sys.argv[1], sys.argv[2], sys.argv[3]
pages = None
if '--pages' in sys.argv:
    pages = sys.argv[sys.argv.index('--pages') + 1].split(',')

zin = zipfile.ZipFile(src)
doc = etree.fromstring(zin.read('word/document.xml'))
rels = etree.fromstring(zin.read('word/_rels/document.xml.rels'))
body = doc.find('w:body', NS)
E = list(body)
T = {  # 원본 요소 번호 → 틀
    'title': E[0], 'subtitle': E[1], 'cover': E[2], 'blank': E[3], 'blank2': E[4],
    'toctitle': E[5], 'tocitem': E[6], 'h1': E[18], 'para': E[19], 'gap': E[20],
    'h2': E[26], 'bullet': E[27], 'src': E[31], 'case': E[34], 'note': E[37],
    'check': E[38], 'boldpara': E[64], 'num': E[66], 'labeltbl': E[21], 'headtbl': E[78],
}
sect = E[-1]
AUMS = None
for r in T['para'].iter(q('r')):
    AUMS = copy.deepcopy(r.find('w:rPr', NS).find('w:rFonts', NS)); break

def strip_ids(el):
    for e in el.iter():
        for k in list(e.attrib):
            if k.endswith('paraId') or k.endswith('textId'):
                del e.attrib[k]
    for b in el.findall('.//w:bookmarkStart', NS) + el.findall('.//w:bookmarkEnd', NS):
        b.getparent().remove(b)
    return el

def clone(key):
    return strip_ids(copy.deepcopy(T[key]))

link_n = [0]
def add_link(url):
    link_n[0] += 1
    rid = 'rIdX%d' % link_n[0]
    el = etree.SubElement(rels, '{%s}Relationship' % PR)
    el.set('Id', rid); el.set('Type', R + '/hyperlink'); el.set('Target', url); el.set('TargetMode', 'External')
    return rid

def make_run(base_rpr, text, bold=False, link=None, color=None):
    r = etree.Element(q('r'))
    rpr = copy.deepcopy(base_rpr) if base_rpr is not None else etree.Element(q('rPr'))
    if rpr.find('w:rFonts', NS) is None and AUMS is not None:
        rpr.insert(0, copy.deepcopy(AUMS))
    for tag in ('b', 'bCs'):
        old = rpr.find('w:' + tag, NS)
        if bold and old is None:
            e = etree.Element(q(tag)); e.set(q('val'), '1'); rpr.insert(1, e)
        if not bold and old is not None:
            rpr.remove(old)
    if link:
        c = rpr.find('w:color', NS)
        if c is None:
            c = etree.SubElement(rpr, q('color'))
        c.set(q('val'), '1f4e79')
        u = etree.SubElement(rpr, q('u')); u.set(q('val'), 'single')
    r.append(rpr)
    t = etree.SubElement(r, q('t')); t.text = text
    t.set('{http://www.w3.org/XML/1998/namespace}space', 'preserve')
    if link:
        h = etree.Element(q('hyperlink')); h.set('{%s}id' % R, add_link(link)); h.append(r)
        return h
    return r

TOK = re.compile(r'(\*\*.+?\*\*|\[[^\]]+\]\([^)]+\))')
def inline_runs(text, base_rpr, force_bold=False):
    runs = []
    for part in TOK.split(text):
        if not part:
            continue
        if part.startswith('**') and part.endswith('**'):
            runs.append(make_run(base_rpr, part[2:-2], bold=True))
        elif part.startswith('[') and '](' in part:
            m = re.match(r'\[([^\]]+)\]\(([^)]+)\)', part)
            runs.append(make_run(base_rpr, m.group(1), bold=force_bold, link=m.group(2)))
        else:
            runs.append(make_run(base_rpr, part, bold=force_bold))
    return runs

def text_rpr(p):
    """문단 안 마지막 글자 run의 rPr(본문 서식)."""
    rs = [r for r in p.iter(q('r')) if r.find('w:t', NS) is not None]
    return copy.deepcopy(rs[-1].find('w:rPr', NS)) if rs else None

def keep_next(p):
    ppr = p.find('w:pPr', NS)
    kn = ppr.find('w:keepNext', NS)
    if kn is None:
        kn = etree.Element(q('keepNext')); ppr.insert(0, kn)
    kn.set(q('val'), '1')
    return p

def fill_para(key, text, force_bold=False):
    p = clone(key)
    if key in ('h1', 'h2', 'case', 'note'):
        keep_next(p)
    base = text_rpr(p)
    for r in list(p):
        if r.tag in (q('r'), q('hyperlink')):
            p.remove(r)
    for r in inline_runs(text, base, force_bold):
        p.append(r)
    return p

def marker_para(key, marker, text, level=0):
    """글머리·번호·체크: 원본처럼 [기호][TNR 7pt 공백][본문] 순서."""
    p = clone(key)
    rs = [r for r in p.findall('w:r', NS)]
    mrk, sp = rs[0], rs[1]
    base = text_rpr(p)
    if base is not None:
        for tag in ('b', 'bCs'):
            e = base.find('w:' + tag, NS)
            if e is not None: base.remove(e)
    for r in list(p):
        if r.tag in (q('r'), q('hyperlink')):
            p.remove(r)
    mrk.find('w:t', NS).text = marker
    p.append(mrk); p.append(sp)
    for r in inline_runs(text, base):
        p.append(r)
    if level:
        ind = p.find('w:pPr/w:ind', NS)
        ind.set(q('left'), str(int(ind.get(q('left'))) + 400))
    return p

def set_page_break(p):
    ppr = p.find('w:pPr', NS)
    e = etree.Element(q('pageBreakBefore')); e.set(q('val'), '1')
    ppr.insert(1, e)
    return p

def build_table(kind, rows, widths=None):
    tpl = T['labeltbl'] if kind == 'label' else T['headtbl']
    tbl = strip_ids(copy.deepcopy(tpl))
    trs = tbl.findall('w:tr', NS)
    tr_head = trs[0]
    tr_body = trs[1]
    for tr in trs:
        tbl.remove(tr)
    ncol = max(len(r) for r in rows)
    total = 9025.5
    if not widths:
        if kind == 'label' and ncol == 2:
            widths = [23.4, 76.6]
        else:
            lens = [max(len(re.sub(r'<br>|\*\*', '', r[i])) if i < len(r) else 0 for r in rows) for i in range(ncol)]
            lens = [min(max(l, 4), 40) for l in lens]
            s = sum(lens); widths = [l * 100.0 / s for l in lens]
    tw = [total * w / sum(widths) for w in widths]
    grid = tbl.find('w:tblGrid', NS)
    for g in list(grid):
        grid.remove(g)
    for w in tw:
        g = etree.SubElement(grid, q('gridCol')); g.set(q('w'), '%.1f' % w)
    def make_row(tpl_tr, cells, header):
        tr = copy.deepcopy(tpl_tr)
        tcs = tr.findall('w:tc', NS)
        tc_first, tc_other = tcs[0], tcs[-1]
        for tc in tcs:
            tr.remove(tc)
        for i in range(ncol):
            txt = cells[i] if i < len(cells) else ''
            tc = copy.deepcopy(tc_first if i == 0 else tc_other)
            tcpr = tc.find('w:tcPr', NS)
            tcw = tcpr.find('w:tcW', NS)
            if tcw is None:
                tcw = etree.Element(q('tcW')); tcpr.insert(0, tcw)
            tcw.set(q('w'), '%d' % tw[i]); tcw.set(q('type'), 'dxa')
            ps = tc.findall('w:p', NS)
            ptpl = ps[0]
            for p in ps:
                tc.remove(p)
            bold = header or (i == 0)
            for line in txt.split('<br>'):
                p = strip_ids(copy.deepcopy(ptpl))
                base = text_rpr(p)
                for r in list(p):
                    if r.tag in (q('r'), q('hyperlink')):
                        p.remove(r)
                for r in inline_runs(line.strip(), base, force_bold=bold):
                    p.append(r)
                tc.append(p)
            tr.append(tc)
        return tr
    for j, cells in enumerate(rows):
        header = (kind == 'header' and j == 0)
        tbl.append(make_row(tr_head if header else tr_body, cells, header))
    return tbl

# ---------- 원고 읽기 ----------
lines = open(mdpath, encoding='utf-8').read().split('\n')
out_els = []
h1s = []
i = 0
first_h1 = True
def cells_of(line):
    s = line.strip()
    if s.startswith('|'): s = s[1:]
    if s.endswith('|'): s = s[:-1]
    return [c.strip() for c in s.split('|')]

while i < len(lines):
    ln = lines[i].rstrip()
    s = ln.strip()
    i += 1
    if not s or s.startswith('<!--'):
        continue
    if s.startswith('%TITLE '):
        out_els.append(fill_para('title', s[7:]))
    elif s.startswith('%SUBTITLE '):
        out_els.append(fill_para('subtitle', s[10:]))
    elif s == '%COVER':
        rows = []
        while not lines[i].strip().startswith('%END'):
            if lines[i].strip().startswith('|'):
                rows.append(cells_of(lines[i]))
            i += 1
        i += 1
        tbl = build_table('label', rows, [28.6, 71.4])
        # 표지 표는 원본 폭(5985) 유지
        tpl = strip_ids(copy.deepcopy(T['cover']))
        tr_t = tpl.findall('w:tr', NS)[0]
        for tr in tpl.findall('w:tr', NS): tpl.remove(tr)
        for cells in rows:
            tr = copy.deepcopy(tr_t)
            tcs = tr.findall('w:tc', NS)
            for k, tc in enumerate(tcs):
                p = tc.find('w:p', NS)
                base = text_rpr(p)
                for r in list(p):
                    if r.tag in (q('r'), q('hyperlink')): p.remove(r)
                for r in inline_runs(cells[k] if k < len(cells) else '', base, force_bold=(k == 0)):
                    p.append(r)
            tpl.append(tr)
        out_els.append(tpl)
    elif s == '%TOC':
        out_els.append(('TOC',))
    elif s.startswith(':::label') or s.startswith(':::header'):
        kind = 'label' if s.startswith(':::label') else 'header'
        spec = s.split(None, 1)[1] if ' ' in s else ''
        widths = [float(x) for x in spec.split(',')] if spec else None
        rows = []
        while not lines[i].strip().startswith(':::'):
            if lines[i].strip().startswith('|') and not re.match(r'^\|[\s:\-|]+\|$', lines[i].strip()):
                rows.append(cells_of(lines[i]))
            i += 1
        i += 1
        out_els.append(build_table(kind, rows, widths))
        out_els.append(clone('gap'))
    elif s.startswith('# '):
        p = fill_para('h1', s[2:])
        set_page_break(p)
        h1s.append(s[2:])
        out_els.append(p)
    elif s.startswith('## '):
        out_els.append(fill_para('h2', s[3:]))
    elif s.startswith('### '):
        out_els.append(fill_para('case', s[4:], force_bold=True))
    elif s.startswith('!! '):
        out_els.append(fill_para('note', s[3:], force_bold=True))
    elif s.startswith('> '):
        out_els.append(fill_para('src', s[2:]))
    elif s.startswith('-- '):
        out_els.append(marker_para('bullet', '–', s[3:], level=1))
    elif s.startswith('- '):
        out_els.append(marker_para('bullet', '•', s[2:]))
    elif s.startswith('[] '):
        out_els.append(marker_para('check', '□', s[3:]))
    elif re.match(r'^[가나다라마바사아자차카타파하]\.\s', s):
        out_els.append(marker_para('num', s[:2], s[3:].strip(), level=1))
    elif re.match(r'^\d+\.\s', s):
        m = re.match(r'^(\d+\.)\s+(.*)$', s)
        out_els.append(marker_para('num', m.group(1), m.group(2)))
    elif s.startswith('**') and s.endswith('**') and s.count('**') == 2:
        out_els.append(fill_para('boldpara', s[2:-2], force_bold=True))
    else:
        out_els.append(fill_para('para', s))

# ---------- 목차 ----------
final = []
for el in out_els:
    if isinstance(el, tuple):
        tt = clone('toctitle'); set_page_break(tt); final.append(tt)
        for k, h in enumerate(h1s):
            p = clone('tocitem')
            ppr = p.find('w:pPr', NS)
            tabs = etree.Element(q('tabs')); tab = etree.SubElement(tabs, q('tab'))
            tab.set(q('val'), 'right'); tab.set(q('leader'), 'dot'); tab.set(q('pos'), '9020')
            ppr.insert(0, tabs)
            r0 = p.find('w:r', NS); base = r0.find('w:rPr', NS)
            for r in list(p):
                if r.tag == q('r'): p.remove(r)
            num = pages[k] if pages and k < len(pages) else ''
            r1 = make_run(base, h); p.append(r1)
            rt = etree.Element(q('r')); rt.append(copy.deepcopy(base)); etree.SubElement(rt, q('tab')); p.append(rt)
            p.append(make_run(base, num))
            final.append(p)
    else:
        final.append(el)

for e in list(body):
    body.remove(e)
for e in final:
    body.append(e)
body.append(sect)

zout = zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED)
for item in zin.infolist():
    if item.filename == 'word/document.xml':
        zout.writestr(item, etree.tostring(doc, xml_declaration=True, encoding='UTF-8', standalone=True))
    elif item.filename == 'word/_rels/document.xml.rels':
        zout.writestr(item, etree.tostring(rels, xml_declaration=True, encoding='UTF-8', standalone=True))
    else:
        zout.writestr(item, zin.read(item.filename))
zout.close()
print('ok', out, 'H1', len(h1s))
