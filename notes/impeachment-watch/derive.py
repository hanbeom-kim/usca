"""data.json 의 현장 기록에서 화면용 값을 뽑는다: 시각별 인원, 단계별 시각, 안건별 표 수. 직접 적은 값이 있으면 그것이 먼저다."""
import re,zlib
from datetime import date
N=lambda s:int(s.replace(',',''))
# 지금 인원이 아닌 숫자: 정족수, 남은 인원, 넘거나 모자란 수, 드나든 수, 서면동의, 표 수
SKIP_B=re.compile(r'(정족수|정족수는|정족수인|정족수까지|정족수에|서면동의는?|모두|명 중|퇴장으로|전체|재학생|재적|회원)\s*$')
SKIP_A=re.compile(r'^\s*(까지\s+\d|이? ?(남았|부족|모자|적다|더 )|을? ?(기다|못)|이? ?(필요|나갔|들어왔)|을 채|쯤 (남|모자)|\s*(입장|퇴장)[,.]|(의|이)? ?(찬성|반대|기권)|\s*중\b|\s*가운데)')
OK=re.compile(r'참석|모였|모여|모인|자리|입장했|입장해|늘었|줄었|줄어|남아 있|출석|표결을 준비|이다|으로 (정족수|개의|다시)|이 됐다|을 넘(겼|어)|까지|재석|글이|집계|올라왔')
def count(v):
    """한 줄에서 그 시각의 참석 인원을 하나 고른다. 없으면 None"""
    if re.search(r'찬성 [\d,]+|\d명 찬성|배치|예상|누적|포함한 수|함께 올라|밤새 모두',v): return None
    for m in re.finditer(r'([\d,]{2,})\s?(?:여\s?)?명',v):
        b,a=v[:m.start()],v[m.end():]
        if SKIP_B.search(b): continue
        if SKIP_A.match(a): continue
        if OK.search(v): return N(m[1])
    return None
def minute(t,d0):
    """'22일 18:41' → 총회 날짜 0시부터의 분"""
    m=re.fullmatch(r'(\d+)일 (\d\d):(\d\d)',t)
    if not m: return None
    d=int(m[1])-d0.day
    if d<-15: d+=31 if d0.month in (1,3,5,7,8,10,12) else 30
    if d>15: d-=31
    return d*1440+int(m[2])*60+int(m[3])
def vote(v):
    g=lambda k:(lambda m:N(m[1]) if m else None)(re.search(k+r'(?:은|이|표가)? ?([\d,]+)(?![\d.,]*%)',v))
    y=g('찬성'); return None if y is None else {'y':y,'n':g('반대'),'a':g('기권'),'x':g('무효')}
def quorum(s):
    q=(s.get('live') or {}).get('quorum'); q=q if isinstance(q,int) else s.get('quorum'); return q if isinstance(q,int) else None
def school(s):
    s.setdefault('id','u%x'%(zlib.crc32(s['name'].encode())&0xffffff)); L=s.get('live')
    if not L or not L.get('date'): return
    d0=date.fromisoformat(L['date']); lg=sorted((x for x in L.get('log') or [] if minute(x['t'],d0) is not None),key=lambda x:minute(x['t'],d0))
    L['log']=lg[::-1]+[x for x in L.get('log') or [] if minute(x['t'],d0) is None]
    P=[];M={}
    if L.get('start'): h,m=map(int,L['start'].split(':')); M['s']=h*60+m
    for x in lg:
        t,v=minute(x['t'],d0),x['v']; n=x['n'] if 'n' in x else count(v)
        w=vote(v) if re.search(r'(가결|부결)(했|됐|하고)',v) else None
        if n is None and 'n' not in x and w and (w['n'] is not None or w['a'] is not None): n=sum(z or 0 for z in w.values())  # 찬성표만 알면 참석 인원이 아니다(서면동의가 섞인 학교도 있다)
        if 'q' not in M and re.search(r'정족수.{0,14}(채웠|채워|넘어섰|넘겼)|성립했|총회 성립은',v) and not re.search(r'절반|못|다시|글',v): M['q']=t
        if n is None and M.get('q')==t and 'n' not in x: n=quorum(s)
        u=1 if '미확인' in v else 0
        if n is not None:
            if P and P[-1][0]==t and P[-1][2]==u: P.pop()  # 같은 시각이면 나중에 적은 수
            P.append([t,n,u])
        if 'o' not in M and re.search(r'(개의|개회)(를|을)? ?(했|선언|선포)|개의했|개회했|개회를 선포|개의를 선언',v) and '아직' not in v: M['o']=t
        if 'p' not in M and re.search(r'(규탄|결의)[^.]{0,14}(안|안을|안이|문을)?[^.]{0,6}가결(했|됐)',v): M['p']=t
    if re.fullmatch(r'\d\d:\d\d',L.get('closed') or ''):
        h,m=map(int,L['closed'].split(':')); c=h*60+m; b=max([M.get('s',0)]+[minute(x['t'],d0) for x in lg if '폐회' not in x['v']][-1:])
        while c<b-5: c+=1440
        M['c']=c
    M.update({k:minute(v,d0) for k,v in (L.get('marks') or {}).items()})
    R=[(x,vote(x['v'])) for x in lg if re.search(r'(가결|부결)(했|됐|하고)',x['v'])]; R=[(x,w) for x,w in R if w]
    for i,g in enumerate(L.get('agenda') or []):
        if g['s'] in ('가결','부결') and 'votes' not in g:
            k=re.split(r'\s',g['t'])[0]; hit=next((w for x,w in R if k in x['v'] and not w.get('u')),None) or (R[i][1] if i<len(R) else None)
            if hit: hit['u']=1; g['votes']={a:b for a,b in hit.items() if a!='u'}
    if P: L['pts']=P
    if L.get('split'):  # 캠퍼스마다 따로 채워야 하는 학교: 가장 늦은 캠퍼스별 인원
        for x in lg[::-1]:
            g=[re.search(re.escape(k)+r' ?([\d,]+)명',x['v']) for k in L['split']]
            if all(g): L['parts']=[{'k':k,'n':N(m[1]),'q':q} for (k,q),m in zip(L['split'].items(),g)]; L['partsAt']=x['t'].split(' ')[1]; break
    L['mk']=M
