# 정관·세칙·규정 열람 페이지(단일 HTML)를 만든다.
# 입력: docs/charter의 md 원문(아래 DOCS). 글꼴: home 저장소 setup/fonts/pretendard-subset.css
# 실행: python3 -I notes/charter-2026-12-13/build_viewer.py <usca 루트> <pretendard css> <출력 html>
import html, os, re, subprocess, sys

root, font_css, out = sys.argv[1:4]
C = os.path.join(root, 'docs/charter')
R = '2026-11-23_하위규정_v2/'
DOCS = [  # id, 묶음, 짧은 이름, 파일, 한 줄 설명
    ('charter', '정관', '정관 최종 작업본', '2026-12-03_정관_최종작업본_v1.md',
     '2026-12-03 v1, 12-04 용어 검증 반영. 본칙 57 조·부칙 6 조·별표 1. 확정 전 초안'),
    ('compare', '정관', '신구조문 대비표', '2026-12-03_신구조문대비표_v2.md',
     '2026-12-03 v2. 현행 강령·규약과 최종 작업본을 조마다 나란히, 개정 이유 포함'),
    ('current', '정관', '현행 강령·규약', '2026-10-26_개정안원문/00_현행_강령규약.md',
     '2020-04-30 제정, 3차 수정안 원문(규약 49 조·부칙)'),
]
for i, (fn, short) in enumerate([
        ('02_회의운영규정', '회의운영규정'), ('03_선거규정', '선거규정'), ('04_재정규정', '재정규정'),
        ('05_감사규정', '감사규정'), ('06_사무국규정', '사무국규정'),
        ('07_징계불신임절차규정', '징계·불신임 절차 규정'), ('08_자문위원회규정', '자문위원회 규정'),
        ('09_준회원규정', '준회원규정'), ('10_회원등록서식세칙', '회원 등록·서식 세칙'),
        ('11_권역운영준칙', '권역 운영준칙'), ('12_대외활동명의사용세칙', '대외활동·명의 사용 세칙'),
        ('13_기록규정집세칙', '기록·규정집 세칙')]):
    DOCS.append(('r' + fn[:2], '규정', short, R + fn + '.md', '2026-11-23 v2 초안. 인용하는 정관 조 번호는 통합안 v2 기준'))
DOCS.append(('draft2', '참고', '정관 통합안 v2', '2026-11-23_정관전부개정안_통합안_v2.md',
             '2026-11-23 v2, 129 조. 세칙·규정 v2가 인용하는 "정관 제○조" 번호는 이 판이다'))

ART = re.compile(r'^제\s*(\d+)\s*조(?:의\s*(\d+))?')


def art_id(doc, text):
    m = ART.match(text)
    if not m:
        return None
    return f'{doc}-a{m.group(1)}' + (f'-{m.group(2)}' if m.group(2) else '')


def pandoc(path, doc):
    # ②·③ 같은 항이 앞 목록 항목의 이어지는 줄로 붙지 않게 항 앞에 빈 줄을 넣는다(인용문 안은 '>' 유지)
    src, prev = [], ''
    for l in open(path, encoding='utf-8').read().split('\n'):
        m = re.match(r'^(>\s?)?([\u2460-\u2473])', l)
        if m and prev.strip() not in ('', '>'):
            src.append('>' if m.group(1) else '')
        src.append(l); prev = l
    r = subprocess.run(['pandoc', '-f', 'gfm+hard_line_breaks', '-t', 'html5', '--section-divs',
                        '--id-prefix', doc + '-', '--wrap=none'], input='\n'.join(src), capture_output=True, text=True, check=True)
    h = r.stdout
    # 섹션·제목 id를 ASCII로 다시 매긴다(한글 id 대신)
    n = [0]

    def sec(m):
        n[0] += 1
        return f'<section id="{doc}-s{n[0]}"'
    h = re.sub(r'<section id="[^"]*"', sec, h)
    h = re.sub(r'(<h[1-6]) id="[^"]*"', r'\1', h)
    # 조 제목에 id: ### 제N조 → h3, **제N조(…)** 문단 → p>strong
    seen = set()

    def tag_h(m):
        t = re.sub('<[^>]+>', '', m.group(3))
        a = art_id(doc, html.unescape(t).strip())
        if a and a not in seen:
            seen.add(a)
            return f'<{m.group(1)}{m.group(2)} id="{a}">{m.group(3)}</{m.group(1)}>'
        return m.group(0)
    h = re.sub(r'<(h[3-4])([^>]*)>(.*?)</\1>', tag_h, h)

    def tag_p(m):
        a = art_id(doc, html.unescape(m.group(1)).strip())
        if a and a not in seen:
            seen.add(a)
            return f'<p class="art" id="{a}"><strong>{m.group(1)}'
        return m.group(0)
    h = re.sub(r'<p><strong>(제\s*\d+\s*조[^<]*)', tag_p, h)
    # [주 …] 인용문은 주석으로 표시(접기 대상)
    h = re.sub(r'<blockquote>\s*<p>\[주', '<blockquote class="note"><p>[주', h)
    # 표는 가로 스크롤 상자에
    h = re.sub(r'<table', '<div class="scroll"><table', h)
    h = h.replace('</table>', '</table></div>')
    # [확인] 같은 표지를 눈에 띄게
    h = re.sub(r'\[(확인|법률 검토|선택)\]', r'<mark>[\1]</mark>', h)
    return h


