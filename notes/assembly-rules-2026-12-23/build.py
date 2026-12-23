#!/usr/bin/env python3
"""학생총회 규정 비교: data.py + data_meeting.py + 조문원문*.json → docs/assembly-rules/*.md, 스크래치의 html·pdf.
비교 자료와 조문 원문을 파일 둘로 낸다(v2부터).
사용: python3 build.py <출력 폴더> <pretendard static woff2 폴더>"""
import base64, html, json, os, re, sys, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from data import T1, T2, CHECK, S
from data_meeting import M1, FLOW, FLOWN, M2, M3, M4, STAR, CHECK2, M
HERE = os.path.dirname(os.path.abspath(__file__)); OUT, FONT = sys.argv[1], sys.argv[2]
NAME = "2026-12-23_학생총회_규정비교_v2"; NAME2 = "2026-12-23_학생총회_조문원문_v2"
DOC = os.path.join(HERE, "../../docs/assembly-rules")
O = json.load(open(os.path.join(HERE, "조문원문.json"))); OM = json.load(open(os.path.join(HERE, "조문원문_회의진행.json")))
e = lambda s: re.sub(r"(세칙) (?=제)", "\\1\u00a0", re.sub(r"(\d) (?=(명|일|년|주|개|곳|시간|인)(?![가-힣]*학))", "\\1\u00a0", html.escape(s))).replace("\n", "<br>")
TITLE = "학생총회 규정 비교"; SUB = "12 개 대학의 총학생회칙과 회의진행 규정을 정리했습니다"
LEAD = ["총회를 여는 절차는 12 개교가 거의 같고, 일반 안건은 모두 <b>출석자 과반 찬성</b>으로 정합니다. 다른 것은 숫자와 예외, 그리고 당일 진행 방법입니다."]
KEY = [
 ("회원의 요구만으로도 총회를 열 수 있습니다.", "12 곳 모두 조항이 있습니다. 7 곳은 200~600 명, 5 곳은 회원이나 정회원의 1/20 또는 1/10입니다."),
 ("개회 인원은 1/10이 가장 많습니다.", "8 곳이 1/10입니다. 서강대 1/9, 부산대 1/6, 고려대 2,000 명, 전북대 1,000 명입니다. 누구를 회원으로 세는지는 학교마다 다릅니다."),
 ("공고는 3 일 전부터 20 일 전까지 다양합니다.", "11 곳은 긴급할 때 기한을 줄이거나 예외를 둡니다."),
 ("당일에 새 안건을 받을 수 있는지는 꼭 확인해야 합니다.", "고려대·서울대·연세대는 막고, 서강대·중앙대·한양대는 의결을 거쳐 받습니다. 전북대와 한국외대는 조항이 서로 엇갈립니다."),
 ("회의진행 규정이 있어도 총회에 쓰는지는 따로 봐야 합니다.", "원문을 찾은 9 곳 가운데 6 곳이 총회에도 씁니다. 전북대도 총회에 세칙을 쓰지만 원문을 구하지 못했습니다."),
 ("인원이 모자랄 때의 처리도 크게 다릅니다.", "전체학생대표자회의로 넘기거나, 다시 소집하거나, 안건을 폐기합니다. 조항이 없는 곳도 있습니다."),
]
NOTE = [
 "각 대학 총학생회칙과 회의진행 규정의 원문을 읽고 정리했습니다. 학교마다 적은 날짜가 기준 판입니다. 그 뒤 개정됐다면 해당 학교의 최신 규정이 우선합니다.",
 "소집·정족수·안건 처리·회의 진행 조항의 원문은 함께 보내는 「학생총회 조문 원문」 파일에 실었습니다.",
 "부산대는 회의진행 규정을 찾지 못했고, 이화여대와 전북대는 회칙에 이름이 나오는 규정의 원문을 구하지 못했습니다. 규정이 없다고 단정할 수는 없으니 해당 학교에 확인이 필요합니다.",
 "성균관대의 운영세칙에는 개정일이 적혀 있지 않습니다. 지금 쓰는 판인지 확인이 필요합니다.",
 "‘조항이 엇갈림’은 같은 학교 규정 안에 서로 다른 조항이 있다는 뜻입니다. 어느 쪽을 따를지는 그 학교 의결기구가 정합니다.",
 "‘적용 인원’은 이번 12 월 총회에서 쓰인 개회 인원으로, 언론 보도와 현황 사이트에서 확인했습니다. 학적이나 정회원 등록에 따라 달라질 수 있습니다.",
 "‘조항 없음’은 회칙의 총회 조항과 의결기구 공통 조항, 확인한 회의진행 규정에서 찾지 못했다는 뜻입니다. 관례나 의결기구의 결정으로 정하는 학교도 있습니다.",
 "규정의 해석은 각 대학 총학생회와 의결기구의 권한입니다. 이 자료는 비교와 참고를 위한 것입니다.",
]
ABB = "중운위는 중앙운영위원회, 전학대회는 전체학생대표자회의, 총운위는 총학생회운영위원회입니다."
def orig(d, k):
    return [re.sub(r"\n제\s*\d+\s*절.*$|\n제\s*\d+\s*장.*$|\s*<\s*제\s*\d+\s*장.*$", "", x) for _, x in d.get(k, [])]
