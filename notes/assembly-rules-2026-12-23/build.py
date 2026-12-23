#!/usr/bin/env python3
"""학생총회 규정 비교: data.py + 조문원문.json → docs/assembly-rules/*.md, 스크래치의 html·pdf.
사용: python3 build.py <출력 폴더> <pretendard static woff2 폴더>"""
import base64, html, json, os, re, sys, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from data import T1, T2, CHECK, S
HERE = os.path.dirname(os.path.abspath(__file__)); OUT, FONT = sys.argv[1], sys.argv[2]
NAME = "2026-12-23_학생총회_규정비교_v1"
MD = os.path.join(HERE, "../../docs/assembly-rules", NAME + ".md")
O = json.load(open(os.path.join(HERE, "조문원문.json")))
e = lambda s: re.sub(r"(세칙) (?=제)", "\\1\u00a0", re.sub(r"(\d) (?=(명|일|년|주|개|곳|시간|인)(?![가-힣]*학))", "\\1\u00a0", html.escape(s))).replace("\n", "<br>")
TITLE = "학생총회 규정 비교"; SUB = "12 개 대학 총학생회칙에서 총회 조항만 모았습니다"
LEAD = ["총회를 여는 절차는 12 개교가 거의 같고, 일반 안건은 모두 <b>출석자 과반 찬성</b>으로 정합니다. 다른 것은 숫자와 예외입니다."]
KEY = [
 ("회원의 요구만으로도 총회를 열 수 있습니다.", "12 개교 모두 그런 조항이 있습니다. 7 곳은 200~600 명처럼 인원을 정했고, 5 곳은 회원이나 정회원의 1/20 또는 1/10로 정했습니다."),
 ("개회 인원은 1/10이 가장 많습니다.", "8 곳이 1/10입니다. 서강대는 1/9, 부산대는 1/6이고 고려대는 2,000 명, 전북대는 1,000 명으로 못 박았습니다. 같은 1/10이라도 재적생, 재학생, 정회원 가운데 누구를 세는지가 다릅니다."),
 ("공고는 3 일 전부터 20 일 전까지 다양합니다.", "11 곳은 긴급할 때 기한을 줄이거나 예외를 둡니다. 다만 고려대·전북대·한국외대는 기한을 줄이려는 목적만으로 긴급을 내세울 수 없습니다."),
 ("당일에 새 안건을 받을 수 있는지는 꼭 확인해야 합니다.", "고려대·서울대·연세대는 막고, 서강대·중앙대·한양대는 의결을 거쳐 받습니다. 전북대와 한국외대는 회칙 안의 조항이 서로 엇갈립니다."),
 ("인원이 모자랄 때의 처리도 크게 다릅니다.", "전체학생대표자회의로 넘기는 곳, 다시 소집하는 곳, 안건을 폐기하는 곳이 있고 조항이 없는 곳도 있습니다."),
]
NOTE = [
 "각 대학 총학생회칙 원문을 읽고 정리했습니다. 학교마다 적은 날짜가 기준 판입니다. 그 뒤 개정됐다면 해당 학교의 최신 회칙이 우선합니다.",
 "‘조항이 엇갈림’은 같은 학교 규정 안에 서로 다른 조항이 있다는 뜻입니다. 어느 쪽을 따를지는 그 학교 의결기구가 정합니다.",
 "‘적용 인원’은 이번 12 월 총회에서 쓰인 개회 인원으로, 언론 보도와 현황 사이트에서 확인했습니다. 학적이나 정회원 등록에 따라 달라질 수 있습니다.",
 "‘조항 없음’은 회칙의 총회 조항과 의결기구 공통 조항에서 찾지 못했다는 뜻입니다. 관례나 의결기구의 결정으로 정하는 학교도 있습니다.",
 "규정의 해석은 각 대학 총학생회와 의결기구의 권한입니다. 이 자료는 비교와 참고를 위한 것입니다.",
]
ABB = "중운위는 중앙운영위원회, 전학대회는 전체학생대표자회의, 총운위는 총학생회운영위원회를 줄인 말입니다."
def orig(k):
    a = []
    for n, s in O[k]:
        s = re.sub(r"\n제\s*\d+\s*절.*$|\n제\s*\d+\s*장.*$|\s*<\s*제\s*\d+\s*장.*$", "", s)
        a.append(s)
    return a
