# 현황 md → 아티팩트 html(글꼴·목차 부품 내장). 사용: python3 -I build_status_page.py <md> <font.css> <toc-nav.html> <out.html>
import io, re, subprocess, sys
md_p, font_p, toc_p, out_p = sys.argv[1:5]
md = io.open(md_p, encoding='utf-8').read()
md = md.split('\n---\n', 1)[1]                      # 머리글 3줄 제외
md = re.sub(r'^# .*\n', '', md, count=1, flags=re.M)  # 제목은 페이지 머리에서 따로
h = subprocess.run(['pandoc', '-f', 'gfm', '-t', 'html', '--wrap=none'], input=md, capture_output=True, text=True).stdout
def lab(m):
    tb = m.group(0); ths = [re.sub(r'<[^>]+>', '', x) for x in re.findall(r'<th[^>]*>(.*?)</th>', tb, re.S)]
    def row(r):
        i = [0]
        def td(c):
            k = i[0]; i[0] += 1
            return '<td data-label="%s"%s' % (ths[k] if k < len(ths) else '', c.group(1))
        return re.sub(r'<td(\b[^>]*>)', td, r.group(0))
    return re.sub(r'<tr[^>]*>.*?</tr>', row, tb, flags=re.S)
h = re.sub(r'<table[^>]*>.*?</table>', lab, h, flags=re.S)
h = re.sub(r'<table>', '<div class="tblwrap"><table>', h); h = h.replace('</table>', '</table></div>')
parts = re.split(r'(<h2[^>]*>.*?</h2>)', h)
out = [parts[0]]; n = 0
for i in range(1, len(parts), 2):
    n += 1
    title = re.sub(r'<[^>]+>', '', parts[i])
    m = re.match(r'(\d+)\.\s*(.*)', title)
    out.append('<section id="s%d"><h2>%s</h2>%s</section>' % (n, title, parts[i + 1]))
css = io.open(font_p, encoding='utf-8').read() + r'''
:root{--bg:#f6f7f9;--surface:#fff;--fg:#15191e;--muted:#5d6670;--line:#d9dde2;--accent:#1d4e89;--th:#eef1f5;
--font:"Pretendard",-apple-system,"Apple SD Gothic Neo",system-ui,sans-serif}
@media (prefers-color-scheme: dark){:root:not([data-theme="light"]){--bg:#101317;--surface:#171b20;--fg:#e7eaee;--muted:#9aa3ad;--line:#2c333b;--accent:#8db7ee;--th:#1d2228;color-scheme:dark}}
:root[data-theme="dark"]{--bg:#101317;--surface:#171b20;--fg:#e7eaee;--muted:#9aa3ad;--line:#2c333b;--accent:#8db7ee;--th:#1d2228;color-scheme:dark}
*{box-sizing:border-box}html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--bg);color:var(--fg);font-family:var(--font);font-size:16px;line-height:1.7;word-break:keep-all;overflow-wrap:anywhere}
.page{max-width:860px;margin:0 auto;padding-left:max(16px,env(safe-area-inset-left,0px));padding-right:max(16px,env(safe-area-inset-right,0px));padding-block:20px 56px}
h1{font-size:23px;line-height:1.35;margin:6px 0 8px;text-wrap:balance}
h2{font-size:19px;margin:0 0 10px;text-wrap:balance} h3{font-size:16.5px;margin:18px 0 8px}
.lede{color:var(--muted);font-size:14.5px;margin:0 0 14px}
section{scroll-margin-top:56px;margin-top:28px}
a{color:var(--accent)} code{font-size:.86em;background:var(--th);padding:0 3px;border-radius:3px}
ul,ol{padding-left:1.25em} li{margin:3px 0}
.tblwrap{overflow-x:auto;margin:8px 0 14px;-webkit-overflow-scrolling:touch}
table{border-collapse:collapse;font-size:14.5px;min-width:560px;background:var(--surface)}
th,td{border:1px solid var(--line);padding:6px 9px;vertical-align:top;text-align:left;line-height:1.6}
th{background:var(--th);font-weight:600;white-space:nowrap}
td:first-child{min-width:9em}
@media (max-width:640px){
 .tblwrap{overflow:visible}
 .tblwrap table{min-width:0;width:100%;background:none;border:0}
 .tblwrap thead{display:none}
 .tblwrap tr{display:block;background:var(--surface);border:1px solid var(--line);border-radius:6px;margin:0 0 8px;padding:6px 10px}
 .tblwrap td{display:block;border:0;padding:2px 0;min-width:0}
 .tblwrap td:first-child{font-weight:600;min-width:0}
 .tblwrap td:not(:first-child)::before{content:attr(data-label);display:inline-block;min-width:4.2em;margin-right:6px;font-size:12.5px;color:var(--muted)}
}
'''
page = ['<title>정관 개정 현황</title>\n<meta name="claude:viewport-fit-sides" content="cover">',
        '<style>\n' + css + '\n</style>', io.open(toc_p, encoding='utf-8').read(),
        '<main class="page"><header id="top" data-toc data-toc-title="머리"><p class="lede" style="margin:0">전국총학생회협의회 · 학생자치협력국</p>'
        '<h1>정관·세부 규정 개정: 한 일과 남은 일</h1><p class="lede">2026-11-25 기준. 확정 조문 0 개. 권고·잠정안은 확정이 아닙니다.</p></header>',
        ''.join(out), '</main>']
io.open(out_p, 'w', encoding='utf-8').write('\n'.join(page))
print('ok', n, 'sections')