def current(path, doc):
    """현행 강령·규약: 제목 없는 원문을 장·조 구조로 바꾼다."""
    lines = open(path, encoding='utf-8').read().split('\n')
    out, para, n, open_sec = [], [], 0, False
    head = []
    i = 0
    while i < len(lines) and not lines[i].startswith('---'):
        head.append(lines[i]); i += 1
    title = head[0].lstrip('# ').strip()
    note = ' '.join(l.lstrip('> ').strip() for l in head[1:] if l.startswith('>'))
    out.append(f'<h1>{html.escape(title)}</h1><blockquote><p>{html.escape(note)}</p></blockquote>')

    def flush():
        if para:
            out.append('<p class="raw">' + '<br>'.join(html.escape(x) for x in para) + '</p>')
            para.clear()
    for l in lines[i + 1:]:
        s = l.strip()
        if not s:
            flush(); continue
        if s in ('강  령', '강 령') or re.match(r'^규\s*약$', s) or re.match(r'^제\s*\d+\s*장', s) or s in ('부  칙', '부 칙', '부칙'):
            flush()
            if open_sec:
                out.append('</section>')
            n += 1
            out.append(f'<section id="{doc}-s{n}" class="level2"><h2>{html.escape(re.sub(r"\s+", " ", s))}</h2>')
            open_sec = True
            continue
        a = art_id(doc, s)
        if a and re.match(r'^제\s*\d+\s*조\s*\(', s):
            flush()
            out.append(f'<p class="art" id="{a}"><strong>{html.escape(re.sub(r"\s+", "", s[:s.index("(")]) + s[s.index("("):])}</strong></p>')
            continue
        para.append(s)
    flush()
    if open_sec:
        out.append('</section>')
    return '\n'.join(out)


bodies = []
for d, grp, short, fn, desc in DOCS:
    p = os.path.join(C, fn)
    h = current(p, d) if d == 'current' else pandoc(p, d)
    bodies.append((d, h))
    print(d, short, len(h))

font = open(font_css, encoding='utf-8').read()
groups = []
for g, label in (('정관', '정관'), ('규정', '세칙·규정 (12 종)'), ('참고', '참고')):
    items = ''.join(
        f'<li><a href="#{d}" data-doc="{d}"><b>{html.escape(s)}</b><span>{html.escape(ds)}</span></a></li>'
        for d, gg, s, f, ds in DOCS if gg == g)
    groups.append(f'<h3>{label}</h3><ul class="docs">{items}</ul>')
doclist = ''.join(groups)
meta = {d: s for d, g, s, f, ds in DOCS}
tpl = ''.join(f'<template id="t-{d}">{h}</template>' for d, h in bodies)
names = ','.join(f'"{d}":"{s}"' for d, s in meta.items())

page = open(os.path.join(os.path.dirname(__file__), 'viewer_shell.html'), encoding='utf-8').read()
page = (page.replace('/*FONT*/', font).replace('<!--DOCLIST-->', doclist)
        .replace('<!--TEMPLATES-->', tpl).replace('/*NAMES*/', names))
os.makedirs(os.path.dirname(out), exist_ok=True)
open(out, 'w', encoding='utf-8').write(page)
print('out', out, os.path.getsize(out))
