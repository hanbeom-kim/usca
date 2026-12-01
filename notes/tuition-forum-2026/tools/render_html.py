#!/usr/bin/env python3
"""docx-md 원고(보완 요지 + 기획안 v2)를 폰용 HTML 아티팩트로 만든다.
사용: python3 -I render_html.py <out.html> <fonts.css> <toc-nav.html> <memo.md> <v2.md>
memo.md·v2.md 모두 docx-md 형식(빌더와 같은 문법). memo의 H1은 m1.., v2의 H1은 s1../a1..(붙임)."""
import html, re, sys
out, fontcss, tocnav, memo, v2 = sys.argv[1:6]

def inline(s):
    s = html.escape(s, quote=False).replace('&lt;br&gt;', '<br>')
    s = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', s)
    s = re.sub(r'\[([^\]]+)\]\((https?://[^)\s]+)\)', r'<a href="\2" target="_blank" rel="noopener">\1</a>', s)
    return s

def cells(line):
    s = line.strip()
    if s.startswith('|'): s = s[1:]
    if s.endswith('|'): s = s[:-1]
    return [c.strip() for c in s.split('|')]

def render(md, prefix):
    lines = open(md, encoding='utf-8').read().split('\n')
    o, sec_n, ann_n = [], 0, 0
    head = {'title': '', 'sub': '', 'cover': []}
    open_list = [None]
    def close_list():
        if open_list[0]:
            o.append('</%s>' % open_list[0][0]); open_list[0] = None
    def want_list(kind, tag, cls):
        if not open_list[0] or open_list[0][1] != kind:
            close_list(); o.append('<%s class="%s">' % (tag, cls)); open_list[0] = (tag, kind)
    in_sec = [False]
    i = 0
    while i < len(lines):
        s = lines[i].strip(); i += 1
        if not s or s.startswith('<!--') or s == '%TOC':
            continue
        if s.startswith('%TITLE '): head['title'] = s[7:]; continue
        if s.startswith('%SUBTITLE '): head['sub'] = s[10:]; continue
        if s == '%COVER':
            while not lines[i].strip().startswith('%END'):
                if lines[i].strip().startswith('|'): head['cover'].append(cells(lines[i]))
                i += 1
            i += 1; continue
        if s.startswith(':::label') or s.startswith(':::header'):
            close_list()
            kind = 'label' if s.startswith(':::label') else 'header'
            rows = []
            while not lines[i].strip().startswith(':::'):
                t = lines[i].strip()
                if t.startswith('|') and not re.match(r'^\|[\s:\-|]+\|$', t): rows.append(cells(t))
                i += 1
            i += 1
            ncol = max(len(r) for r in rows)
            cls = 'kv' if kind == 'label' else ('grid wide' if ncol >= 4 else 'grid')
            o.append('<div class="tbl"><table class="%s">' % cls)
            for j, r in enumerate(rows):
                if kind == 'header' and j == 0:
                    o.append('<thead><tr>' + ''.join('<th>%s</th>' % inline(c) for c in r) + '</tr></thead><tbody>')
                else:
                    o.append('<tr>' + ''.join(('<th scope="row">%s</th>' if k == 0 else '<td>%s</td>') % inline(c) for k, c in enumerate(r)) + '</tr>')
            o.append(('</tbody>' if kind == 'header' else '') + '</table></div>')
            continue
        if s.startswith('# '):
            close_list()
            if in_sec[0]: o.append('</section>')
            t = s[2:]
            m = re.match(r'^(붙임\s*\d+\.|\d+\.)\s*(.*)$', t)
            if t.startswith('붙임'):
                ann_n += 1; sid = 'a%d' % ann_n
            else:
                sec_n += 1; sid = '%s%d' % (prefix, sec_n)
            if m:
                o.append('<section id="%s"><h2><span class="num">%s</span> %s</h2>' % (sid, html.escape(m.group(1)), inline(m.group(2))))
            else:
                o.append('<section id="%s"><h2>%s</h2>' % (sid, inline(t)))
            in_sec[0] = True; continue
        if s.startswith('## '): close_list(); o.append('<h3>%s</h3>' % inline(s[3:])); continue
        if s.startswith('### '): close_list(); o.append('<h4>%s</h4>' % inline(s[4:])); continue
        if s.startswith('!! '): close_list(); o.append('<p class="note">%s</p>' % inline(s[3:])); continue
        if s.startswith('> '): close_list(); o.append('<p class="src">%s</p>' % inline(s[2:])); continue
        if s.startswith('-- '): want_list('dot', 'ul', 'dot'); o.append('<li class="sub">%s</li>' % inline(s[3:])); continue
        if s.startswith('- '): want_list('dot', 'ul', 'dot'); o.append('<li>%s</li>' % inline(s[2:])); continue
        if s.startswith('[] '): want_list('chk', 'ul', 'chk'); o.append('<li>%s</li>' % inline(s[3:])); continue
        mk = re.match(r'^([가나다라마바사아자차카타파하]\.)\s+(.*)$', s)
        if mk:
            want_list('num', 'ul', 'numl'); o.append('<li class="sub"><span class="n">%s</span><span>%s</span></li>' % (mk.group(1), inline(mk.group(2)))); continue
        mm = re.match(r'^(\d+\.)\s+(.*)$', s)
        if mm:
            want_list('num', 'ul', 'numl'); o.append('<li><span class="n">%s</span><span>%s</span></li>' % (mm.group(1), inline(mm.group(2)))); continue
        close_list()
        if s.startswith('**') and s.endswith('**') and s.count('**') == 2:
            o.append('<p class="lead"><strong>%s</strong></p>' % inline(s[2:-2])); continue
        o.append('<p>%s</p>' % inline(s))
    close_list()
    if in_sec[0]: o.append('</section>')
    return head, '\n'.join(o)

