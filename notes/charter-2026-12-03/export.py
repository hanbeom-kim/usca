# 정관 최종 작업본·신구조문 대비표를 docx·pdf로 내보낸다.
# 사용: python3 -I export.py <정관.md> <rows.json(대비표)> <글꼴 css> <출력 폴더> <날짜 접두 YYYY-MM-DD> <버전 vN>
# docx: pandoc + python-docx로 만든 서식 파일(맑은 고딕, 정관 세로·대비표 가로)
# pdf: html(Pretendard 서브셋 내장) → Playwright 인쇄(A4, 쪽 번호)
import html, io, json, os, re, subprocess, sys
md_p, rows_p, font_p, out, day, ver = sys.argv[1:7]
dver = sys.argv[7] if len(sys.argv) > 7 else ver   # 대비표 판 번호
os.makedirs(out, exist_ok=True)
WORK = os.path.join(out, '_work'); os.makedirs(WORK, exist_ok=True)

# ---------- 서식 파일 ----------
def make_ref(path, landscape):
    base = os.path.join(WORK, 'pandoc_ref.docx')
    subprocess.run(['pandoc', '-o', base, '--print-default-data-file', 'reference.docx'], check=True)
    import docx
    from docx.shared import Pt, Cm
    from docx.enum.section import WD_ORIENT
    from docx.oxml.ns import qn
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
            st.font.size = Pt(10 if landscape else 10.5)
        if st.name.startswith('Heading'):
            st.font.color.rgb = None
    for name, size in (('Title', 18), ('Heading 1', 16), ('Heading 2', 13.5), ('Heading 3', 11.5)):
        try: d.styles[name].font.size = Pt(size)
        except KeyError: pass
    s = d.sections[0]
    if landscape:
        s.orientation = WD_ORIENT.LANDSCAPE; s.page_width, s.page_height = Cm(29.7), Cm(21.0)
    else:
        s.orientation = WD_ORIENT.PORTRAIT; s.page_width, s.page_height = Cm(21.0), Cm(29.7)
    for side in ('left_margin', 'right_margin'): setattr(s, side, Cm(2.0 if not landscape else 1.6))
    s.top_margin = s.bottom_margin = Cm(2.0 if not landscape else 1.5)
    d.save(path)
ref_p = os.path.join(WORK, 'ref_portrait.docx'); ref_l = os.path.join(WORK, 'ref_landscape.docx')
make_ref(ref_p, False); make_ref(ref_l, True)

# ---------- 정관 md 전처리: 항·호·목을 문단으로, "1." 자동 목록 막기 ----------
src = io.open(md_p, encoding='utf-8').read()
src = src.split('\n## 작성자 메모')[0]   # 내부 메모는 배포본에서 뺀다
src = src.split('\n## 부록(정관 본문이 아님)')[0] + ('\n\n## 부록(정관 본문이 아님)' + src.split('\n## 부록(정관 본문이 아님)', 1)[1] if '## 부록(정관 본문이 아님)' in src else '')
lines = []
for l in src.split('\n'):
    s = l.rstrip()
    if re.match(r'^\d+\.\s', s): s = re.sub(r'^(\d+)\.', r'\1\\.', s)
    lines.append(s)
    if s and not s.startswith('|') and not s.startswith('#') and not s.startswith('>'):
        lines.append('')
md2 = re.sub(r'\n{3,}', '\n\n', '\n'.join(lines))
md2_p = os.path.join(WORK, 'jeonggwan_print.md'); io.open(md2_p, 'w', encoding='utf-8').write(md2)
title = '전국총학생회협의회 정관 전부개정안(최종 작업본)'
base = '%s_정관개정_정관최종작업본_%s' % (day, ver)
has_h1 = bool(re.search(r'^# ', md2, re.M))
subprocess.run(['pandoc', '-f', 'gfm', '-t', 'docx', md2_p, '--reference-doc', ref_p, '-o', os.path.join(out, base + '.docx')]
               + ([] if has_h1 else ['--metadata', 'title=' + title]), check=True)

# ---------- 공통 인쇄 css ----------
font_css = io.open(font_p, encoding='utf-8').read()
PRINT = font_css + r'''
@page{size:A4;margin:18mm 17mm 18mm 17mm}
html,body{margin:0;padding:0;background:#fff;color:#111}
body{font-family:"Pretendard","Apple SD Gothic Neo","Malgun Gothic","WenQuanYi Zen Hei",sans-serif;font-size:10.3pt;line-height:1.62;word-break:keep-all;overflow-wrap:anywhere}
h1{font-size:17pt;text-align:center;margin:0 0 6mm}
h2{font-size:13pt;margin:8mm 0 3mm;page-break-after:avoid;border-bottom:1px solid #999;padding-bottom:1mm}
h3{font-size:11pt;margin:5mm 0 1.5mm;page-break-after:avoid}
p{margin:0 0 1.2mm}
blockquote{margin:0 0 5mm;padding:2mm 4mm;border-left:2px solid #999;color:#444;font-size:9.3pt}
table{border-collapse:collapse;width:100%;font-size:9pt;margin:2mm 0 4mm}
th,td{border:1px solid #888;padding:1.4mm 2mm;vertical-align:top;text-align:left}
th{background:#eee}
code{font-size:.9em}
'''
def to_pdf(html_path, pdf_path, landscape, title_txt):
    js = os.path.join(WORK, 'pdf.js')
    io.open(js, 'w', encoding='utf-8').write(r'''
const { chromium } = require('playwright');
(async () => {
  const [,, inp, outp, land, ttl] = process.argv;
  const b = await chromium.launch(); const p = await b.newPage();
  await p.goto('file://' + inp); await p.waitForTimeout(500);
  await p.pdf({ path: outp, format: 'A4', landscape: land === '1', printBackground: true, displayHeaderFooter: true,
    headerTemplate: '<div style="font-size:7pt;width:100%;text-align:right;padding-right:12mm;color:#777">' + ttl + '</div>',
    footerTemplate: '<div style="font-size:8pt;width:100%;text-align:center;color:#555"><span class="pageNumber"></span> / <span class="totalPages"></span></div>',
    margin: { top: '16mm', bottom: '16mm', left: '14mm', right: '14mm' } });
  await b.close();
})();''')
    subprocess.run(['node', js, html_path, pdf_path, '1' if landscape else '0', title_txt], check=True)

