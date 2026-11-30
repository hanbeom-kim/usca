"""네이버 뉴스·웹문서에서 2026-11 학교별 총학생회 선거 기사 후보를 모은다.
python3 -I naver_news.py <batches.json> <out.json> [행...]
"""
import json, re, sys, time, html, urllib.parse, urllib.request
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36'
KW = re.compile(r'총학|선거|학생회|당선|투표|선본|비대위|비상대책|무산|후보')
def fetch(url):
    req = urllib.request.Request(url, headers={'User-Agent': UA, 'Accept-Language': 'ko-KR,ko;q=0.9'})
    try: return urllib.request.urlopen(req, timeout=20).read().decode('utf-8', 'replace')
    except Exception: return ''
def links(h):
    out = []; seen = set()
    for m in re.finditer(r'<a[^>]+href="(https?://[^"]+)"[^>]*>(.*?)</a>', h, re.S):
        url = html.unescape(m.group(1)); t = html.unescape(re.sub(r'<[^>]+>', '', m.group(2))).replace('새 창 열림', '').strip()
        if len(t) < 12 or re.search(r'naver\.(com|net)|navercorp|pstatic', url) or not KW.search(t): continue
        key = url.split('#')[0]
        if key in seen: continue
        seen.add(key); out.append({'title': t[:300], 'url': key})
    return out
batches = json.load(open(sys.argv[1])); rows = {x['row']: x['school'] for v in batches.values() for x in v}
want = [int(a) for a in sys.argv[3:]] or sorted(rows)
try: res = json.load(open(sys.argv[2]))
except Exception: res = {}
for r in want:
    if str(r) in res: continue
    full = re.sub(r'\(.*?\)', '', rows[r]).strip(); sh = full.replace('대학교', '대').replace('여자대', '여대').replace('대학', '대')
    items = []; seen = set()
    for q in (f'{sh} 총학생회 선거', f'{full} 총학생회 당선', f'{sh} 총학 선본'):
        for w in ('news', 'web'):
            u = f'https://search.naver.com/search.naver?where={w}&query={urllib.parse.quote(q)}&sort=1&nso=so:dd,p:from20261101to20261130'
            for it in links(fetch(u)):
                if it['url'] not in seen:
                    seen.add(it['url']); it['q'] = f'{w}:{q}'; items.append(it)
            time.sleep(2.5)
    res[str(r)] = {'school': rows[r], 'items': items[:40]}
    json.dump(res, open(sys.argv[2], 'w'), ensure_ascii=False, indent=1)
    print(r, rows[r], len(items), flush=True)
