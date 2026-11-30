"""학교별 자료집: python3 -I dossier.py <base>
입력: batches.json, accounts.json(classify judge 결과), igdata/*/profile.json + OCR .txt, naver_news*.json, handles/B*.json
출력: dossiers/<행>_<학교>.md"""
import json, glob, os, re, sys
base = sys.argv[1]
KW = re.compile(r'선거|개표|당선|투표|후보|선본|선거운동본부|공고|무산|연장|재선거|보궐|비대위|비상대책|선관위|선거관리|출마|입후보|등록|유세|공약|토론|결과|찬성|반대|투표율|낙선|제\s?\d+\s?대|총학생회|인수인계|출범|임기|정후보|부후보')
schools = {x['row']: x for v in json.load(open(f'{base}/batches.json')).values() for x in v}
acc = json.load(open(f'{base}/accounts.json')) if os.path.exists(f'{base}/accounts.json') else {}
news = {}
for f in glob.glob(f'{base}/naver_news*.json'):
    try:
        for k, v in json.load(open(f)).items(): news[int(k)] = v['items']
    except Exception: pass
p1 = {}
for f in glob.glob(f'{base}/handles/B*.json'):
    for s in json.load(open(f)): p1[int(s['row'])] = s
os.makedirs(f'{base}/dossiers', exist_ok=True)
def clean(t): return re.sub(r'\n\s*\n+', '\n', re.sub(r'[ \t]+', ' ', t)).strip()
for row, meta in sorted(schools.items()):
    s = p1.get(row, {})
    L = [f"# {row}. {meta['school']}", f"- 시트 기존 비고: {meta['sheet_note'] or '(빈칸)'}"]
    if s.get('notes'): L.append(f"- 1단계 메모: {s['notes'][:600]}")
    for p in s.get('press_sites', []):
        L.append(f"- 학내 언론 웹: {p.get('name')} {p.get('url')} (최신 {p.get('latest_article_date')}) 선거 기사: {', '.join(p.get('election_article_urls') or []) or '-'}")
    for fct in s.get('facts', []):
        L.append(f"- 1단계 사실: [{fct.get('date')}] {fct.get('text')} ({fct.get('source')})")
    L.append('\n## 네이버 뉴스·웹문서(기간 2026-11-01~30, 제목·요약 일부)')
    items = news.get(row, [])
    for it in items[:25]: L.append(f"- {it['title'][:200]} | {it['url']}")
    if not items: L.append('- 없음')
    L.append('\n## 인스타그램 계정(표시 이름으로 학교 확인된 것)')
    keep = [a for a in acc.get(str(row), []) if a['role'] and not re.search(r'ERICA|세종캠|국제캠|글로벌캠|천안|대학원|미래캠|안성|동서울', a.get('name', ''))]
    for a in keep:
        h = a['handle']; pf = f'{base}/igdata/{h}/profile.json'
        d = json.load(open(pf)) if os.path.exists(pf) else {}
        L.append(f"\n### @{h} — 역할 추정: {a['role'] or '?'} | {a['header'][:160]}")
        for r in d.get('recent', []):
            txt = ''
            if r.get('file'):
                tf = r['file'][:-4] + '.txt'
                if os.path.exists(tf): txt = clean(open(tf, encoding='utf-8', errors='replace').read())
            hit = sorted(set(KW.findall(txt)))
            L.append(f"- [{r['taken_kst']}] {r['url']}{' (정사각 크롭: 위아래 일부 잘림)' if r.get('cropped') else ''} | 이미지 {r.get('file')} | 선거 낱말: {', '.join(hit) if hit else '없음'}")
            if txt and hit: L.append('  OCR: ' + txt[:700].replace('\n', ' / '))
    if not keep: L.append('- 확인된 계정 없음')
    open(f"{base}/dossiers/{row:02d}_{re.sub(r'[()/ ]', '', meta['school'])}.md", 'w').write('\n'.join(L) + '\n')
print('자료집', len(schools))
