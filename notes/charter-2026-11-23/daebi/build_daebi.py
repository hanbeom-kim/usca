# 신구조문 대비표 생성기: 현행 강령·규약(2020) → 정관 전부개정안(통합안 v2)
# 사용: python3 -I build_daebi.py <저장소 루트> <출력 폴더>
# 입력: 현행 원문, 통합안 v2, mapping.csv(현행→개정안 대응), reasons.csv(조별 개정 이유, 없으면 빈칸)
# 출력: 대비표 md(블록형), 대비표 html(아티팩트용 본문 조각 아님: 완성 페이지), docx용 html(3열 표)
import csv, html, io, os, re, sys

ROOT = sys.argv[1]; OUT = sys.argv[2]
CUR = os.path.join(ROOT, 'docs/charter/2026-10-26_개정안원문/00_현행_강령규약.md')
NEW = os.path.join(ROOT, 'docs/charter/2026-11-23_정관전부개정안_통합안_v2.md')
HERE = os.path.dirname(os.path.abspath(__file__))
MAPF = os.path.join(HERE, 'mapping.csv'); REAF = os.path.join(HERE, 'reasons.csv')

# ---------- 현행 ----------
cur_lines = io.open(CUR, encoding='utf-8').read().split('\n')
cur = {}   # key -> (title, [lines])
order_cur = []
def add_cur(key, title, body):
    body = [l.rstrip() for l in body]
    while body and not body[0].strip(): body.pop(0)
    while body and not body[-1].strip(): body.pop()
    out = []
    for l in body:
        if l.strip() == '' and out and out[-1] == '': continue
        out.append(l.strip() if l.strip() else '')
    cur[key] = (title, out); order_cur.append(key)

i0 = next(i for i, l in enumerate(cur_lines) if l.strip() == '강  령')
i1 = next(i for i, l in enumerate(cur_lines) if i > i0 and l.strip() == '규 약') - 1
add_cur('강령', '강령', [l for l in cur_lines[i0 + 1:i1] if l.strip() != '전국대학총학생회협의회'])
j0 = next(i for i, l in enumerate(cur_lines) if l.strip() == '[전문]')
j1 = next(i for i, l in enumerate(cur_lines) if i > j0 and re.match(r'^제 1 장', l.strip()))
add_cur('전문', '전문', cur_lines[j0 + 1:j1])
HEAD = re.compile(r'^제 (\d+) 조\s*(?:\(([^)]*)\))?\s*(.*)$')
STOP = re.compile(r'^(제 \d+ 장|제 \d+ 절|부칙\s*$)')
in_buchik = False; key = None; title = None; body = []
def flush():
    if key: add_cur(key, title, body)
for idx in range(j1, len(cur_lines)):
    s = cur_lines[idx].strip()
    if s == '부칙':
        flush(); key = None; in_buchik = True; continue
    m = HEAD.match(s)
    if m:
        flush()
        n = m.group(1); key = ('부칙 제%s조' if in_buchik else '제%s조') % n
        title = m.group(2) or ''; body = [m.group(3)] if m.group(3) else []
        continue
    if STOP.match(s):
        flush(); key = None
        if s.startswith('제 5 장 선거'):
            key = '제5장 선거'; title = '제5장 선거(조 번호 없음)'; body = []
        continue
    if key: body.append(cur_lines[idx])
flush()

