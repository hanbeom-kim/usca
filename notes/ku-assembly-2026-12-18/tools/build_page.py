# usage: python3 -I build_page.py <memo.md> <out.html> <title> <kicker> <sub> <font_dir>
# md → 단일 HTML(목차 막대·현재 절·진행률, Pretendard 서브셋 내장). CSS·JS는 2026-12-13 대자보 페이지 것을 재사용.
import sys, re, html, base64, subprocess, os
MD, OUT, TITLE, KICK, SUB, FD = sys.argv[1:7]
SEARCH = sys.argv[7] if len(sys.argv) > 7 else SUB
TOOLS = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'kuposter-2026-12-13', 'tools')
e = lambda s: html.escape(s, quote=True)
src = open(MD, encoding='utf-8').read()
src = re.sub(r'^# .*\n', '', src, count=1)  # 제목은 hero로
pre, sep, rest = src.partition('\n## ')  # 첫 h2 앞 머리말(판·입력 경로)은 끝의 '작성 정보' 절로 옮긴다
src = ('## ' + rest + '\n\n## 작성 정보\n\n' + pre) if sep and pre.strip() else src
body = subprocess.run(['pandoc', '-f', 'gfm', '-t', 'html5', '--wrap=none'], input=src, capture_output=True, text=True, check=True).stdout
body = re.sub(r'<table>', '<div class="tw"><table>', body).replace('</table>', '</table></div>')
# h2·h3 단위로 절을 나눈다. h2 바로 뒤에 h3가 오면 h2는 다음 절의 머리로 붙인다.
parts = re.split(r'(?=<h[23][ >])', body)
secs, carry = [], ''
for p in parts:
    if not p.strip():
        continue
    m = re.match(r'<h([23])[^>]*>(.*?)</h\1>', p, re.S)
    if not m:
        carry += p
        continue
    label = re.sub('<[^>]+>', '', m.group(2)).strip()
    rest = p[m.end():].strip()
    if m.group(1) == '2' and not rest:  # 내용 없는 h2(하위 h3로 바로 넘어감)
        carry += p
        continue
    secs.append([label, carry + p])
    carry = ''
if carry and secs:
    secs[-1][1] += carry
toc = ''.join(f'<li><a href="#s{k}">{e(t)}</a></li>' for k, (t, _) in enumerate(secs))
main = ''.join(f'<section id="s{k}" data-t="{e(t)}">{h}</section>' for k, (t, h) in enumerate(secs))
chars = ''.join(sorted(set(re.sub('<[^>]+>', '', main) + TITLE + KICK + SUB + toc + '0123456789/·목차닫기현재절☰')))
open(f'{FD}/chars.txt', 'w', encoding='utf-8').write(chars)
ff = ''
for w, f in ((400, 'Regular'), (700, 'Bold')):
    o = f'{FD}/sub-{f}.woff2'
    subprocess.run(['pyftsubset', f'{FD}/package/dist/web/static/woff2/Pretendard-{f}.woff2', f'--text-file={FD}/chars.txt', '--flavor=woff2', f'--output-file={o}', '--layout-features=*'], check=True)
    ff += "@font-face{font-family:'Pretendard';font-weight:%d;font-display:swap;src:url(data:font/woff2;base64,%s) format('woff2')}" % (w, base64.b64encode(open(o, 'rb').read()).decode())
CSS = open(f'{TOOLS}/page.css', encoding='utf-8').read() + '''
.tw{overflow-x:auto;margin:10px 0 16px;-webkit-overflow-scrolling:touch}
table{border-collapse:collapse;font-size:14.5px;line-height:1.5;min-width:560px}
th,td{border:1px solid var(--line);padding:7px 9px;text-align:left;vertical-align:top}
th{background:var(--card);white-space:nowrap}
section h2+p,section h3+ul{margin-top:4px}
section ul,section ol{padding-left:1.15em}section li{margin:0 0 6px}
section li>ul{margin-top:6px}
code{font-size:.9em;background:var(--card);padding:1px 4px;border-radius:4px;word-break:break-all}
strong{color:var(--kr2)}
section h2{color:var(--kr2)}
'''
JS = open(f'{TOOLS}/page.js', encoding='utf-8').read()
doc = f'''<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><title>{e(TITLE)}</title>
<meta name="claude:search" content="{e(SEARCH)}">
<style>{ff}{CSS}</style></head><body>
<nav class="tb" id="tb"><button id="tbb" aria-expanded="false" aria-controls="toc"><span id="cur">{e(secs[0][0])}</span><span id="pos">1 / {len(secs)}</span><span class="pr"><span id="prog"></span></span></button>
<div class="toc" id="toc" hidden><p class="th2">목차</p><ol>{toc}</ol></div></nav>
<header class="hero"><div class="w"><p class="kick">{e(KICK)}</p><h1>{e(TITLE)}</h1><p>{e(SUB)}</p></div></header>
<noscript><nav class="w"><ol>{toc}</ol></nav></noscript>
<main class="w">{main}</main><footer class="w foot">원문 고정본: docs/statements/2026-12-18_*. 작업 폴더: notes/ku-assembly-2026-12-18/</footer>
<script>{JS}</script></body></html>'''
open(OUT, 'w', encoding='utf-8').write(doc)
print('sections', len(secs), 'bytes', os.path.getsize(OUT), 'chars', len(chars))
