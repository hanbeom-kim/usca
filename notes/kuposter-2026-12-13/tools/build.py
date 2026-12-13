# usage: python3 -I build.py <kupa_dir> <out_html> <out_md>
import json, sys, html, base64, subprocess, os, collections
K, OUT, MD = sys.argv[1], sys.argv[2], sys.argv[3]
P = json.load(open(f'{K}/posters.json', encoding='utf-8'))
S = {x['no']: x for b in ('b1', 'b2') for x in json.load(open(f'{K}/batch/{b}.json', encoding='utf-8'))}
Y = json.load(open(f'{K}/synth.json', encoding='utf-8'))
for o in Y.get('override', []):
    S[o['no']]['stance'] = o['stance']
BASE = 'https://kuposterarchive.studentgovernance.com/2026%ED%97%8C%EB%82%981/'
e = lambda s: html.escape(str(s or ''), quote=True)
own = lambda x: '개인' if x['ownerType'] == 'personal' else x['owner']
ST = ['탄핵소추 비판', '탄핵소추 지지', '기타']
SC = {'탄핵소추 비판': 'a', '탄핵소추 지지': 'b', '기타': 'c'}
cnt = collections.Counter(S[x['no']]['stance'] for x in P)
grp = [x for x in P if x['ownerType'] != 'personal']
days = collections.Counter(x['date'] for x in P)
N = len(P)

def card(x):
    s = S[x['no']]
    cites = ('<p class="ci"><b>인용</b> ' + e(' · '.join(s['cites'])) + '</p>') if s.get('cites') else ''
    args = ''.join(f'<li>{e(a)}</li>' for a in s['args'])
    return (f'<article class="card" id="p{x["no"]:02d}"><div class="ch"><span class="no">{x["no"]:02d}</span>'
            f'<span class="tag {SC[s["stance"]]}">{e(s["stance"])}</span><span class="meta">{e(own(x))} · {e(x["date"][5:].replace("-", ". "))}. · {len(x["images"])}장</span></div>'
            f'<h3>{e(x["title"])}</h3><p class="core">{e(s["core"])}</p><p>{e(s["summary"])}</p>'
            f'<ul class="args">{args}</ul><blockquote>{e(s["stance_quote"])}</blockquote>{cites}'
            f'<p class="lk"><a href="{BASE}#doc={x["id"]}">아카이브 원문·사진 ↗</a> <span class="f">{e(s["form"])}</span></p></article>')

sections = []  # (id, title, html)
bar = ''.join(f'<div class="seg {SC[k]}" style="width:{cnt[k]/N*100:.2f}%"><span>{cnt[k]}</span></div>' for k in ST if cnt[k])
leg = ''.join(f'<li><i class="{SC[k]}"></i>{k} <b>{cnt[k]}건</b></li>' for k in ST)
dayrows = ''.join(f'<div class="dr"><span>{d[5:].replace("-", ". ")}.</span><div class="db"><div style="width:{days[d]/max(days.values())*100:.1f}%"></div></div><b>{days[d]}</b></div>' for d in sorted(days))
sections.append(('s-sum', '결론', f'''<h2>결론</h2><p class="lead">{e(Y["lead"])}</p>
<div class="bar">{bar}</div><ul class="leg">{leg}</ul>
<div class="two"><div><h4>게시일</h4>{dayrows}</div><div><h4>발표 주체</h4><p class="big">{len(grp)}<small>건 단체 명의</small></p><p class="big">{N-len(grp)}<small>건 개인</small></p></div></div>
<ul class="pts">{''.join(f"<li>{e(t)}</li>" for t in Y["points"])}</ul>'''))
for blk in Y['themes']:
    body = ''.join(f'<li><b>{e(t["h"])}</b> {e(t["d"])} <span class="refs">{" ".join(f"<a href=#p{n:02d}>{n:02d}</a>" for n in t["refs"])}</span></li>' for t in blk['items'])
    sections.append((blk['id'], blk['title'], f'<h2>{e(blk["title"])}</h2><p>{e(blk["intro"])}</p><ul class="th">{body}</ul>'))
gl = ''.join(f'<li><a href="#p{x["no"]:02d}">{x["no"]:02d}</a> <span class="tag {SC[S[x["no"]]["stance"]]}">{e(S[x["no"]]["stance"])}</span> <b>{e(x["owner"])}</b> — {e(x["title"])}</li>' for x in grp)
sections.append(('s-grp', f'단체 명의 {len(grp)}건', f'<h2>단체 명의 {len(grp)}건</h2><p>{e(Y["groups_note"])}</p><ul class="gl">{gl}</ul>'))
for d in sorted(days):
    xs = [x for x in P if x['date'] == d]
    t = f'{int(d[5:7])}월 {int(d[8:])}일 · {len(xs)}건'
    sections.append((f's-{d[5:7]}{d[8:]}', t, f'<h2>{t}</h2>' + ''.join(card(x) for x in xs)))