SEC1 = [("t1", "총회를 열기까지"), ("t2", "긴급할 때, 새 안건, 못 열었을 때"), ("c1", "우리 학교 회칙에서 먼저 확인할 것")]
SEC2 = [("m1", "회의진행 규정이 있는지, 총회에 쓰는지"), ("m2", "발언과 토론"), ("m3", "안건을 바꾸거나 다시 다룰 때"), ("m4", "표결, 인원, 기록"), ("c2", "총회 당일 전에 정해 둘 것")]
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
table.t2{font-size:8.2pt;line-height:1.36}table.t2 td{padding:1.15mm 1.4mm 1.15mm 0}#t2 td{padding-top:.95mm;padding-bottom:.95mm}#m1 td{padding-top:.55mm;padding-bottom:.55mm;line-height:1.38}#m1 dl div{padding:1mm 0;font-size:8.8pt}#m1 .sub3{margin:2.5mm 0 1mm}#m1 .s{margin-top:1.2mm}#m1 td:first-child{white-space:nowrap}#c2 li{font-size:10pt;line-height:1.52}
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
.toc h3{font-size:10.5pt;font-weight:800;color:#0b2545;margin:4mm 0 1mm}.toc a{display:flex;justify-content:space-between;gap:4mm;color:#1c2733;text-decoration:none;padding:1.05mm 0;border-bottom:.5pt solid #d3dbe4;font-size:9.6pt;line-height:1.4}.toc a span{color:#1f6fb8;font-variant-numeric:tabular-nums}
.toc .two{display:grid;grid-template-columns:1fr 1fr;column-gap:7mm}
.sub3{font-size:12pt;font-weight:800;color:#0b2545;margin:5mm 0 2mm}
#c2 li{margin-top:2.1mm}#m3 th:nth-child(2),#m3 td:nth-child(2){width:28mm}
.org2 h4{font-size:10pt;font-weight:700;color:#1f6fb8;margin:4mm 0 0;break-after:avoid}
.tight dl div{padding:.95mm 0;font-size:8.7pt;line-height:1.42}
ul{list-style:none}ul li{margin-top:2.4mm;padding-left:3.6mm;position:relative}ul li::before{content:"";position:absolute;left:0;top:2.6mm;width:1.4mm;height:1.4mm;background:#1f6fb8;border-radius:50%%}
""" % f
def table(head, rows, num=None, cls=""):
    r = "".join("<tr>" + "".join(f"<td{' class=n' if i==num else ''}>{e(c)}</td>" for i, c in enumerate(x)) + "</tr>" for x in rows)
    return f"<table class='{cls}'><thead><tr>" + "".join(f"<th>{e(c)}</th>" for c in head) + f"</tr></thead><tbody>{r}</tbody></table>"
H = {"t1": ["학교", "회원이 요구할 때", "공고", "개회 인원", "이번 적용 인원"], "t2": ["학교", "긴급할 때", "당일 새 안건", "못 열거나 안건이 남으면"],
     "m1": ["학교", "규정(판)", "총회에 쓰는지"], "m2": ["학교", "발언 시간", "횟수와 인원", "토론을 끝낼 때"],
     "m3": ["학교", "순서를 바꾸거나 안건을 뺄 때", "수정안", "끝난 안건을 다시 다룰 때"], "m4": ["학교", "표결", "인원이 모자라면", "기록과 공개"]}
D = {"t1": T1, "t2": T2, "m1": M1, "m2": M2, "m3": M3, "m4": M4}
P1 = "의장이나 중앙운영위원회, 전체학생대표자회의가 소집을 요구하는 길은 학교별 정리에 적었습니다. 연세대는 회원 1/20이 안건 상정을 요구하면 의장이 총회를 소집합니다."
FOOT = "<p class=s style='margin-top:6mm'>전국총학생회협의회<br>usca.korea@gmail.com · 인스타그램 @usca_korea</p>"
def head(t): return f"<!doctype html><html lang=ko><meta charset=utf-8><title>{t}</title><style>{css()}</style><body>"
def dl(rows): return "<dl>" + "".join(f"<div><dt>{e(a)}</dt><dd>{e(b)}{f' <span>{e(c)}</span>' if c else ''}</dd></div>" for a, b, c in rows) + "</dl>"
def ol(c): return "<ol>" + "".join(f"<li><b>{e(a)}</b>{e(b)}</li>" for a, b in c) + "</ol>"
def page(pg):
    ti = dict(SEC1 + SEC2); sec = lambda k, b: f"<section class=new id={k}><h2>{ti[k]}</h2>{b}</section>"
    ln = lambda k, t: f"<a href='#{k}'>{e(t)}<span>{pg.get(k, '')}</span></a>"
    h = [head(TITLE), f"<div class=org>전국총학생회협의회 · 2026. 12. 23.</div><h1>{TITLE}</h1><p class=sub>{e(SUB)}</p>"]
    h += [f"<p class=lead>{x}</p>" for x in LEAD] + [f"<div class=key><b>{e(a)}</b>{e(b)}</div>" for a, b in KEY]
    h.append("<section class='new toc'><h2>차례</h2><h3>총회 소집과 개회</h3>" + "".join(ln(k, t) for k, t in SEC1) + "<h3>회의 진행</h3>" + "".join(ln(k, t) for k, t in SEC2)
             + "<h3>학교별 정리</h3><div class=two>" + "".join(ln(s["k"], s["n"]) for s in S) + "</div><h3>그 밖에</h3>" + ln("note", "읽을 때 주의할 점") + "</section>")
    h.append(sec("t1", table(H["t1"], T1, 4) + f"<p class=s>{e(P1)}</p>") + sec("t2", table(H["t2"], T2, cls="t2") + f"<p class=s>{ABB}</p>") + sec("c1", ol(CHECK)))
    h.append(sec("m1", table(H["m1"], M1, cls="t2") + f"<h3 class=sub3>총회 진행 순서</h3>{dl([(a, b, '') for a, b in FLOW])}<p class=s>{e(FLOWN)}</p>"))
    h.append(sec("m2", table(H["m2"], M2, cls="t2") + f"<p class=s>{e(STAR)}</p>") + sec("m3", table(H["m3"], M3, cls="t2") + f"<p class=s>{e(STAR.split('. ')[0])}.</p>") + sec("m4", table(H["m4"], M4, cls="t2") + f"<p class=s>{e(STAR.split('. ')[0])}. 회의진행 규정이 없는 학교의 표결과 인원 처리는 학교별 정리에 적었습니다.</p>") + sec("c2", ol(CHECK2)))
    h.append("<section class=new>")
    for s in S:
        h.append(f"<div class=school id={s['k']}><h3>{e(s['n'])}</h3><p class=meta>{e(s['b'])}<br>{e(s['cur'])}</p>{dl(s['r'])}</div>")
        if s["k"] in M: h.append(f"<div class='school{' tight' if len(M[s['k']]['r']) > 10 else ''}'><h3>{e(s['n'])} 회의 진행</h3><p class=meta>{e(M[s['k']]['b'])}</p>{dl(M[s['k']]['r'])}</div>")
    h.append("</section><section class=new id=note><h2>읽을 때 주의할 점</h2><ul>" + "".join(f"<li>{e(x)}</li>" for x in NOTE) + f"</ul>{FOOT}</section></body></html>")
    return "".join(h)
def arts(a):
    o = []
    for x in a:
        m = re.match(r"(제\s*\d+\s*조(?:의\d+)?\s*[\(【\[][^\)】\]]*[\)】\]])\s*", x)
        o.append(f"<p class=art><span class=h>{e(m.group(1))}</span> {e(x[m.end():])}</p>")
    return "".join(o)
ONOTE = "소집, 공고, 정족수, 안건 처리, 회의 진행 조항을 골라 원문 그대로 옮겼습니다. 띄어쓰기는 줄바꿈 자리만 손봤고, 오탈자로 보이는 곳도 원문대로 두었습니다. 전체 조문은 각 대학 총학생회의 최신 규정에서 확인해 주시기 바랍니다."
def page2(pg):
    h = [head("학생총회 조문 원문"), f"<div class=org>전국총학생회협의회 · 2026. 12. 23.</div><h1>학생총회 조문 원문</h1><p class=sub>12 개 대학의 총학생회칙과 회의진행 규정</p><p class=lead>{e(ONOTE)}</p><div class=toc>"]
    h.append("".join(f"<a href='#{s['k']}'>{e(s['n'])}<span>{pg.get(s['k'], '')}</span></a>" for s in S) + "</div>")
    for s in S:
        h.append(f"<section class='new org2' id={s['k']}><h2 style='margin-bottom:0'>{e(s['n'])}</h2><h4>{e(s['b'].split(',')[0])}</h4>{arts(orig(O, s['k']))}")
        if s["k"] in OM: h.append(f"<h4>{e(M[s['k']]['b'])}</h4>{arts(orig(OM, s['k']))}")
        h.append("</section>")
    return "".join(h) + f"<section>{FOOT}</section></body></html>"
def mt(k): return ["| " + " | ".join(H[k]) + " |", "|" + "---|" * len(H[k])] + ["| " + " | ".join(c.replace("\n", ", ").replace("*", "\\*") for c in r) + " |" for r in D[k]]
def md():
    t = lambda x: re.sub(r"</?b>", "**", x); ti = dict(SEC1 + SEC2); st = STAR.replace("*", "\\*")
    li = lambda rows: [f"- **{a}**: {b}" + (f" ({c})" if c else "") for a, b, c in rows]
    ck = lambda c: [f"{i}. **{a}** {b}" for i, (a, b) in enumerate(c, 1)]
    L = [f"# {TITLE}", "", SUB + ". 전국총학생회협의회, 2026-12-23.", ""] + [t(x) for x in LEAD] + [""] + [f"- **{a}** {b}" for a, b in KEY]
    for k in ("t1", "t2"): L += ["", "## " + ti[k], ""] + mt(k) + ["", P1 if k == "t1" else ABB]
    L += ["", "## " + ti["c1"], ""] + ck(CHECK) + ["", "## " + ti["m1"], ""] + mt("m1") + ["", "## 총회 진행 순서", ""] + [f"- **{a}**: {b}" for a, b in FLOW] + ["", FLOWN]
    for k in ("m2", "m3", "m4"): L += ["", "## " + ti[k], ""] + mt(k) + ["", st]
    L += ["", "## " + ti["c2"], ""] + ck(CHECK2) + ["", "## 학교별 정리"]
    for s in S:
        L += ["", f"### {s['n']}", "", f"{s['b']}. {s['cur']}.", ""] + li(s["r"])
        if s["k"] in M: L += ["", f"**회의 진행** ({M[s['k']]['b']})", ""] + li(M[s["k"]]["r"])
    return "\n".join(L + ["", "## 읽을 때 주의할 점", ""] + [f"- {x}" for x in NOTE] + [""])
def md2():
    L = ["# 학생총회 조문 원문", "", ONOTE]
    for s in S:
        L += ["", f"## {s['n']}", "", f"### {s['b'].split(',')[0]}", ""]
        for a in orig(O, s["k"]): L += [a.replace("\n", "  \n"), ""]
        if s["k"] in OM:
            L += [f"### {M[s['k']]['b']}", ""]
            for a in orig(OM, s["k"]): L += [a.replace("\n", "  \n"), ""]
    return "\n".join(L)
JS = """
const {chromium}=require('playwright');(async()=>{const [h,o]=process.argv.slice(1);const b=await chromium.launch();const g=await b.newPage();
await g.goto('file://'+h);await g.evaluate(()=>document.fonts.ready);
await g.pdf({path:o,preferCSSPageSize:true,printBackground:true,outline:true,tagged:true,displayHeaderFooter:true,headerTemplate:'<span></span>',
footerTemplate:"<div style='width:100%;text-align:center;font-size:7px;color:#4a5a6c'><span class=pageNumber></span> / <span class=totalPages></span></div>"});await b.close()})()
"""
def pdf(name, f, want):
    """두 번 만든다: 첫 판에서 제목이 있는 쪽을 찾아 차례에 쪽수를 넣는다. want = [(id, 제목 줄)]."""
    hp, pp = (os.path.abspath(os.path.join(OUT, name + x)) for x in (".html", ".pdf")); pg = {}
    for _ in range(2):
        open(hp, "w").write(f(pg)); subprocess.run(["node", "-e", JS, hp, pp], check=True)
        T = subprocess.run(["pdftotext", "-layout", pp, "-"], capture_output=True, text=True, check=True).stdout.split("\f"); new = {}
        for k, t in want:
            for i, x in enumerate(T, 1):
                first = [re.sub(r"\s", "", l) for l in x.split("\n") if l.strip()][:1]
                if first == [re.sub(r"\s", "", t)]: new[k] = i; break
            else: raise SystemExit(f"쪽을 못 찾음: {t}")
        done, pg = new == pg, new
    if not done: open(hp, "w").write(f(pg)); subprocess.run(["node", "-e", JS, hp, pp], check=True)
    print(name, len(T) - 1, "쪽", pg)
os.makedirs(OUT, exist_ok=True)
open(os.path.join(DOC, NAME + ".md"), "w").write(md()); open(os.path.join(DOC, NAME2 + ".md"), "w").write(md2())
sc = [(s["k"], s["n"]) for s in S]
pdf(NAME, page, SEC1 + SEC2 + sc + [("note", "읽을 때 주의할 점")]); pdf(NAME2, page2, sc)
