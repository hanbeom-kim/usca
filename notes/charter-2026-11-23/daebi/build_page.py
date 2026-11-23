# 신구조문 대비표 아티팩트 페이지 생성: rows.json → 완성 html(글꼴·목차 부품 내장)
# 사용: python3 -I build_page.py <rows.json> <pretendard-subset.css> <toc-nav.html> <출력.html>
import html, io, json, re, sys
rows_p, font_p, toc_p, out_p = sys.argv[1:5]
D = json.load(io.open(rows_p, encoding='utf-8'))
rows, stats, procs, index = D['rows'], D['stats'], D['procs'], D['index']

def aid(key):
    if key == '전문': return 'preamble'
    m = re.match(r'(부칙 )?제(\d+)조(?:의(\d+))?$', key)
    if m: return ('b-' if m.group(1) else 'a-') + m.group(2) + ('-' + m.group(3) if m.group(3) else '')
    m = re.match(r'별표 (\d+)', key)
    return 't-' + m.group(1)

ch_ids = {}
def cid(ch):
    if ch not in ch_ids:
        m = re.match(r'제(\d+)장', ch)
        ch_ids[ch] = 'ch-' + (m.group(1) if m else {'전문': 'preamble', '부칙': 'buchik', '별표': 'tables'}.get(ch, str(len(ch_ids))))
    return ch_ids[ch]

PROC_CLS = {'신설': 'new', '수정': 'mod', '전부 수정': 'mod'}
n_mod = procs.get('수정', 0) + procs.get('전부 수정', 0); n_new = procs.get('신설', 0)

css_font = io.open(font_p, encoding='utf-8').read()
toc = io.open(toc_p, encoding='utf-8').read()