sections.append(('s-src', '자료와 방법', f'<h2>자료와 방법</h2><ul class="pts">{"".join(f"<li>{e(t)}</li>" for t in Y["method"])}</ul>'))

toc = ''.join(f'<li><a href="#{i}" data-i="{k}">{e(t)}</a></li>' for k, (i, t, _) in enumerate(sections))
main = ''.join(f'<section id="{i}" data-t="{e(t)}">{h}</section>' for i, t, h in sections)
TITLE = Y['title']
# font subset
chars = ''.join(sorted(set(main + TITLE + toc + '0123456789/·목차닫기현재절')))
open(f'{K}/font/chars.txt', 'w', encoding='utf-8').write(chars)
ff = ''
for w, f in ((400, 'Regular'), (700, 'Bold')):
    o = f'{K}/font/sub-{f}.woff2'
    subprocess.run(['pyftsubset', f'{K}/font/pkg/package/dist/web/static/woff2/Pretendard-{f}.woff2', f'--text-file={K}/font/chars.txt', '--flavor=woff2', f'--output-file={o}', '--layout-features=*'], check=True)
    ff += "@font-face{font-family:'Pretendard';font-weight:%d;font-display:swap;src:url(data:font/woff2;base64,%s) format('woff2')}" % (w, base64.b64encode(open(o, 'rb').read()).decode())
CSS = open(f'{K}/tools/page.css', encoding='utf-8').read()
JS = open(f'{K}/tools/page.js', encoding='utf-8').read()
doc = f'''<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><title>{e(TITLE)}</title>
<meta name="claude:search" content="{e(Y["search"])}">
<style>{ff}{CSS}</style></head><body>
<nav class="tb" id="tb"><button id="tbb" aria-expanded="false" aria-controls="toc"><span id="cur">결론</span><span id="pos">1 / {len(sections)}</span><span class="pr"><span id="prog"></span></span></button>
<div class="toc" id="toc" hidden><p class="th2">목차</p><ol>{toc}</ol></div></nav>
<header class="hero"><div class="w"><p class="kick">{e(Y["kicker"])}</p><h1>{e(TITLE)}</h1><p>{e(Y["sub"])}</p></div></header>
<noscript><nav class="w"><ol>{toc}</ol></nav></noscript>
<main class="w">{main}</main><footer class="w foot">{e(Y["foot"])}</footer>
<script>{JS}</script></body></html>'''
open(OUT, 'w', encoding='utf-8').write(doc)
# markdown original
L = [f'# {TITLE}', '', f'> {Y["sub"]}', '', '## 결론', '', Y['lead'], '']
L += [f'- {k}: {cnt[k]}건' for k in ST] + ['', f'- 게시일: ' + ', '.join(f'{d[5:]} {days[d]}건' for d in sorted(days)), f'- 단체 명의 {len(grp)}건, 개인 {N-len(grp)}건', '']
L += [f'- {t}' for t in Y['points']] + ['']
for blk in Y['themes']:
    L += [f'## {blk["title"]}', '', blk['intro'], ''] + [f'- **{t["h"]}** {t["d"]} ({", ".join(f"{n:02d}" for n in t["refs"])})' for t in blk['items']] + ['']
L += [f'## 단체 명의 {len(grp)}건', '', Y['groups_note'], ''] + [f'- {x["no"]:02d} [{S[x["no"]]["stance"]}] {x["owner"]} — {x["title"]}' for x in grp] + ['']
L += ['## 40건 요약', '']
for x in P:
    s = S[x['no']]
    L += [f'### {x["no"]:02d}. {x["title"]}', '', f'- {own(x)} · {x["date"]} · 사진 {len(x["images"])}장 · {s["stance"]} · {s["form"]}', f'- 핵심: {s["core"]}', f'- 요약: {s["summary"]}', '- 논거: ' + ' / '.join(s['args']), f'- 인용: "{s["stance_quote"]}"']
    if s.get('cites'): L.append('- 언급: ' + ' · '.join(s['cites']))
    L += [f'- 원문: {BASE}#doc={x["id"]}', '']
L += ['## 자료와 방법', ''] + [f'- {t}' for t in Y['method']] + ['']
open(MD, 'w', encoding='utf-8').write('\n'.join(L))
print('sections', len(sections), 'html', os.path.getsize(OUT), 'chars', len(chars), dict(cnt))
