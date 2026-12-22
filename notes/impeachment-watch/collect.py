#!/usr/bin/env python3
"""대법원장 탄핵소추 대학가 동향 수집기.
  collect.py new            지난 실행 뒤 새로 뜬 기사 제목·커뮤니티 글만 출력(state/seen.json 갱신)
  collect.py new --peek     seen.json을 갱신하지 않고 출력
  collect.py read "검색어1" "검색어2" ...  검색어마다 네이버 뉴스(최근 1일) 1건의 본문을 병렬로 읽어 출력
  collect.py brief          사용자의 챗GPT 브리핑 사이트에서 지난번 뒤 바뀐 줄과 출처 링크만 출력
  collect.py live           오늘 총회(결과가 안 나온 학교)의 최근 기사 제목, 참석 인원 문장, 유튜브 생중계 목록
  collect.py quotes         data.json의 “ ” 인용이 출처 기사에 글자 그대로 있는지 대조(띄어쓰기 무시)
"""
import sys,re,json,html,os,urllib.request,urllib.parse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime,timezone,timedelta
from email.utils import parsedate_to_datetime
K=timezone(timedelta(hours=9)); H=os.path.dirname(os.path.abspath(__file__)); S=os.path.join(H,'state','seen.json')
Q=['조희대 탄핵 학생총회','조희대 탄핵 총학생회','조희대 탄핵 시국선언','조희대 탄핵 대학생','대학생 총궐기 국회 행진','조희대 탄핵 헌법재판소','조희대 탄핵 민주당','조희대 탄핵 국민의힘','조희대 탄핵 청와대','조희대 탄핵 교수','조희대 탄핵 판사회의','조희대 탄핵 사설','조희대 탄핵 여론조사','조희대']
def get(u,t=12):
    r=urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/126 Safari/537.36','Accept-Language':'ko'})
    return urllib.request.urlopen(r,timeout=t).read().decode('utf8','replace')
def txt(s): return re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',s))).strip()
def key(t): return re.sub(r'[^0-9A-Za-z가-힣]','',re.sub(r' - [^-]+$','',t))[:40]
def gnews(q):
    try: x=get('https://news.google.com/rss/search?q='+urllib.parse.quote(q+' when:1d')+'&hl=ko&gl=KR&ceid=KR:ko')
    except Exception as e: return [('ERR',q,str(e))]
    return [(parsedate_to_datetime(re.search('<pubDate>(.*?)</pubDate>',i)[1]).astimezone(K).strftime('%m-%d %H:%M'),html.unescape(re.search('<title>(.*?)</title>',i,re.S)[1]),'') for i in re.findall(r'<item>(.*?)</item>',x,re.S)]
def dc(p):
    try: x=get('https://search.dcinside.com/post/p/%d/sort/latest/q/.EC.A1.B0.ED.9D.AC.EB.8C.80'%p)
    except Exception as e: return [('ERR','dc',str(e))]
    return [(d[5:].replace('.','-'),'[디시 %s] %s | %s'%(txt(g),txt(t),txt(b)[:90]),u) for u,t,b,g,d in re.findall(r'<a href="([^"]+)" target="_blank" class="tit_txt">(.*?)</a>\s*<p class="link_dsc_txt">(.*?)</p>.*?class="sub_txt">(.*?)</a><span class="date_time">(.*?)</span>',x,re.S)]
def clien(_):
    try: x=get('https://www.clien.net/service/search?q=%EC%A1%B0%ED%9D%AC%EB%8C%80&sort=recency')
    except Exception as e: return [('ERR','clien',str(e))]
    o=[]
    for b in x.split('data-role="list-row"')[1:]:
        t=re.search(r'data-role="list-title-text" title="([^"]*)"',b);u=re.search(r'href="(/service/board/[^"?]+)',b);d=re.search(r'class="timestamp">([^<]+)',b);c=re.search(r'data-comment-count=(\d+)',b);h=re.search(r'class="hit">([^<]+)',b)
        if t and u and d:o.append((d[1][5:16],'[클리앙 조회 %s 댓글 %s] %s'%(h[1] if h else '?',c[1] if c else '?',html.unescape(t[1])),'https://www.clien.net'+u[1]))
    return o