css = r'''
/* 대비표: 왼쪽 현행(바랜 종이), 오른쪽 개정안(흰 종이·잉크). 폰은 위아래로 쌓는다. */
:root{
  --bg:#f6f7f9; --surface:#ffffff; --old:#eef0f2; --fg:#15191e; --muted:#5d6670; --line:#d9dde2;
  --accent:#1d4e89; --new:#1f7a4d; --newbg:#e6f3ec; --modbg:#e7eef8; --flag:#8a5a00; --flagbg:#fbf1dc;
  --font:"Pretendard",-apple-system,"Apple SD Gothic Neo",system-ui,sans-serif;
}
@media (prefers-color-scheme: dark){:root:not([data-theme="light"]){
  --bg:#101317; --surface:#171b20; --old:#1d2228; --fg:#e7eaee; --muted:#9aa3ad; --line:#2c333b;
  --accent:#8db7ee; --new:#7fd1a5; --newbg:#15301f; --modbg:#172638; --flag:#f0c372; --flagbg:#33270f; color-scheme:dark}}
:root[data-theme="dark"]{
  --bg:#101317; --surface:#171b20; --old:#1d2228; --fg:#e7eaee; --muted:#9aa3ad; --line:#2c333b;
  --accent:#8db7ee; --new:#7fd1a5; --newbg:#15301f; --modbg:#172638; --flag:#f0c372; --flagbg:#33270f; color-scheme:dark}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--bg);color:var(--fg);font-family:var(--font);font-size:16px;line-height:1.7;word-break:keep-all;overflow-wrap:anywhere}
.page{max-width:1080px;margin:0 auto;padding-left:max(16px,env(safe-area-inset-left,0px));padding-right:max(16px,env(safe-area-inset-right,0px));padding-block:20px 56px}
h1{font-size:24px;line-height:1.35;margin:8px 0 6px;letter-spacing:-.01em;text-wrap:balance}
h2{font-size:19px;line-height:1.4;margin:0 0 12px;text-wrap:balance}
.lede{color:var(--muted);font-size:15px;margin:0 0 16px}
.facts{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:8px;margin:0 0 16px;padding:0;list-style:none}
.facts li{background:var(--surface);border:1px solid var(--line);border-radius:6px;padding:10px 12px;font-size:14px;color:var(--muted)}
.facts b{display:block;color:var(--fg);font-size:18px;font-variant-numeric:tabular-nums}
.note{background:var(--surface);border:1px solid var(--line);border-radius:6px;padding:12px 14px;font-size:15px}
.note ul{margin:0;padding-left:1.2em}
.note li{margin:2px 0}
section{scroll-margin-top:56px;margin-top:28px}
.filters{display:flex;flex-wrap:wrap;gap:8px;margin:14px 0 4px}
.filters button{font:inherit;font-size:14px;min-height:36px;padding:4px 12px;border-radius:18px;border:1px solid var(--line);background:var(--surface);color:var(--fg);cursor:pointer}
.filters button[aria-pressed="true"]{background:var(--accent);border-color:var(--accent);color:var(--surface)}
.filters button:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
.count{font-size:13px;color:var(--muted);font-variant-numeric:tabular-nums}
.idx{columns:2 260px;column-gap:24px;margin:0;padding:0;list-style:none;font-size:14.5px}
.idx li{break-inside:avoid;padding:5px 0;border-bottom:1px solid var(--line)}
.idx .from{color:var(--muted)}
.idx a{color:var(--accent);text-decoration:none}
.art{background:var(--surface);border:1px solid var(--line);border-radius:8px;margin:0 0 14px;overflow:hidden;scroll-margin-top:56px}
.art>header{display:flex;flex-wrap:wrap;align-items:baseline;gap:6px 10px;padding:10px 14px;border-bottom:1px solid var(--line)}
.art h3{margin:0;font-size:17px;line-height:1.45}
.badge{font-size:12px;font-weight:600;padding:1px 8px;border-radius:10px;white-space:nowrap}
.badge.mod{background:var(--modbg);color:var(--accent)}
.badge.new{background:var(--newbg);color:var(--new)}
.src{font-size:13px;color:var(--muted)}
.cmp{display:grid;grid-template-columns:1fr}
.cmp>div{min-width:0;padding:10px 14px}
.cmp .old{background:var(--old)}
.lab{display:block;font-size:12px;font-weight:600;letter-spacing:.06em;color:var(--muted);margin-bottom:4px}
.cmp p{margin:0 0 4px;font-size:15.5px;line-height:1.7}
.cmp p.cart{font-weight:600;margin-top:6px}
.cmp p.hang{padding-left:1.1em;text-indent:-1.1em}
.cmp p.ho{padding-left:2.4em;text-indent:-1.3em}
.cmp p.mok{padding-left:3.6em;text-indent:-1.3em}
.cmp p.new{color:var(--new);font-weight:600}
.cmp p.refp{font-size:14px;color:var(--muted)}
.flag{background:var(--flagbg);color:var(--flag);border-radius:3px;padding:0 3px;font-size:.88em;white-space:nowrap}
.why{border-top:1px solid var(--line);padding:9px 14px;font-size:14.5px;color:var(--fg)}
.why b{color:var(--muted);font-weight:600;margin-right:6px}
.tblwrap{overflow-x:auto;margin:6px 0}
.tblwrap table{border-collapse:collapse;font-size:14px;min-width:520px}
.tblwrap th,.tblwrap td{border:1px solid var(--line);padding:5px 8px;vertical-align:top;text-align:left}
@media (min-width:760px){.cmp{grid-template-columns:1fr 1fr}.cmp>div+div{border-left:1px solid var(--line)}}
@media (prefers-reduced-motion:reduce){*{scroll-behavior:auto!important}}
'''

def esc(s): return html.escape(s)
parts = []
parts.append('<title>신구조문 대비표</title>\n<meta name="claude:viewport-fit-sides" content="cover">')
parts.append('<style>\n' + css_font + '\n' + css + '\n</style>')
parts.append(toc)
parts.append('<main class="page">')
parts.append('<header id="top" data-toc data-toc-title="개요"><p class="lede" style="margin:0">전국총학생회협의회 정관 전부개정</p>'
             '<h1>신구조문 대비표: 현행 강령·규약 → 정관 전부개정안</h1>'
             '<p class="lede">2026-11-23 초안 v1. 개정안 문언은 통합안 v2(정리 사항 30건 반영본) 기준입니다. 집행부 결정·사실 확인·법률 검토 전이라 문언이 바뀔 수 있고, 확정된 조문은 없습니다.</p>'
             '<ul class="facts">'
             '<li><b>51 조</b>현행 규약 49 조 + 부칙 2 조</li>'
             '<li><b>%d 조</b>개정안 본칙(가지조문 %d 포함)</li>'
             '<li><b>%d 조 · 별표 %d</b>개정안 부칙·별표</li>'
             '<li><b>%d · %d</b>현행에서 온 조 · 신설</li></ul>'
             % (stats['본칙'], stats['가지'], stats['부칙'], stats['별표'], n_mod, n_new))
