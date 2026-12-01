#!/usr/bin/env python3
"""렌더된 pdf에서 각 H1이 시작하는 쪽(물리 쪽 번호)을 찾는다. 목차 쪽은 건너뛴다."""
import re, subprocess, sys
md, pdf = sys.argv[1], sys.argv[2]
h1s = [l[2:].strip() for l in open(md, encoding='utf-8') if l.startswith('# ')]
n = int(re.search(r'Pages:\s+(\d+)', subprocess.run(['pdfinfo', pdf], capture_output=True, text=True).stdout).group(1))
norm = lambda s: re.sub(r'\s+', '', s)
firsts = []
for p in range(1, n + 1):
    t = subprocess.run(['pdftotext', '-f', str(p), '-l', str(p), pdf, '-'], capture_output=True, text=True).stdout
    lines = [x for x in t.split('\n') if x.strip()]
    firsts.append(norm(lines[0]) if lines else '')
res, start = [], 0
for h in h1s:
    key = norm(h)[:12]
    found = ''
    for p in range(start, n):
        if firsts[p].startswith(key):
            found = str(p + 1); start = p + 1; break
    res.append(found)
if '--check' in sys.argv:
    exp = sys.argv[sys.argv.index('--check') + 1]
    print('total pages', n, '| match' if ','.join(res) == exp else '| MISMATCH ' + ','.join(res))
else:
    print(','.join(res))
