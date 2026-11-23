# 개정안 원문 14종에서 [선택]·[확인]·[법률 검토] 표지의 위치(문서·조)와 문맥을 뽑는다.
import re, sys, os, csv
src = sys.argv[1]; out = sys.argv[2]
tags = {'선택': r'\[선택\]', '확인': r'\[확인\]', '법률검토': r'\[법률 검토\]'}
art_re = re.compile(r'^(?:### |\*\*)(제\d+조(?:의\d+)?\([^)]*\)|별표 \d[^\n*]*|별지 제\d+호[^\n*]*)')
sec_re = re.compile(r'^## (.+)')
rows = []
for fn in sorted(os.listdir(src)):
    if not fn.endswith('.md') or fn.startswith('00_'): continue
    doc = fn[:-3]; art = ''; sec = ''
    for ln, line in enumerate(open(os.path.join(src, fn), encoding='utf-8'), 1):
        m = sec_re.match(line)
        if m: sec = m.group(1).strip(); art = ''
        m = art_re.match(line)
        if m: art = m.group(1).strip('*').strip()
        for t, p in tags.items():
            for mm in re.finditer(p, line):
                s = max(0, mm.start() - 160); e = min(len(line), mm.end() + 160)
                ctx = line[s:e].strip().replace('\n', ' ')
                kind = '주석' if line.lstrip().startswith('>') else '본문'
                rows.append([doc, sec, art, ln, t, kind, ctx])
with open(out, 'w', encoding='utf-8', newline='') as f:
    w = csv.writer(f); w.writerow(['문서', '장', '조', '줄', '표지', '위치', '문맥'])
    w.writerows(rows)
from collections import Counter
c = Counter((r[0], r[4]) for r in rows)
for d in sorted({r[0] for r in rows}):
    print(d, {t: c[(d, t)] for t in tags})
print('합계', len(rows))