h = subprocess.run(['pandoc', '-f', 'gfm', '-t', 'html', '--wrap=none', md2_p], capture_output=True, text=True, check=True).stdout
page = '<!doctype html><html><head><meta charset="utf-8"><title>%s</title><style>%s</style></head><body>%s%s</body></html>' % (title, PRINT, '' if has_h1 else '<h1>%s</h1>' % title, h)
hp = os.path.join(WORK, 'jeonggwan.html'); io.open(hp, 'w', encoding='utf-8').write(page)
to_pdf(hp, os.path.join(out, base + '.pdf'), False, title)

# ---------- 대비표 ----------
D = json.load(io.open(rows_p, encoding='utf-8'))
rows = D['rows']
t2 = '신구조문 대비표: 현행 강령·규약 → 정관 전부개정안(최종 작업본)'
intro = ('<p>%s 초안 %s. 개정안 문언은 정관 최종 작업본 %s 기준입니다. 집행부 결정·사실 확인·법률 검토 전이라 문언이 바뀔 수 있고, 확정된 조문은 없습니다. '
         '개정안 조 순서로 놓았고, 현행에 없던 조는 &lt;신설&gt;로 적었습니다. 현행 조의 일부만 옮겨 온 조에는 "일부"라고 적고 전문은 그 현행 조가 실린 행에 있습니다.</p>' % (day, dver, ver))
cols = '<colgroup><col style="width:38%"><col style="width:40%"><col style="width:22%"></colgroup>'
body = []; last = None
for r in rows:
    if r['chapter'] != last:
        if last is not None: body.append('</tbody></table>')
        last = r['chapter']
        body.append('<h2>%s</h2><table>%s<thead><tr><th>현행</th><th>개정안</th><th>개정 이유</th></tr></thead><tbody>' % (html.escape(last), cols))
    cur = r['cur'].replace('<p class="art">', '<p class="cart">')
    src = ('현행 ' + r['src']) if r['src'] else '현행에 없음'
    body.append('<tr><td>%s</td><td><p class="nh"><b>%s</b> <span class="tag">%s · %s</span></p>%s</td><td>%s</td></tr>'
                % (cur, html.escape(r['head']), html.escape(r['proc']), html.escape(src), r['new'], html.escape(r['why'])))
body.append('</tbody></table>')
PRINT2 = PRINT.replace('@page{size:A4;margin:18mm 17mm 18mm 17mm}', '@page{size:A4 landscape;margin:14mm 12mm}') + r'''
body{font-size:9.2pt;line-height:1.55}
table{table-layout:fixed;font-size:8.8pt} thead{display:table-header-group} tr{page-break-inside:auto}
td p{margin:0 0 .8mm} p.cart{font-weight:700;margin-top:1mm} p.nh{margin-bottom:1mm} .tag{font-weight:400;color:#555;font-size:8pt}
p.hang{padding-left:1em;text-indent:-1em} p.ho{padding-left:2.2em;text-indent:-1.2em} p.mok{padding-left:3.3em;text-indent:-1.2em}
p.new{color:#1f6b45;font-weight:700} p.refp{color:#555} .flag{background:#f6ead0}
'''
page2 = '<!doctype html><html><head><meta charset="utf-8"><title>%s</title><style>%s</style></head><body><h1>%s</h1>%s%s</body></html>' % (t2, PRINT2, t2, intro, ''.join(body))
hp2 = os.path.join(WORK, 'daebi_print.html'); io.open(hp2, 'w', encoding='utf-8').write(page2)
base2 = '%s_정관개정_신구조문대비표_%s' % (day, dver)
to_pdf(hp2, os.path.join(out, base2 + '.pdf'), True, '신구조문 대비표')
# docx: 같은 html을 pandoc으로(가로 서식)
subprocess.run(['pandoc', '-f', 'html', '-t', 'docx', hp2, '--reference-doc', ref_l, '-o', os.path.join(out, base2 + '.docx')], check=True)
for f in sorted(os.listdir(out)):
    if not f.startswith('_'): print(f, os.path.getsize(os.path.join(out, f)))

# ---------- docx 후처리: 표 테두리·머리글 반복 ----------
def finish_docx(path):
    import docx
    from docx.oxml.ns import qn
    from docx.oxml import OxmlElement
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
for f in (base + '.docx', base2 + '.docx'):
    finish_docx(os.path.join(out, f))
print('docx 표 테두리 처리 완료')
