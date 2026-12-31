"""data.json 의 현장 기록에서 화면용 값을 뽑는다: 시각별 인원, 단계별 시각, 안건별 표 수. 직접 적은 값이 있으면 그것이 먼저다."""
import re,zlib
from datetime import date,timedelta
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
def near(g,ref,upto=None):
    """달 없이 적은 날(31일)을 ref에 가장 가까운 날짜로. upto보다 뒤의 날은 고르지 않는다"""
    C=[]
    for k in (-1,0,1):
        y,m=divmod(ref.year*12+ref.month-1+k,12)
        try: C.append(date(y,m+1,g))
        except ValueError: pass  # 2월 30일처럼 없는 날
    C=[c for c in C if upto is None or c<=upto] or C
    return min(C,key=lambda c:abs((c-ref).days)) if C else None
UPD=None  # 갱신한 날. build.py가 넣는다. 현장 기록은 이보다 뒤일 수 없다
def whenday(w,upd):
    """학교 when과 일정 when의 날짜. 달을 적지 않았으면 12월이다(12일까지는 1월). 2027년부터는 달을 적는다"""
    if '오늘' in w: return upd
    m=re.search(r'(?:(\d+)월 )?(\d+)일',w)
    if not m: return None
    g=int(m[2]); mo=int(m[1]) if m[1] else 1 if g<13 else 12
    try: return date(2026 if mo>6 else 2027,mo,g)
    except ValueError: return None
def minute(t,d0,ahead=False):
    """'22일 18:41' → 총회 날짜 0시부터의 분. 총회 날짜에 가장 가까운 달로 읽는다. 앞으로 올 시각이면 ahead"""
    m=re.fullmatch(r'(\d+)일 (\d\d):(\d\d)',t)
    d=m and near(int(m[1]),d0,None if ahead else UPD)
    return (d-d0).days*1440+int(m[2])*60+int(m[3]) if d else None
def vote(v):
    g=lambda k:(lambda m:N(m[1]) if m else None)(re.search(k+r'(?:은|이|표가)? ?([\d,]+)(?![\d.,]*%)',v))
    y=g('찬성'); return None if y is None else {'y':y,'n':g('반대'),'a':g('기권'),'x':g('무효')}
# 안건 이름에서 그 안건만의 말. '탄핵', '결의', '후속'처럼 어느 안건에나 나오는 말로는 짝짓지 않는다
_G=re.compile(r'(안건|결의안|결의문|결의|탄핵소추안|탄핵소추|탄핵|후속|대응|조치|행동|총회|재개|공식|표결|채택|구성|안)$')
def keys(t):
    if '규탄' in t: return ['규탄']
    if re.search('위임|위탁',t): return ['위임','위탁']
    k=[]
    for w in t.split():
        while (x:=_G.sub('',w))!=w: w=x
        if len(w)>1: k.append(w)
    return k
def quorum(s):
    q=(s.get('live') or {}).get('quorum'); q=q if isinstance(q,int) else s.get('quorum'); return q if isinstance(q,int) else None
