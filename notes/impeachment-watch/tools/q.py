import sys,re,json
sys.path.insert(0,'/home/user/usca/notes/impeachment-watch'); import collect
from urllib.parse import quote
from concurrent.futures import ThreadPoolExecutor
def f(q):
    o=[]
    try:
        x=collect.get('https://search.daum.net/search?w=news&sort=recency&q='+quote(q),10); d={}
        for m in re.finditer(r'<a[^>]+href="(https?://v\.daum\.net/v/(\d{12})\d+)"[^>]*>(.*?)</a>',x,re.S):
            h=collect.txt(m[3])
            if len(h)>9: d.setdefault((m[2],m[1]),[]).append(h)
        for (t,u),v in sorted(d.items(),reverse=True)[:4]: o.append((t[8:],min(v,key=len)[:80],u,max(v,key=len)[:200]))
    except Exception as e: o.append(('err',str(e),'',''))
    return o
def y(u):
    try:
        x=collect.get(u,10); return [('rss',collect.txt(re.sub(r'<!\[CDATA\[|\]\]>','',t)),'','') for t in re.findall(r'<title>(.*?)</title>',x,re.S) if re.search('서울대|총회|서강|이대|경희|단국',t)][:6]
    except Exception as e: return [('err',str(e),'','')]
Q=sys.argv[1:]
with ThreadPoolExecutor(8) as ex:
    a=ex.map(f,Q); b=ex.map(y,['https://www.yna.co.kr/rss/news.xml','https://newsis.com/RSS/sokbo.xml','https://www.yna.co.kr/rss/society.xml'])
    seen=set()
    for r in [z for l in list(a)+list(b) for z in l]:
        if r[1] not in seen: seen.add(r[1]); print(*r,sep=' | ')
