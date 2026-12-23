# usage: python3 -I part.py "주소|시작 문구|글자 수" ...  기사 본문을 시작 문구부터 병렬로 읽는다
import urllib.request,re,html,sys
from concurrent.futures import ThreadPoolExecutor as P
def g(a):
    u,k,n=a.split('|')
    for _ in 1,2:
        try:
            t=urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":"Mozilla/5.0"}),timeout=12).read().decode('utf8','ignore')
            t=html.unescape(re.sub(r'\s+',' ',re.sub(r'<[^>]+>',' ',re.sub(r'<(script|style).*?</\1>','',t,flags=re.S))))
            i=max(0,t.find(k)); return '## '+u+'\n'+t[i:i+int(n)]
        except Exception as e: r=e
    return f'## {u}\n실패 {r}'
for r in P(6).map(g,sys.argv[1:]): print(r,'\n')
