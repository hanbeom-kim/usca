"""네이버 추가 검색(기간 2026-11-01~30): python3 -I naver_q.py "<검색어>" [news|web|all]"""
import sys, re, html, urllib.parse, urllib.request
q = sys.argv[1]; ws = ['news', 'web'] if len(sys.argv) < 3 or sys.argv[2] == 'all' else [sys.argv[2]]
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36'
for w in ws:
    u = f'https://search.naver.com/search.naver?where={w}&query={urllib.parse.quote(q)}&sort=1&nso=so:dd,p:from20261101to20261130'
    try: h = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': UA}), timeout=20).read().decode('utf-8', 'replace')
    except Exception as e: print(w, 'ERROR', e); continue
    seen = set(); n = 0
    for m in re.finditer(r'<a[^>]+href="(https?://[^"]+)"[^>]*>(.*?)</a>', h, re.S):
        url = html.unescape(m.group(1)); t = html.unescape(re.sub(r'<[^>]+>', '', m.group(2))).replace('새 창 열림', '').strip()
        if len(t) < 12 or re.search(r'naver\.(com|net)|navercorp|pstatic', url) or url in seen: continue
        key = q.split()[0][:2]
        if not ((key in t) or ('.ac.kr' in url)) or not re.search(r'총학|선거|학생회|당선|투표|선본|비대위|무산|후보', t + url): continue
        seen.add(url); n += 1
        if n <= 20: print(f'[{w}] {t[:160]} | {url}')