parts.append('<div class="note"><ul>'
             '<li>전부개정이라 <b>개정안 조 순서</b>로 놓았습니다. 넓은 화면은 왼쪽 현행·오른쪽 개정안, 폰은 위 현행·아래 개정안입니다.</li>'
             '<li>현행 조가 개정안의 한 조로 이어지면 그 조에 현행 전문을 싣고, 일부만 옮겨 온 조에는 "일부"라고만 적었습니다. 현행에 없던 조는 &lt;신설&gt;입니다.</li>'
             '<li>현행 조 가운데 개정안으로 이어지지 않고 사라지는 조는 없습니다. 내용이 빠진 부분은 개정 이유에 적었습니다.</li>'
             '<li><span class="flag">[확인]</span>은 사실 확인 뒤 채울 수치·명칭, <span class="flag">[법률 검토]</span>는 변호사 확인이 필요한 곳입니다. 개정안의 설명 주석은 정관 본문이 아니어서 뺐습니다.</li>'
             '</ul></div>')
parts.append('<div class="filters" role="group" aria-label="보기 고르기">'
             '<button type="button" id="f-all" data-f="all" aria-pressed="true">전체</button>'
             '<button type="button" id="f-mod" data-f="mod" aria-pressed="false">현행에서 온 조</button>'
             '<button type="button" id="f-new" data-f="new" aria-pressed="false">신설</button>'
             '<span class="count" id="count"></span></div>')
# 찾아보기
parts.append('<section id="index"><h2>현행 조문 찾아보기</h2><ul class="idx">')
for x in index:
    tos = '<a href="#%s">%s</a>' % (aid(x['to']), esc(x['to']))
    if x['parts']: tos += ' · 일부 ' + ', '.join('<a href="#%s">%s</a>' % (aid(p), esc(p)) for p in x['parts'])
    parts.append('<li><span class="from">%s</span> → %s</li>' % (esc(x['label']), tos))
parts.append('</ul></section>')
last = None
for r in rows:
    if r['chapter'] != last:
        if last is not None: parts.append('</section>')
        last = r['chapter']
        parts.append('<section id="%s"><h2>%s</h2>' % (cid(last), esc(last)))
    pc = PROC_CLS.get(r['proc'], 'mod')
    src = ('현행 ' + r['src']) if r['src'] else '현행에 없음'
    parts.append('<article class="art" id="%s" data-p="%s"><header><h3>%s</h3><span class="badge %s">%s</span><span class="src">%s</span></header>'
                 '<div class="cmp"><div class="old"><span class="lab">현행</span>%s</div><div><span class="lab">개정안</span>%s</div></div>'
                 '<div class="why"><b>개정 이유</b>%s</div></article>'
                 % (aid(r['key']), pc, esc(r['head']), pc, esc(r['proc']), esc(src), r['cur'].replace('<p class="art">','<p class="cart">'), r['new'], esc(r['why'])))
parts.append('</section>')
parts.append('<p class="lede" style="margin-top:28px">원문: 현행 강령·규약(2020. 4. 30. 제정, 3차 수정안), 정관 전부개정안 통합안 v2(2026-11-23). 생성: 저장소 notes/charter-2026-11-23/daebi/의 스크립트가 두 원문 문언을 그대로 조립했습니다.</p>')
parts.append('</main>')
parts.append(r'''<script>
(function(){
  var btns=[].slice.call(document.querySelectorAll('.filters button'));
  var arts=[].slice.call(document.querySelectorAll('article.art'));
  var secs=[].slice.call(document.querySelectorAll('main section'));
  var count=document.getElementById('count');
  function apply(f){
    var n=0;
    arts.forEach(function(a){var show=(f==='all')||(a.getAttribute('data-p')===f);a.hidden=!show;if(show)n++;});
    secs.forEach(function(s){if(s.id==='index')return;var any=s.querySelector('article.art:not([hidden])');s.hidden=!any;});
    btns.forEach(function(b){b.setAttribute('aria-pressed',b.getAttribute('data-f')===f?'true':'false');});
    count.textContent=n+' 개 조';
  }
  btns.forEach(function(b){b.addEventListener('click',function(){apply(b.getAttribute('data-f'));});});
  apply('all');
})();
</script>''')
io.open(out_p, 'w', encoding='utf-8').write('\n'.join(parts))
print('ok', out_p)