def school(s):
    s.setdefault('id','u%x'%(zlib.crc32(s['name'].encode())&0xffffff)); L=s.get('live')
    if not L or not L.get('date'): return
    d0=date.fromisoformat(L['date']); lg=sorted((x for x in L.get('log') or [] if minute(x['t'],d0) is not None),key=lambda x:minute(x['t'],d0))
    L['log']=lg[::-1]+[x for x in L.get('log') or [] if minute(x['t'],d0) is None]
    P=[];M={};p1=None
    if L.get('start'): h,m=map(int,L['start'].split(':')); M['s']=h*60+m
    for x in lg:
        t,v=minute(x['t'],d0),x['v']; n=x['n'] if 'n' in x else count(v)
        w=vote(v) if re.search(r'(가결|부결)(했|됐|하고)',v) else None
        if n is None and 'n' not in x and w and (w['n'] is not None or w['a'] is not None): n=sum(z or 0 for z in w.values())  # 찬성표만 알면 참석 인원이 아니다(서면동의가 섞인 학교도 있다)
        if 'q' not in M and re.search(r'정족수.{0,14}(채웠|채워|넘어섰|넘겼)|정족수.{0,14}넘겨 (\d+시 \d+분 )?(개회|개의|총회|회의)|성립했|총회 성립은',v) and not re.search(r'절반|못|다시|글|%',v): M['q']=t
        if n is None and M.get('q')==t and 'n' not in x: n=quorum(s)
        u=1 if '미확인' in v else 0
        if n is not None:
            if P and P[-1][0]==t and P[-1][2]==u: P.pop()  # 같은 시각이면 나중에 적은 수
            P.append([t,n,u])
        if 'o' not in M and re.search(r'(개의|개회)(를|을)? ?(했|해 |선언|선포)|채워 총회를 열었',v) and not re.search(r'아직|보도|글이|전해',v): M['o']=t
        if 'p' not in M and re.search(r'(규탄|결의안|결의문)[^.]{0,75}가결(했|됐|하고)',v) and not re.search(r'보도|전해|글이',v): M['p']=t
        if p1 is None and re.search(r'입장문[^.]{0,75}(가결|채택)(했|됐|하고)',v) and not re.search(r'보도|전해|글이',v): p1=t
    if 'p' not in M and p1 is not None: M['p']=p1  # 규탄안이 따로 없고 입장문만 가결한 학교
    if re.fullmatch(r'\d\d:\d\d',L.get('closed') or ''):
        h,m=map(int,L['closed'].split(':')); c=h*60+m; b=max([M.get('s',0)]+[minute(x['t'],d0) for x in lg if '폐회' not in x['v']][-1:])
        while c<b-5: c+=1440
        M['c']=c
    M.update({k:minute(v,d0) for k,v in (L.get('marks') or {}).items()})
    R=[(x,vote(x['v'])) for x in lg if re.search(r'(가결|부결)(했|됐|하고)',x['v'])]; R=[(x,w) for x,w in R if w]
    # 다른 안건에 이미 적힌 표는 후보에서 뺀다. 안 빼면 표 수를 모르는 안건에 남의 표가 붙는다(24일 제주대에서 두 번 그랬다)
    ky=lambda w:(w.get('y'),w.get('n') or 0,w.get('a') or 0); tk={ky(g['votes']) for g in L.get('agenda') or [] if g.get('votes')}; R=[(x,w) for x,w in R if ky(w) not in tk]
    for i,g in enumerate(L.get('agenda') or []):
        if g['s'] in ('가결','부결') and 'votes' not in g:
            ks=keys(g['t']); hit=next((w for x,w in R if any(k in x['v'] for k in ks) and not re.search('대표자회의|운영위원회가',x['v']) and not w.get('u')),None)  # 말이 맞지 않으면 비워 둔다. 순서로 짐작하지 않는다
            if hit: hit['u']=1; g['votes']={a:b for a,b in hit.items() if a!='u'}
    if P: L['pts']=P
    if L.get('split'):  # 캠퍼스마다 따로 채워야 하는 학교: 가장 늦은 캠퍼스별 인원
        for x in lg[::-1]:
            g=[re.search(re.escape(k)+r' ?([\d,]+)명',x['v']) for k in L['split']]
            if all(g): L['parts']=[{'k':k,'n':N(m[1]),'q':q} for (k,q),m in zip(L['split'].items(),g)]; L['partsAt']=x['t'].split(' ')[1]; break
    L['mk']=M
    # 폐회했다가 다시 연 총회: 그 사이는 사람이 모여 있던 때가 아니다. 띠를 비우고 합계에서도 뺀다. 잘못 읽히면 live.gaps:[["23일 22:30","24일 03:49"]]로 적는다
    if L.get('gaps'): G=[[minute(a,d0),minute(b,d0)] for a,b in L['gaps']]
    else:
        G=[];c0=z0=None
        for x in lg:
            t,v=minute(x['t'],d0),x['v']
            if re.search(r'폐회(했|를 선언|를 선포)',v) and '앞선' not in v: c0=t if c0 is None else c0
            elif re.search(r'(총회|회의)를 (다시 열었|재개했)',v):
                if c0 is not None: G.append([c0,t])
                elif z0 is not None and t-z0>120: G.append([z0,t])  # 두 시간 넘는 정회도 비운다
                c0=z0=None
            elif re.search(r'정회했',v): z0=t if z0 is None else z0
            elif '정회를 마쳤' in v: z0=None
        # 정회하거나 해산한 뒤 다른 시각에 다시 소집한 총회(live.start가 새 소집 시각이다): 그 사이도 비운다. 안 비우면 흩어진 사람을 합계에 넣는다
        s0=M.get('s')
        if s0 is not None and P and P[0][0]<s0-60:
            br=[minute(x['t'],d0) for x in lg if re.search(r'정회(했|하고)|해산했|산회했|보류했|폐회했',x['v'])]; br=[t for t in br if t<s0]
            e0=max(br) if br else max(p[0] for p in P if p[0]<s0)+5 if P[0][0]<s0-180 else None
            if e0 is not None and s0-e0>30 and not any(a<s0 and b>e0 for a,b in G): G=sorted(G+[[e0,s0]])
        if L.get('resume') and z0 is not None: L['pz']=z0  # 지금 정회 중이면 띠를 정회한 시각에서 멈춘다
    if G: L['gp']=G
    if lg: L['lt']=minute(lg[-1]['t'],d0)  # 마지막 현장 기록
    if L.get('resume'): L['rt']=minute(L['resume'],d0,True)

