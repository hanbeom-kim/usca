# 하위 규범 문서의 "정관 제N조(제M항)" 인용을 통합안 본문과 대조한다.
# 사용: python check_cites.py <통합안.md> <문서.md ...>   -> 각 문서 옆에 <stem>.cites.txt 보고서, 요약 출력
import sys, io, re, pathlib, collections

def load_articles(final_md):
    text = io.open(final_md, encoding='utf-8').read()
    arts = {}  # '12' -> {'title':..., 'hang': n}
    cur = None
    for line in text.split('\n'):
        m = re.match(r'^#{2,4}\s*제(\d+)조(?:의(\d+))?\(([^)]*)\)', line)
        if m and not line.startswith('## 부칙'):
            key = m.group(1) + ('의' + m.group(2) if m.group(2) else '')
            cur = key; arts[key] = {'title': m.group(3), 'hang': 0, 'in_buchik': False}
            continue
        if line.startswith('## 부칙') or line.startswith('## 별표') or line.startswith('## 부록'):
            cur = None
        if cur and re.match(r'^[①②③④⑤⑥⑦⑧⑨⑩⑪⑫⑬⑭⑮]', line.strip()):
            arts[cur]['hang'] += 1
    return arts

CIRC = '①②③④⑤⑥⑦⑧⑨⑩⑪⑫⑬⑭⑮'
CITE = re.compile(r'제(\d+)조(?:의(\d+))?(?:제(\d+)항)?')
CHAIN = re.compile(r'정관\s*(제\d+조(?:의\d+)?(?:제\d+항)?(?:제\d+호)?(?:\s*(?:·|,|와|과|및|부터|까지|\s)\s*제\d+조(?:의\d+)?(?:제\d+항)?(?:제\d+호)?)*)')

def check(doc, arts):
    rep = []; n = 0; bad = 0
    for i, line in enumerate(io.open(doc, encoding='utf-8').read().split('\n'), 1):
        for cm in CHAIN.finditer(line):
            for t in CITE.finditer(cm.group(1)):
                n += 1
                key = t.group(1) + ('의' + t.group(2) if t.group(2) else '')
                a = arts.get(key)
                if not a:
                    bad += 1; rep.append(f'{i}: 없는 조 제{key}조 | {line.strip()[:110]}'); continue
                if t.group(3) and int(t.group(3)) > a['hang']:
                    bad += 1; rep.append(f'{i}: 제{key}조({a["title"]})는 {a["hang"]}항까지인데 제{t.group(3)}항 인용 | {line.strip()[:110]}')
    return n, bad, rep

if __name__ == '__main__':
    arts = load_articles(sys.argv[1])
    print('통합안 조 수:', len(arts))
    for d in sys.argv[2:]:
        d = pathlib.Path(d); n, bad, rep = check(d, arts)
        io.open(d.with_suffix('.cites.txt'), 'w', encoding='utf-8').write('\n'.join(rep))
        print(f'{d.name}: 인용 {n}곳, 문제 {bad}곳')