# ---------- 개정안 v2 ----------
new_text = io.open(NEW, encoding='utf-8').read()
new_lines = new_text.split('\n')
new = []   # dict(key, title, chapter, lines, kind)
chapter = None; part = 'main'; cur_item = None
for l in new_lines:
    if l.startswith('## '):
        h = l[3:].strip()
        if cur_item: new.append(cur_item); cur_item = None
        if h.startswith('부록'): part = 'end'; continue
        if h == '전문':
            chapter = '전문'; cur_item = dict(key='전문', title='전문', chapter='전문', lines=[], kind='전문'); continue
        if h == '부칙': part = 'buchik'; chapter = '부칙'; continue
        if h.startswith('별표'):
            part = 'byeol'; chapter = '별표'
            m = re.match(r'별표 (\d+)\s*(.*)', h)
            cur_item = dict(key='별표 ' + m.group(1), title=h, chapter='별표', lines=[], kind='별표'); continue
        chapter = h; continue
    if part == 'end': continue
    m = re.match(r'^### (제\d+조(?:의\d+)?)\(([^)]*)\)\s*$', l)
    if m:
        if cur_item: new.append(cur_item)
        k = ('부칙 ' if part == 'buchik' else '') + m.group(1)
        cur_item = dict(key=k, title=m.group(2), chapter=chapter, lines=[], kind='부칙' if part == 'buchik' else '본칙'); continue
    if cur_item is None: continue
    if l.startswith('>'): continue          # [주]·[선택]·작성 안내는 정관 본문이 아니다
    cur_item['lines'].append(l.rstrip())
if cur_item: new.append(cur_item)
for it in new:
    ls = it['lines']
    while ls and not ls[0].strip(): ls.pop(0)
    while ls and not ls[-1].strip(): ls.pop()
    it['lines'] = [x for k2, x in enumerate(ls) if not (x == '' and k2 > 0 and ls[k2 - 1] == '')]
newkeys = [it['key'] for it in new]

# ---------- 대응·이유 ----------
mp = {}
for r in csv.DictReader(io.open(MAPF, encoding='utf-8')):
    full = [x for x in r['현행_전문'].split(';') if x]
    part_ = [x for x in r['현행_일부'].split(';') if x]
    mp[r['개정안']] = (full, part_, r['처리'])
reasons = {}
if os.path.exists(REAF):
    for r in csv.DictReader(io.open(REAF, encoding='utf-8')):
        reasons[r['개정안'].strip()] = r['이유'].strip()

# 점검: 대응표의 개정안 조가 모두 있고, 현행 조는 전문으로 정확히 한 번씩 실린다
missing_new = [k for k in mp if k not in newkeys]
seen = {}
for k, (full, part_, _) in mp.items():
    for c in full: seen[c] = seen.get(c, 0) + 1
    for c in full + part_:
        assert c in cur, ('현행에 없는 키', k, c)
not_once = [c for c in order_cur if seen.get(c, 0) != 1]
assert not missing_new, ('개정안에 없는 조', missing_new)
assert not not_once, ('현행 조가 전문으로 한 번씩 실리지 않음', not_once, [(c, seen.get(c)) for c in not_once])
where_full = {c: k for k, (full, _, _) in mp.items() for c in full}

def cur_label(c):
    t, _ = cur[c]
    if c in ('강령', '전문', '제5장 선거'): return '현행 ' + c
    return '현행 %s(%s)' % (c, t) if t else '현행 ' + c

def row_meta(it):
    full, part_, proc = mp.get(it['key'], ([], [], '신설'))
    return full, part_, proc

stats = dict(본칙=sum(1 for x in new if x['kind'] == '본칙'), 가지=sum(1 for x in new if x['kind'] == '본칙' and '의' in x['key']),
             부칙=sum(1 for x in new if x['kind'] == '부칙'), 별표=sum(1 for x in new if x['kind'] == '별표'))
procs = {}
for it in new:
    procs[row_meta(it)[2]] = procs.get(row_meta(it)[2], 0) + 1

# ---------- md ----------
def head_new(it):
    if it['kind'] in ('전문', '별표'): return it['title']
    return '%s(%s)' % (it['key'], it['title'])