# ── 소식의 갈래와 시각 ──────────────────────────────────────────
# 시간 순서로만 쌓인 소식을 한 가지 일마다 이어 읽게 한다. 분야(cat)마다 갈 수 있는 갈래가 정해져 있고, 제목에서 먼저 나온 말이 갈래를 정한다.
# 틀리면 항목에 "th":"court"처럼 적어 바로잡는다
THREADS=[('campus','학생총회'),('univ','대학가 다른 소식'),('rally','총궐기와 공동행동'),('pro','탄핵 찬성 쪽'),('court','헌재 심판'),('judge','법원과 판사'),('gov','여당과 대통령실'),('opp','야당'),('press','언론과 커뮤니티')]
_T={'pro':r'파면 촉구|파면을 촉구|탄핵 찬성|인용 촉구|인용 지지|찬성 시국선언|찬성 모임|촛불행동|최혁진',
 'rally':r'총궐기|공동행동|신촌|행진|시국대회|공동 시국선언|집회 발언|연세로|집회 대학생',
 'court':r'헌재|소추단|증인|재판관|대리인단|답변서|대법원장 측|가처분|권한쟁의|국회 측',
 'judge':r'판사|(?<!대)법관|법원|지법|고법',
 'gov':r'민주당|여당|이언주|박지현|곽상언|유인태|박주민|윤준병|박지원|정대철|의총|김민석|김영진|김용만|한병도|양부남|김상욱|서영교|민주연구원|청와대|대통령|민주노총',
 'opp':r'국민의힘|장동혁|한동훈|오세훈|이준석|나경원|정의당|노동당|조정훈|안철수|주호영|정점식|필리버스터|김태규|홍준표|시의원|반대 집회|본회의|여야'}
_C={'대학가':('pro','rally'),'정치권':('pro','rally','gov','opp','court'),'법조·헌재':('pro','rally','court','judge'),'정부·경찰':('rally','gov'),'학계':('pro',),'언론':(),'커뮤니티':('pro',)}
_Z={'정치권':'gov','법조·헌재':'court','언론':'press','커뮤니티':'press'}
# 대학 소식은 총회의 소집·진행·결과와 그 밖의 것으로 나눈다
def _K(i):
    return 'campus' if re.search(r'총회|가결|부결|무산|정족수|개회|개의|폐회|정회|소집|위임안|결의안|결의 |연서|투표|표결',i['title']) else 'univ'
def thread(i):
    if i.get('th') not in (None,'campus'): return i['th']
    if i.get('th')=='campus': return _K(i)
    c=_C[i['cat']]
    for t in ('pro','rally'):
        if t in c and re.search(_T[t],i['title']): return t
    hit=[(m.start(),t) for t in c for m in [re.search(_T[t],i['title'])] if m]
    if hit: return min(hit)[1]
    if i['cat'] in _Z: return _Z[i['cat']]
    return _K(i)
def stamp(i,label,rd):
    """항목 시각을 'YYYY-MM-DD HH:MM'으로. 시각이 없으면 날짜만. rd는 그 구간의 날짜"""
    m=re.match(r'(?:(\d+)일자?)?\s*(\d\d:\d\d)?',str(i['time'])); lab=re.match(r'(\d+)일 (?:\d+~)?(\d+)시',label)
    d=near(int(m[1]),rd,rd) if m[1] else rd
    if not m[1] and m[2] and lab and int(m[2][:2])>int(lab[2])+3: d-=timedelta(1)  # 24일 00시 구간의 23:55는 전날이다
    return d.isoformat()+(' '+m[2] if m[2] else '')
def news(D):
    u=rd=date.fromisoformat(D['updated'][:10])
    for r in D['rounds']:  # 구간 이름에는 달이 없다. 최근 것부터 내려가며 바로 앞 구간에 가장 가까운 날로 읽는다
        m=re.match(r'(?:\d+~)?(\d+)일',r['label'])
        if m: rd=near(int(m[1]),rd,u)
        r['d']=rd.isoformat()
        for i in r['items']: i['th']=thread(i); i['at']=stamp(i,r['label'],rd)
    D['threads']=[{'k':k,'t':t} for k,t in THREADS]
def event(x):
    """집회 현장 기록에서 주최 측이 밝힌 인원을 시각별로 뽑는다"""
    d0=date.fromisoformat(x['date']); P={}
    for g in x.get('log') or []:
        m=re.search(r'주최 측.{0,24}?([\d,]{3,})명',g['v'])
        if not m: continue
        w=re.search(r'(\d{1,2})시(?: (\d{1,2})분)? 기준',g['v']); t=int(w[1])*60+int(w[2] or 0) if w else minute(g['t'],d0)
        P[t]=N(m[1])
    x['pts']=[[t,P[t]] for t in sorted(P)]