def css():
    f = "".join("@font-face{font-family:P;src:url(data:font/woff2;base64,%s) format('woff2');font-weight:%d}" % (base64.b64encode(open(os.path.join(FONT, "Pretendard-%s.woff2" % n), "rb").read()).decode(), w) for n, w in (("Regular", 400), ("SemiBold", 600), ("Bold", 700), ("ExtraBold", 800)))
    return """%s
@page{size:130mm 184mm;margin:12mm 9mm 13mm}
*{box-sizing:border-box;margin:0;padding:0}
body{font:400 10.4pt/1.62 P,sans-serif;color:#1c2733;word-break:keep-all;overflow-wrap:break-word;-webkit-print-color-adjust:exact;letter-spacing:-.01em}
h1{font-size:23pt;line-height:1.25;font-weight:800;letter-spacing:-.03em;color:#0b2545}
.sub{font-size:11pt;color:#4a5a6c;margin-top:2mm}
.org{font-size:9pt;color:#4a5a6c;margin-bottom:5mm;font-weight:600}
.lead{margin:5mm 0 3mm;font-size:10.6pt}
h2{font-size:15pt;font-weight:800;letter-spacing:-.025em;color:#0b2545;line-height:1.35;margin-bottom:2.5mm}
.new{break-before:page}
.key{margin-top:2.6mm;break-inside:avoid;font-size:10pt;line-height:1.56}.key b{display:block;font-size:11pt;color:#0b2545}
p.s{font-size:9pt;color:#4a5a6c;line-height:1.55;margin-top:2.5mm}
table{width:100%%;border-collapse:collapse;font-size:8.6pt;line-height:1.42}
th{font-weight:700;text-align:left;color:#4a5a6c;border-bottom:1.2pt solid #0b2545;padding:1.4mm 1mm 1.4mm 0;font-size:8.2pt;vertical-align:bottom}
td{border-bottom:.5pt solid #d3dbe4;padding:1.55mm 1.2mm 1.55mm 0;vertical-align:top}
td:first-child{font-weight:700;color:#0b2545;white-space:nowrap}
td.n{font-variant-numeric:tabular-nums}tr{break-inside:avoid}
table.t2{font-size:8.2pt;line-height:1.36}table.t2 td{padding:1.15mm 1.4mm 1.15mm 0}
ol{list-style:none;counter-reset:c}ol li{counter-increment:c;margin-top:3mm;break-inside:avoid;padding-left:7mm;position:relative}
ol li::before{content:counter(c);position:absolute;left:0;font-weight:800;color:#1f6fb8}
ol b{color:#0b2545;display:block}
.school{break-inside:avoid}.school+.school{break-before:page}
.school h3{font-size:14pt;font-weight:800;color:#0b2545;letter-spacing:-.02em;line-height:1.35}
.meta{font-size:8.6pt;color:#4a5a6c;line-height:1.5;margin-bottom:1.6mm}
dl{border-top:1.2pt solid #0b2545}
dl div{display:grid;grid-template-columns:21mm 1fr;gap:2.5mm;padding:1.3mm 0;border-bottom:.5pt solid #d3dbe4;font-size:9.4pt;line-height:1.48}
dt{font-weight:700;color:#0b2545}dd span{color:#1f6fb8;font-size:8.2pt;white-space:normal;margin-left:1mm}
.org2 h3{font-size:12pt;font-weight:800;color:#0b2545;margin:6mm 0 1mm;break-after:avoid}
.art{font-size:8.7pt;line-height:1.55;margin-top:2mm;color:#27323e}
.art .h{font-weight:700;color:#0b2545}
ul{list-style:none}ul li{margin-top:2.4mm;padding-left:3.6mm;position:relative}ul li::before{content:"";position:absolute;left:0;top:2.6mm;width:1.4mm;height:1.4mm;background:#1f6fb8;border-radius:50%%}
""" % f
def page():
    h = [f"<!doctype html><html lang=ko><meta charset=utf-8><title>{TITLE}</title><style>{css()}</style><body>"]
    h.append(f"<div class=org>전국총학생회협의회 · 2026. 12. 23.</div><h1>{TITLE}</h1><p class=sub>{SUB}</p>")
    h += [f"<p class=lead>{x}</p>" for x in LEAD]
    h += [f"<div class=key><b>{e(a)}</b>{e(b)}</div>" for a, b in KEY]
    def table(head, rows, num=None, cls=""):
        r = "".join("<tr>" + "".join(f"<td{' class=n' if i==num else ''}>{e(c)}</td>" for i, c in enumerate(x)) + "</tr>" for x in rows)
        return f"<table class='{cls}'><thead><tr>" + "".join(f"<th>{e(c)}</th>" for c in head) + f"</tr></thead><tbody>{r}</tbody></table>"
    h.append("<section class=new><h2>총회를 열기까지</h2>" + table(["학교", "회원이 요구할 때", "공고", "개회 인원", "이번 적용 인원"], T1, 4))
    h.append("<p class=s>의장이나 중앙운영위원회, 전체학생대표자회의가 소집을 요구하는 길은 학교별 정리에 적었습니다. 연세대는 회원 1/20이 안건 상정을 요구하면 의장이 총회를 소집합니다.</p></section>")
    h.append("<section class=new><h2>긴급할 때, 새 안건, 못 열었을 때</h2>" + table(["학교", "긴급할 때", "당일 새 안건", "못 열거나 안건이 남으면"], T2, cls="t2"))
    h.append(f"<p class=s>{ABB}</p></section>")
    h.append("<section class=new><h2>우리 학교 회칙에서 먼저 확인할 것</h2><ol>" + "".join(f"<li><b>{e(a)}</b>{e(b)}</li>" for a, b in CHECK) + "</ol></section>")
    h.append("<section class=new><h2>학교별 정리</h2>")
    for s in S:
        rows = "".join(f"<div><dt>{e(a)}</dt><dd>{e(b)}{f' <span>{e(c)}</span>' if c else ''}</dd></div>" for a, b, c in s["r"])
        h.append(f"<div class=school><h3>{e(s['n'])}</h3><p class=meta>{e(s['b'])}<br>{e(s['cur'])}</p><dl>{rows}</dl></div>")
    h.append("</section><section class='new org2'><h2>조문 원문</h2><p class=s style='margin-top:0'>소집, 공고, 정족수, 안건 처리 조항을 회칙에서 그대로 옮겼습니다. 띄어쓰기는 줄바꿈 자리만 손봤고, 오탈자로 보이는 곳도 원문대로 두었습니다.</p>")
    for s in S:
        h.append(f"<h3>{e(s['n'])}</h3><p class=meta>{e(s['b'].split(',')[0])}</p>")
        for a in orig(s["k"]):
            m = re.match(r"(제\s*\d+\s*조\s*[\(【\[][^\)】\]]*[\)】\]])\s*", a)
            h.append(f"<p class=art><span class=h>{e(m.group(1))}</span> {e(a[m.end():])}</p>")
    h.append("</section><section class=new><h2>읽을 때 주의할 점</h2><ul>" + "".join(f"<li>{e(x)}</li>" for x in NOTE) + "</ul><p class=s style='margin-top:6mm'>전국총학생회협의회<br>usca.korea@gmail.com · 인스타그램 @usca_korea</p></section></body></html>")
    return "".join(h)