md = []
md.append('출처: 현행 `docs/charter/2026-10-26_개정안원문/00_현행_강령규약.md`(2020. 4. 30. 제정, 3차 수정안) · 개정안 `docs/charter/2026-11-23_정관전부개정안_통합안_v2.md`(정리 사항 30건 반영본) · 대응 `notes/charter-2026-11-23/daebi/mapping.csv` · 이유 `reasons.csv`')
md.append('처리: `notes/charter-2026-11-23/daebi/build_daebi.py`가 두 원문의 문언을 그대로 가져와 조립했다(옮겨 적지 않음). 개정안의 [주]·[선택] 설명 블록은 정관 본문이 아니므로 뺐고, 본문 속 [확인]·[법률 검토] 표지는 남겼다')
md.append('상태: 초안(2026-11-23 v1). 집행부 결정·사실 확인·법률 검토 전이라 개정안 문언이 바뀔 수 있다. 확정 조문 0 개. 가지조문(제○조의2)은 확정 때 일련번호로 정리하며 그때 이 표도 다시 만든다')
md.append('\n---\n')
md.append('# 신구조문 대비표: 현행 강령·규약 → 정관 전부개정안\n')
md.append('## 읽는 법\n')
md.append('- 전부개정이라 **개정안 조 순서**로 놓았다. 각 조마다 현행 문언, 개정안 문언, 개정 이유를 차례로 싣는다.')
md.append('- 현행 조가 개정안의 한 조로 이어지면 그 조에 현행 전문을 싣는다. 현행 조의 **일부**만 옮겨 온 조에는 "현행 ○조 일부"라고만 적고, 전문은 그 현행 조가 실린 개정안 조에서 본다.')
md.append('- 현행에 없던 조는 현행 칸에 `<신설>`로 적는다. 현행 조 가운데 개정안으로 이어지지 않고 없어지는 조는 없다(내용 일부가 빠진 곳은 개정 이유에 적었다).')
md.append('- 현행 규약 49 조와 부칙 2 조(강령·전문과 조 번호 없는 제5장 선거 문단까지 54 단위) → 개정안 본칙 %d 조(그중 가지조문 %d 조), 부칙 %d 조, 별표 %d. 처리 구분: %s.' % (
    stats['본칙'], stats['가지'], stats['부칙'], stats['별표'], ', '.join('%s %d' % (k, v) for k, v in sorted(procs.items()))))
md.append('')
md.append('## 현행 조문 찾아보기\n')
for c in order_cur:
    k = where_full[c]
    parts_to = [kk for kk, (f, p, _) in mp.items() if c in p]
    extra = (' · 일부가 ' + ', '.join(parts_to) + '로') if parts_to else ''
    md.append('- %s → 개정안 %s%s' % (cur_label(c).replace('현행 ', ''), k, extra))
md.append('')
last_ch = None
for it in new:
    if it['chapter'] != last_ch:
        last_ch = it['chapter']
        md.append('## ' + (last_ch if last_ch not in ('전문',) else '전문') + '\n')
    full, part_, proc = row_meta(it)
    tag = proc + ((' · ' + ', '.join(cur_label(c) for c in full)) if full else '') + ((' · ' + ', '.join(c + ' 일부' for c in part_)) if part_ else '')
    md.append('### ' + head_new(it) + '\n')
    md.append('`' + tag + '`\n')
    md.append('**현행**\n')
    if full:
        for c in full:
            t, b = cur[c]
            md.append('> **' + cur_label(c).replace('현행 ', '') + '**  ')
            for x in b: md.append('> ' + x + ('  ' if x else ''))
            md.append('>')
        md[-1] = ''
    else:
        md.append('<신설>' + ((' (' + ', '.join(c + ' 일부 → 전문은 개정안 ' + where_full[c] for c in part_) + ')') if part_ else '') + '\n')
    md.append('**개정안**\n')
    for x in it['lines']: md.append(x + ('  ' if x and not x.startswith('|') else ''))
    md.append('')
    md.append('**개정 이유** ' + (reasons.get(it['key']) or '(작성 중)') + '\n')