mh, mbody = render(memo, 'm')
vh, vbody = render(v2, 's')
cover = ''.join('<div><dt>%s</dt><dd>%s</dd></div>' % (inline(a), inline(b)) for a, b in vh['cover'])
fonts = open(fontcss, encoding='utf-8').read()
toc = open(tocnav, encoding='utf-8').read()
CSS = r"""
/* 문서형 읽기 페이지: 한 열, 본문 폭 40em, 원본 docx의 남색(1f4e79)·회색 머리 칸을 이어받음 */
:root{
  --bg:#fbfbfa; --surface:#ffffff; --fg:#1d2329; --fg-2:#46505a; --muted:#6b7580;
  --line:#dfe3e7; --accent:#1f4e79; --accent-soft:#e8eef5; --head:#f2f2f2; --warn:#8a5a00; --warn-soft:#fbf3e2;
  --font:"Pretendard",-apple-system,"Apple SD Gothic Neo","Noto Sans KR",sans-serif;
}
@media (prefers-color-scheme: dark){:root:not([data-theme="light"]){
  --bg:#14181c; --surface:#1b2026; --fg:#e6e9ec; --fg-2:#b9c1c9; --muted:#8f99a3;
  --line:#2c333b; --accent:#8fb6dc; --accent-soft:#1c2a38; --head:#232a31; --warn:#e2b45c; --warn-soft:#2c2416; color-scheme:dark}}
:root[data-theme="dark"]{
  --bg:#14181c; --surface:#1b2026; --fg:#e6e9ec; --fg-2:#b9c1c9; --muted:#8f99a3;
  --line:#2c333b; --accent:#8fb6dc; --accent-soft:#1c2a38; --head:#232a31; --warn:#e2b45c; --warn-soft:#2c2416; color-scheme:dark}
html{-webkit-text-size-adjust:100%}
body{background:var(--bg);color:var(--fg);font-family:var(--font);font-size:16.5px;line-height:1.7;margin:0;
  padding-left:max(16px,env(safe-area-inset-left,0px));padding-right:max(16px,env(safe-area-inset-right,0px));word-break:keep-all;overflow-wrap:anywhere}
.page{max-width:44rem;margin:0 auto;padding-block:20px 72px}
header.doc{padding-block:28px 8px;border-bottom:1px solid var(--line);margin-bottom:8px}
header.doc .eyebrow{font-size:13px;letter-spacing:.04em;color:var(--muted);margin:0 0 6px}
header.doc h1{font-size:27px;line-height:1.3;margin:0;text-wrap:balance;font-weight:700}
header.doc .sub{font-size:17px;color:var(--fg-2);margin:4px 0 16px}
dl.meta{display:grid;grid-template-columns:1fr;gap:4px;margin:0 0 16px;font-size:14.5px}
dl.meta div{display:flex;gap:10px} dl.meta dt{color:var(--muted);min-width:4.5em;font-weight:600} dl.meta dd{margin:0}
.part{font-size:12.5px;font-weight:700;letter-spacing:.08em;color:var(--accent);margin:44px 0 0;padding-top:14px;border-top:2px solid var(--accent)}
section{scroll-margin-top:calc(env(safe-area-inset-top,0px) + 56px);padding-top:8px}
h2{font-size:22px;line-height:1.35;margin:30px 0 10px;text-wrap:balance;font-weight:700}
h2 .num{color:var(--accent);margin-right:2px}
h3{font-size:18px;margin:24px 0 6px;font-weight:700;color:var(--fg)}
h4{font-size:16.5px;margin:18px 0 6px;font-weight:700}
p{margin:0 0 10px}
p.lead{font-size:17px}
p.src{font-size:13.5px;color:var(--muted);margin-top:-2px}
p.note{font-size:14.5px;font-weight:700;margin:14px 0 4px;color:var(--warn)}
ul{margin:0 0 12px;padding:0;list-style:none}
ul.dot li{position:relative;padding-left:16px;margin:0 0 6px}
ul.dot li::before{content:"";position:absolute;left:3px;top:.72em;width:5px;height:5px;border-radius:50%;background:var(--accent)}
ul.dot li.sub{padding-left:32px;font-size:15.5px;color:var(--fg-2)}
ul.dot li.sub::before{left:18px;width:7px;height:1.5px;border-radius:0;top:.85em;background:var(--muted)}
ul.chk li{position:relative;padding-left:24px;margin:0 0 6px;font-size:15.5px}
ul.chk li::before{content:"";position:absolute;left:2px;top:.38em;width:12px;height:12px;border:1.5px solid var(--muted);border-radius:2px}
ul.numl li{display:flex;gap:8px;margin:0 0 6px} ul.numl li.sub{padding-left:22px} ul.numl .n{color:var(--accent);font-weight:700;min-width:1.4em;font-variant-numeric:tabular-nums}
.tbl{overflow-x:auto;-webkit-overflow-scrolling:touch;margin:8px 0 16px;border:1px solid var(--line);border-radius:6px;background:var(--surface)}
table{border-collapse:collapse;width:100%;font-size:14.5px;line-height:1.55}
th,td{border-bottom:1px solid var(--line);padding:8px 10px;text-align:left;vertical-align:top}
tr:last-child th,tr:last-child td{border-bottom:0}
thead th{background:var(--head);font-weight:700;white-space:nowrap}
tbody th[scope=row],table.kv th{font-weight:700;color:var(--fg);width:28%;background:transparent}
table.kv th{width:30%}
table.grid tbody th[scope=row]{width:auto;min-width:4.5em}
table.wide{min-width:38rem}
td,th{font-variant-numeric:tabular-nums}
a{color:var(--accent);text-underline-offset:2px}
a:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
.callout{background:var(--accent-soft);border-radius:8px;padding:14px 16px;margin:12px 0 18px}
.callout p:last-child{margin-bottom:0}
footer{margin-top:48px;font-size:13px;color:var(--muted);border-top:1px solid var(--line);padding-top:12px}
@media (prefers-reduced-motion: reduce){*{scroll-behavior:auto!important}}
"""
page = ('<title>2026 등록금포럼 기획안 v2</title>\n<meta name="claude:viewport-fit-sides" content="cover">\n'
        + '<style>\n' + fonts + '\n' + CSS + '</style>\n' + toc + '\n'
        + '<div class="page">\n<header class="doc"><p class="eyebrow">전국총학생회협의회 · 보완본 검토용</p>'
        + '<h1>' + inline(vh['title']) + '</h1><p class="sub">' + inline(vh['sub']) + '</p><dl class="meta">' + cover + '</dl></header>\n'
        + '<p class="part" data-toc="off">보완 요지</p>\n' + mbody + '\n'
        + '<p class="part" data-toc="off">기획안 v2 전문</p>\n' + vbody + '\n'
        + '<footer>원본 서식 docx는 Drive claude/usca/out에 있다. 이 페이지는 같은 원고에서 만든 읽기용 사본이다.</footer>\n</div>\n')
open(out, 'w', encoding='utf-8').write(page)
print('ok', out, len(page))
