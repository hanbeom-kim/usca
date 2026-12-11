# statement.html 본문이 원문 고정본(md)과 글자 그대로 같은지 확인한다. 사용: python3 -I check_text.py
import re, html, pathlib, sys
d = pathlib.Path(__file__).resolve().parent
md = (d.parent / '2026-12-11_헌법원칙_성명_원문.md').read_text(encoding='utf-8')
md = re.sub(r'<!--.*?-->', '', md, flags=re.S)
want = [re.sub(r'^#+\s*', '', l).replace(' (직인)', '').strip() for l in md.splitlines() if l.strip()]
h = (d / 'statement.html').read_text(encoding='utf-8')
body = h[h.index('<div class="content">'):h.index('<script>')]
got = [html.unescape(re.sub(r'<[^>]+>', '', m)).strip() for m in re.findall(r'<(?:h1|h2|p|div class="date"|div class="org")[^>]*>(.*?)</(?:h1|h2|p|div)>', body, flags=re.S)]
ok = want == got
print('일치' if ok else '불일치', len(want), len(got))
if not ok:
    for a, b in zip(want, got):
        if a != b: print('원문:', a, '\n카드:', b)
sys.exit(0 if ok else 1)