def md():
    t = lambda x: re.sub(r"</?b>", "**", x)
    L = [f"# {TITLE}", "", SUB + ". 전국총학생회협의회, 2026-12-23.", ""] + [t(x) for x in LEAD] + [""]
    L += [f"- **{a}** {b}" for a, b in KEY] + ["", "## 총회를 열기까지", "", "| 학교 | 회원이 요구할 때 | 공고 | 개회 인원 | 이번 적용 인원 |", "|---|---|---|---|---|"]
    L += ["| " + " | ".join(c.replace("\n", ", ") for c in r) + " |" for r in T1]
    L += ["", "## 긴급할 때, 새 안건, 못 열었을 때", "", "| 학교 | 긴급할 때 | 당일 새 안건 | 못 열거나 안건이 남으면 |", "|---|---|---|---|"] + ["| " + " | ".join(r) + " |" for r in T2] + ["", ABB, "", "## 우리 학교 회칙에서 먼저 확인할 것", ""]
    L += [f"{i}. **{a}** {b}" for i, (a, b) in enumerate(CHECK, 1)] + ["", "## 학교별 정리"]
    for s in S:
        L += ["", f"### {s['n']}", "", f"{s['b']}. {s['cur']}.", ""] + [f"- **{a}**: {b}" + (f" ({c})" if c else "") for a, b, c in s["r"]]
    L += ["", "## 조문 원문"]
    for s in S:
        L += ["", f"### {s['n']}", ""]
        for a in orig(s["k"]): L += [a.replace("\n", "  \n"), ""]
    L += ["## 읽을 때 주의할 점", ""] + [f"- {x}" for x in NOTE] + [""]
    return "\n".join(L)
os.makedirs(OUT, exist_ok=True)
open(MD, "w").write(md()); hp = os.path.join(OUT, NAME + ".html"); open(hp, "w").write(page())
subprocess.run(["node", "-e", """
const {chromium}=require('playwright');(async()=>{const [h,o]=process.argv.slice(1);const b=await chromium.launch();const g=await b.newPage();
await g.goto('file://'+h);await g.evaluate(()=>document.fonts.ready);
await g.pdf({path:o,preferCSSPageSize:true,printBackground:true,displayHeaderFooter:true,headerTemplate:'<span></span>',
footerTemplate:"<div style='width:100%;text-align:center;font-size:7px;color:#4a5a6c'><span class=pageNumber></span> / <span class=totalPages></span></div>"});await b.close()})()
""", os.path.abspath(hp), os.path.abspath(os.path.join(OUT, NAME + ".pdf"))], check=True)
