"""네이버·다음 검색 결과에서 학교별 인스타그램 handle 후보를 모은다.
python3 -I discover.py <batches.json> <out.json> [행 번호들...]
"""
import json, re, sys, time, urllib.parse, urllib.request, collections
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36'
SKIP = {'p', 'reel', 'reels', 'explore', 'accounts', 'stories', 'tv', 'direct', 'about', 'developer', 'legal', 'instagram', 'web', 'static', 'embed', 'share', 'ar', 'help', 'privacy'}
def short(name):
    n = re.sub(r'\(.*?\)', '', name).strip()
    s = n.replace('대학교', '대').replace('여자대', '여대').replace('대학', '대')
    return n, s
def fetch(url):
    req = urllib.request.Request(url, headers={'User-Agent': UA, 'Accept-Language': 'ko-KR,ko;q=0.9'})
    try:
        return urllib.request.urlopen(req, timeout=20).read().decode('utf-8', 'replace')
    except Exception as e:
        return ''
def handles(html):
    out = collections.Counter()
    for h in re.findall(r'instagram\.com/(?:_u/)?([A-Za-z0-9_.]{2,30})', html):
        h = h.strip('.').lower()
        if h and h not in SKIP and not h.startswith('explore'):
            out[h] += 1
    return out
batches = json.load(open(sys.argv[1]))
rows = {x['row']: x['school'] for v in batches.values() for x in v}
want = [int(a) for a in sys.argv[3:]] or sorted(rows)
res = {}
try:
    res = json.load(open(sys.argv[2]))
except Exception:
    pass
for r in want:
    if str(r) in res: continue
    full, sh = short(rows[r])
    qs = [f'{full} 총학생회 인스타그램', f'{sh} 총학 인스타', f'{sh} 선관위 인스타그램', f'{full} 학보 인스타그램']
    cand = collections.Counter(); src = collections.defaultdict(set)
    for q in qs:
        for eng, url in (('naver', 'https://search.naver.com/search.naver?query='), ('daum', 'https://search.daum.net/search?w=tot&q=')):
            c = handles(fetch(url + urllib.parse.quote(q)))
            for h, n in c.items():
                cand[h] += n; src[h].add(f'{eng}:{q}')
            time.sleep(0.8)
    res[str(r)] = {'school': rows[r], 'candidates': [{'handle': h, 'hits': n, 'queries': sorted(src[h])[:4]} for h, n in cand.most_common(25)]}
    json.dump(res, open(sys.argv[2], 'w'), ensure_ascii=False, indent=1)
    print(r, rows[r], ' '.join(f'{h}({n})' for h, n in cand.most_common(12)), flush=True)