def new(peek):
    seen=set(json.load(open(S))) if os.path.exists(S) else set()
    with ThreadPoolExecutor(6) as ex: N=[y for l in ex.map(gnews,Q) for y in l]; C=[y for l in ex.map(dc,(1,2,3)) for y in l]+clien(0)
    for name,L in (('뉴스',N),('커뮤니티',C)):
        out={}
        for d,t,u in L:
            k=key(t)
            if d=='ERR': print('수집 오류:',t,u); continue
            if k and k not in seen and k not in out: out[k]=(d,t,u)
        print('## %s 새 항목 %d건'%(name,len(out)))
        L2=sorted(out.values()); cap=110 if name=='뉴스' else 45
        if len(L2)>cap: print('(최신 %d건만 표시)'%cap)
        for d,t,u in L2[-cap:]: print(d,t[:110],u)
        seen|=set(out)
    if not peek:
        os.makedirs(os.path.dirname(S),exist_ok=True); json.dump(sorted(seen),open(S,'w'),ensure_ascii=False,indent=0)
def body(u,cut=1800):
    x=get(u,8); g=lambda p:(re.search(p,x,re.S) or [0,''])[1]
    t=txt(g(r'<h2 id="title_area"[^>]*>(.*?)</h2>')) or html.unescape(g(r'og:title" content="([^"]*)"')); m=html.unescape(g(r'og:article:author" content="([^"|]*)')); d=g(r'data-date-time="([^"]*)"'); o=html.unescape(g(r'<a href="([^"]*)"[^>]*media_end_head_origin_link'))
    i=x.find('<article id="dic_area"'); b=txt(x[i:x.find('</article>',i)]) if i>0 else ''
    return '### %s | %s | %s\n%s %s\n%s\n'%(t,m.strip(),d,u,o,b[:cut])
def one(q):
    for _ in (1,2):
        try:
            x=get('https://search.naver.com/search.naver?ssc=tab.news.all&sort=0&pd=4&query='+urllib.parse.quote(q),8)
            L=re.findall(r'https://n\.news\.naver\.com/mnews/article/\d+/\d+',x)
            return body(L[0]) if L else '### 결과 없음: '+q
        except Exception as e: err=e
    return '### 실패 %s %s'%(q,err)
def brief():
    B=os.path.join(H,'state','brief_seen.json'); seen=set(json.load(open(B))) if os.path.exists(B) else set()
    x=re.sub(r'<script.*?</script>|<style.*?</style>',' ',get('https://campus-briefing-261222.hanbumbsup.chatgpt.site/',20),flags=re.S)
    x=re.sub(r'<a [^>]*href="(https?://[^"]+)"[^>]*>(.*?)</a>',lambda m:'\n[%s] %s\n'%(txt(m[2]),m[1]),x,flags=re.S)
    L=[txt(l) for l in re.sub(r'</?(?:p|div|li|h\d|section|article|time|button)\b[^>]*>','\n',x).split('\n')]
    N=[l for l in dict.fromkeys(L) if len(l)>7 and l not in seen]
    print('## 챗GPT 브리핑 새 줄 %d개'%len(N)); print('\n'.join(l[:400] for l in N[:80]))
    json.dump(sorted(seen|set(L)),open(B,'w'),ensure_ascii=False,indent=0)