io.open(os.path.join(OUT, 'daebi.md'), 'w', encoding='utf-8').write('\n'.join(md) + '\n')

# ---------- html 공통 ----------
def lines_html(lines):
    out = []; tbl = []
    def flush_tbl():
        if tbl:
            import subprocess
            h = subprocess.run(['pandoc', '-f', 'gfm', '-t', 'html'], input='\n'.join(tbl), capture_output=True, text=True).stdout
            out.append('<div class="tblwrap">' + h + '</div>'); tbl.clear()
    for x in lines:
        if x.startswith('|'): tbl.append(x); continue
        flush_tbl()
        if not x.strip(): continue
        s = html.escape(x.strip())
        cls = 'p'
        if re.match(r'^[①-⑳]', x.strip()): cls = 'hang'
        elif re.match(r'^\d+\.\s', x.strip()): cls = 'ho'
        elif re.match(r'^[가-하]\.\s', x.strip()): cls = 'mok'
        s = re.sub(r'\[(확인|법률 검토)(?::[^\]]*)?\]', lambda m: '<span class="flag">' + m.group(0) + '</span>', s)
        out.append('<p class="%s">%s</p>' % (cls, s))
    flush_tbl()
    return '\n'.join(out)
json_rows = []
for it in new:
    full, part_, proc = row_meta(it)
    cur_html = ''
    if full:
        for c in full:
            t, b = cur[c]
            cur_html += '<p class="art">%s</p>' % html.escape(cur_label(c).replace('현행 ', '')) + lines_html(b)
    else:
        cur_html = '<p class="new">&lt;신설&gt;</p>' + (''.join('<p class="refp">%s 일부를 옮겨 왔다(전문은 개정안 %s).</p>' % (html.escape(c), html.escape(where_full[c])) for c in part_))
    json_rows.append(dict(key=it['key'], head=head_new(it), chapter=it['chapter'], proc=proc,
                          src=', '.join(full) + ((' · ' if full and part_ else '') + ', '.join(c + ' 일부' for c in part_) if part_ else ''),
                          cur=cur_html, new=lines_html(it['lines']), why=reasons.get(it['key']) or '(작성 중)'))
import json
io.open(os.path.join(OUT, 'rows.json'), 'w', encoding='utf-8').write(json.dumps(dict(rows=json_rows, stats=stats, procs=procs,
    index=[dict(c=c, label=cur_label(c).replace('현행 ', ''), to=where_full[c], parts=[kk for kk, (f, p, _) in mp.items() if c in p]) for c in order_cur]), ensure_ascii=False))

# ---------- docx용 3열 표 html ----------
d = ['<html><head><meta charset="utf-8"><title>신구조문 대비표</title></head><body>',
     '<h1>신구조문 대비표: 현행 강령·규약 → 정관 전부개정안</h1>',
     '<p>2026-11-23 초안 v1. 개정안 문언은 통합안 v2 기준이며 집행부 결정·사실 확인·법률 검토 전이다. 확정 조문은 없다. 개정안 조 순서로 놓았고, 현행에 없던 조는 &lt;신설&gt;로 적었다.</p>']
last_ch = None
for r in json_rows:
    if r['chapter'] != last_ch:
        if last_ch is not None: d.append('</tbody></table>')
        last_ch = r['chapter']
        d.append('<h2>%s</h2><table><thead><tr><th>현행</th><th>개정안</th><th>개정 이유</th></tr></thead><tbody>' % html.escape(last_ch))
    d.append('<tr><td>%s</td><td><p><strong>%s</strong></p>%s</td><td>%s</td></tr>' % (r['cur'], html.escape(r['head']), r['new'], html.escape(r['why'])))
d.append('</tbody></table></body></html>')
io.open(os.path.join(OUT, 'daebi_docx.html'), 'w', encoding='utf-8').write('\n'.join(d))
print('현행 키', len(order_cur), '개정안 행', len(new), stats, procs, '이유', len(reasons))
