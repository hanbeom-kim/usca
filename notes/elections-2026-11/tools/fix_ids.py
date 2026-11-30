"""profile.json의 잘못 읽힌 20자리 미디어 ID를 바로잡는다: python3 -I fix_ids.py <igdata>"""
import json, glob, sys, os, datetime
A = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_'
def dec(s):
    n = 0
    for ch in s: n = n * 64 + A.index(ch)
    return n
def enc(n):
    s = ''
    while n > 0: n, r = divmod(n, 64); s = A[r] + s
    return s
def kst(mid):
    ms = (mid >> 23) + 1314220021721
    return (datetime.datetime(1970, 1, 1) + datetime.timedelta(milliseconds=ms) + datetime.timedelta(hours=9)).strftime('%Y-%m-%d %H:%M')
fixed = 0
for pf in glob.glob(f'{sys.argv[1]}/*/profile.json'):
    d = json.load(open(pf)); ch = False
    for r in d.get('recent', []):
        mid = dec(r['shortcode'])
        if len(str(mid)) >= 20:
            mid = int(str(mid)[:19]); r['shortcode'] = enc(mid); r['taken_kst'] = kst(mid)
            r['url'] = f"https://www.instagram.com/p/{r['shortcode']}/"; r['id_fixed'] = True; ch = True; fixed += 1
    if ch:
        d['recent'].sort(key=lambda x: x['taken_kst'], reverse=True); json.dump(d, open(pf, 'w'), ensure_ascii=False, indent=1)
print('고친 게시물', fixed)