def live():
    D=json.load(open(os.path.join(H,'data.json'),encoding='utf8')); t=datetime.now(K).strftime('%Y-%m-%d')
    N=[x['name'].split(' ')[0] for x in D['schools'] if (x.get('live') or {}).get('date')==t and x['live']['step'] not in ('가결','부결','무산')]
    if not N: print('오늘 남은 총회 없음'); return
    def g(q):
        try: x=get('https://news.google.com/rss/search?q='+urllib.parse.quote(q+' 학생총회 when:3h')+'&hl=ko&gl=KR&ceid=KR:ko',10)
        except Exception as e: return '## %s 구글 뉴스 실패 %s'%(q,e)
        L=sorted((parsedate_to_datetime(re.search('<pubDate>(.*?)</pubDate>',i)[1]).astimezone(K).strftime('%H:%M'),html.unescape(re.search('<title>(.*?)</title>',i,re.S)[1])) for i in re.findall(r'<item>(.*?)</item>',x,re.S))
        L=[z for z in L if q[:2] in z[1]] or L[-3:]
        return '## %s 제목\n'%q+'\n'.join('%s %s'%z for z in L[-6:])
    def lst(a):
        for t in (9,14):
            try: return re.findall(r'https://n\.news\.naver\.com/mnews/article/\d+/\d+',get('https://search.naver.com/search.naver?ssc=tab.news.all&sort=1&pd=4&start=%d&query=%s'%(a[1],urllib.parse.quote(a[0])),t))
            except Exception: pass
        return []
    def rd(l):
        try: return l,body(l,9000).split('\n')
        except Exception: return None
    def nv(_):
        with ThreadPoolExecutor(2) as e2: U=list(dict.fromkeys(l for z in e2.map(lst,[('학생총회 정족수',1),('학생총회 참석 인원',1)]) for l in z))
        with ThreadPoolExecutor(6) as e2: A=[z for z in e2.map(rd,U[:20]) if z]
        o=['## 네이버 최신 기사 %d건에서 인원·단계 문장'%len(A)]; seen=set()
        for q in N:
            for l,h in A:
                m=[z.strip() for z in re.split(r'(?<=[다요])[.?]\s',h[2]) if q[:2] in z and re.search(r'\d명|정족수|개회|개의|표결|가결|부결|무산',z)]
                m=[z for z in m if not (re.sub(r'\W','',z)[:50] in seen or seen.add(re.sub(r'\W','',z)[:50]))]
                if m: o.append('[%s] %s %s\n   %s'%(q,h[0][4:],l,' / '.join(m)[:460]))
        return '\n'.join(o)
    def y(_):
        try:
            x=get('https://www.youtube.com/results?search_query='+urllib.parse.quote('학생총회')+'&sp=EgJAAQ%253D%253D&hl=ko&gl=KR',14); o=[]
            def w(j):
                if isinstance(j,dict):
                    if 'videoRenderer' in j: o.append(j['videoRenderer'])
                    for v in j.values(): w(v)
                elif isinstance(j,list):
                    for v in j: w(v)
            w(json.loads(re.search(r'ytInitialData\s*=\s*(\{.*?\});</script>',x,re.S)[1])); T=lambda v:''.join(z['text'] for z in (v or {}).get('runs',[]))
            return '## 유튜브 생중계\n'+'\n'.join('%s | %s | %s'%(v['videoId'],T(v.get('ownerText')),T(v.get('title'))[:80]) for v in o[:25])
        except Exception as e: return '## 유튜브 실패 %s (다시 부르지 않는다)'%e
    with ThreadPoolExecutor(6) as ex:
        for z in ex.map(lambda f:f[0](f[1]),[(y,0),(nv,0)]+[(g,q) for q in N]): print(z)
def quotes():
    D=json.load(open(os.path.join(H,'data.json'),encoding='utf8')); n=lambda t:re.sub(r'[\s“”‘’"\'.,·]','',t)
    L=[(q,i['url']) for r in D['rounds'] for i in r['items'] for q in re.findall('“([^”]+)”',i.get('title','')+' '+i['text'])]
    def page(u):
        for _ in (1,2):
            try: return n(txt(get(u,8)))
            except Exception as e: err=e
        return None
    U=list(dict.fromkeys(u for _,u in L))
    with ThreadPoolExecutor(6) as ex: P=dict(zip(U,ex.map(page,U)))
    bad=[(('확인 불가' if P[u] is None else '원문에 없음'),q,u) for q,u in L if P[u] is None or n(q) not in P[u]]
    print('인용 %d건 중 문제 %d건'%(len(L),len(bad)))
    for b in bad: print(*b,sep=' | ')
    A=''.join(p for p in P.values() if p)
    for q in re.findall('“([^”]+)”',' '.join([x['v'] if isinstance(x,dict) else x for x in D['summary']+D['checks']])):
        if n(q) not in A: print('요약·확인란 인용이 출처들에 없음 |',q)
if __name__=='__main__':
    a=sys.argv
    if a[1]=='new': new('--peek' in a)
    elif a[1]=='brief': brief()
    elif a[1]=='live': live()
    elif a[1]=='quotes': quotes()
    else:
        with ThreadPoolExecutor(6) as ex:
            for r in ex.map(one,a[2:]): print(r)
