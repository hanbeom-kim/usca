#!/usr/bin/env python3
"""data.json 검사 → page/index.html 생성. 형식이 틀리면 중단한다."""
from datetime import datetime,timedelta
import importlib.util as _u,json,os,re,sys
H=os.path.dirname(os.path.abspath(__file__)); D=json.load(open(H+'/data.json',encoding='utf8')); E=[]
URL=lambda u:str(u).startswith(('https://','http://dknews.dankook.ac.kr/')) # 단대신문은 https 인증서가 맞지 않아 http만 열린다
CAT={'대학가','정치권','정부·경찰','법조·헌재','학계','언론','커뮤니티'}
ST=['규탄 결의 가결','결의 부결·무산','오늘 총회','총회·투표 확정','소집 절차·검토','성명 발표','결과 미확인']
SIDO={'서울':'서울','인천':'경기·인천','경기':'경기·인천','강원':'강원·충청','충북':'강원·충청','충남':'강원·충청','세종':'강원·충청','대전':'강원·충청','대구':'영남','경북':'영남','경남':'영남','부산':'영남','울산':'영남','전북':'호남','전남':'호남','광주':'호남','제주':'제주'}
if not re.fullmatch(r'\d{4}-\d\d-\d\d \d\d:\d\d',D['updated']): E.append('updated 형식')
for s in D['schools']:  # 끝내 결과를 찾지 못한 총회
    if (s.get('live') or {}).get('step')=='결과 미확인': s['state']='결과 미확인'
for s in D['schools']:
    if s['state'] not in ST: E.append('state: '+s['name'])
    if s.get('sido') not in SIDO: E.append('sido(서울·경기·부산 등 17개 시도): '+s['name'])
    else: s['area']=SIDO[s['sido']]
    if '·' in s['name']: E.append('학교는 한 칸에 하나씩: '+s['name'])
    v=s.get('votes')
    if v and (v.get('total') is None or v.get('yes') is None):  # 가결은 확인됐지만 표 수가 보도되지 않은 학교. 비율로 표 수를 거꾸로 계산해 넣지 않는다
        if v.get('pct') is not None and not (type(v['pct']) in (int,float) and 0<v['pct']<=100): E.append('votes.pct는 보도된 찬성률(0~100)이나 null: '+s['name'])
        if any(v.get(k) is not None for k in ('total','yes','no','abstain','invalid')) and v.get('pct') is not None: E.append('표 수를 일부 알면 pct 대신 아는 수만 적는다: '+s['name'])
    elif v and v.get('pct') is not None: E.append('표 수를 알면 pct는 적지 않는다: '+s['name'])
    elif v and (v['yes']>v['total'] or (None not in (v.get('no'),v.get('abstain')) and v['yes']+v['no']+v['abstain']+(v.get('invalid') or 0)!=v['total'])): E.append('표 합계 불일치: '+s['name'])
    if (s['state']==ST[0])!=bool(v): E.append('가결이면 votes 필요, 아니면 없어야 함: '+s['name'])
_s=_u.spec_from_file_location('derive',H+'/derive.py'); _d=_u.module_from_spec(_s); _s.loader.exec_module(_d)
if E: sys.exit('\n'.join(E))
UP=datetime.strptime(D['updated'],'%Y-%m-%d %H:%M'); _d.UPD=UP.date()
# 기록의 시각에는 달이 없다("31일 23:10"). 총회 날짜에 가장 가까운 달로 읽는다
def at(t,d,ahead=False):
    try: z=datetime.strptime(d,'%Y-%m-%d'); q=_d.minute(t,z.date(),ahead); return z+timedelta(minutes=q) if q is not None else z
    except ValueError: return UP
STEP=['소집 전','참석 집계 중','정족수 충족','개회·토론','표결 중','가결','부결','무산','결과 미확인']; day=D['updated'][:10]
for s in D['schools']:
    l=s.get('live')
    if any(not c.get('name') or not str(c.get('id')).startswith('@') for c in s.get('ch') or []): E.append('ch는 name과 @로 시작하는 id: '+s['name'])
    if s.get('quorum') is not None and type(s['quorum']) is not int: E.append('quorum은 자연수나 null: '+s['name'])
    if len(s.get('qrule') or '')>11: E.append('qrule은 11자 이내: '+s['name'])
    if s['state']=='오늘 총회' and not l: E.append('오늘 총회면 live 필요: '+s['name'])
    if not l: continue
    m=s['name']+' live: '
    for x in l.get('log') or []:
        if not re.fullmatch(r'\d\d일 \d\d:\d\d',str(x.get('t'))) or not 5<=len(x.get('v') or '')<=80 or not x.get('src') or not URL(x.get('url')): E.append(m+'log는 {t:"22일 18:41", v:5~80자, src, url}: '+str(x)[:60])
    if l.get('log'): l['log'].sort(key=lambda x:(at(str(x['t']),l['date']),x['t']),reverse=True); l['asof'],l['src'],l['url']=(l['log'][0][k] for k in ('t','src','url'))
    if not re.fullmatch(r'\d{4}-\d\d-\d\d',l['date']) or not re.fullmatch(r'\d\d:\d\d',l.get('start') or '00:00'): E.append(m+'date·start 형식')
    if l['step'] not in STEP: E.append(m+'step은 '+' / '.join(STEP))
    for k in ('count','quorum'):
        if l.get(k) is not None and (type(l[k]) is not int or l[k]<1): E.append(m+k+'는 자연수나 null')
    if l.get('split') and (any(type(q) is not int or q<1 for q in l['split'].values()) or l.get('quorum') not in (None,sum(l['split'].values()))): E.append(m+'split은 {캠퍼스: 정족수}이고 합이 quorum과 같아야 한다')
    if l.get('count') is not None and l['step'] in STEP[1:5] and not re.fullmatch(r'\d\d:\d\d',str(l.get('countAt'))): E.append(m+'count를 넣으면 몇 시 기준인지 countAt("18:00")도 넣는다')
    for z in [l.get('countBy') or '']+[x['v'] for x in l.get('log') or []]:
        if '중계 화면' in z and '캡처' not in z: E.append(m+'우리는 중계 영상을 보지 못한다. krassemble 숫자는 "현황 사이트", 사용자가 준 사진은 "중계 화면 캡처"로 쓴다: '+z[:40])
    if not l.get('asof') or not l.get('src') or not URL(l.get('url')): E.append(m+'asof·src·url 필요')
    if l['step'] in STEP[1:5] and not l.get('log'): E.append(m+'진행 중이면 log(현장 기록)가 한 줄은 있어야 한다')
    for w in l.get('watch') or []:
        if not w.get('name') or not str(w.get('url')).startswith('https://'): E.append(m+'watch는 name과 https url')
    if (l['step']=='가결')!=bool(s.get('votes')): E.append(m+'가결이면 votes와 state도 함께 바꾼다')
    AG=('대기','설명 중','채택 표결 중','질의응답','토론 중','표결 중','개표 중','가결','부결','철회','폐기'); ag=l.get('agenda') or []; res=[x for x in ag if '규탄' in (x.get('t') or '')]
    if any(not 3<=len(x.get('t') or '')<=14 or x.get('s') not in AG for x in ag): E.append(m+'agenda는 [{t:3~14자 안건 이름, s:'+' / '.join(AG)+'}]')
    if l.get('closed') is not None and not re.fullmatch(r'\d\d:\d\d|시각 미확인',str(l['closed'])): E.append(m+'closed는 폐회 시각 "23:58"이나 "시각 미확인"')
    if l['step'] in ('가결','부결') and not ag: E.append(m+'결의안 결과가 나와도 총회가 끝난 것은 아니다. agenda에 안건별 진행을 넣고, 폐회를 확인했을 때만 closed를 넣는다')
    fin=lambda v:v if v in ('가결','부결') else None
    if res and fin(res[0]['s'])!=fin(l['step']): E.append(m+'agenda의 규탄 결의안과 step이 다르다')
    if l.get('closed') and any(x['s'] in AG[:7] for x in ag): E.append(m+'끝나지 않은 안건이 있는데 closed가 있다')
    rs=None
    if l.get('resume') is not None:  # 정회하고 다시 열기로 한 시각. 그때까지는 새 기록이 없어도 된다
        if not re.fullmatch(r'\d\d일 \d\d:\d\d',str(l['resume'])): E.append(m+'resume은 다시 열 예정 시각 "24일 17:00"')
        elif l.get('closed'): E.append(m+'closed가 있으면 resume을 지운다')
        else: rs=at(l['resume'],l['date'],True)
    if l['step'] in ('가결','부결') and not l.get('closed') and l.get('log'):
        t0=at(l['log'][0]['t'],l['date'])
        if rs: t0=max(t0,rs)
        if (UP-t0).total_seconds()>5400: E.append(m+'결과가 나온 뒤 90분 넘게 새 기록이 없다. 폐회했는지 확인해 closed를 넣는다. 안건이 다 끝났는데 시각을 모르면 "시각 미확인"')
    if l['step'] in ('부결','무산') and s['state']!='결의 부결·무산': E.append(m+'state를 결의 부결·무산으로')
    # 소집 18시간이 지나도 이어지는 총회가 있다(28일 국립목포대·강원대 강릉). 마지막 기록이 6시간 안이면 이어지는 것으로 본다
    lt=l['log'][0]['t'] if l.get('log') else None
    fresh=bool(lt) and 0<=(UP-at(lt,l['date'])).total_seconds()<6*3600
    if l['step'] in STEP[:5]:
        late=l['date']<day and not (rs and rs>UP) and not (l['step'] in STEP[1:5] and (fresh or (UP-datetime.strptime(l['date']+' '+(l.get('start') or '18:00'),'%Y-%m-%d %H:%M')).total_seconds()<18*3600))
        if late: E.append(m+'날짜가 지났고 6시간 넘게 새 기록이 없다. 결과나 새 날짜를 넣는다. 찾아도 결과가 없으면 step을 "결과 미확인"으로 바꾼다')
        elif l['date']<day: s['state']='오늘 총회'
        else: s['state']='오늘 총회' if l['date']==day else '총회·투표 확정'
if len({s['name'] for s in D['schools']})!=len(D['schools']): E.append('대학 중복')
for s in D['schools']:
    if s.get('press') and (not s['press'].get('name') or not URL(s['press'].get('url'))): E.append('press는 학보사 {name,url}: '+s['name'])
for s in D['schools']:
    if s.get('res') and (not 10<=len(s['res'].get('v') or '')<=70 or not s['res'].get('src') or not URL(s['res'].get('url'))): E.append('res는 {v:10~70자(결의문이 든 이유), src, url}: '+s['name'])
    if set((s.get('live') or {}).get('about') or [])-set('qopc'): E.append('live.about은 어림 시각인 단계만 ["q","o","p","c"]: '+s['name'])
IDS={s.get('id') for s in D['schools']}
for x in D.get('asks') or []:
    m='asks "%s": '%x.get('v')
    if x.get('to') not in ('국회','헌재','정부','대학','탄핵 찬성') or not 6<=len(x.get('v') or '')<=24 or not x.get('by'): E.append(m+'to는 국회·헌재·정부·대학·탄핵 찬성, v는 6~24자, by는 한 곳 이상')
    for b in x.get('by') or []:
        if (b.get('id') not in IDS if 'id' in b else not b.get('name')) or not b.get('how') or not b.get('src') or not URL(b.get('url')): E.append(m+'by는 {id(학교) 또는 name, how(결의문·총회 안건·총회 선언문·성명·시국선언·집회·회견), src, url}: '+str(b)[:60])
for x in D.get('events') or []:
    m=x.get('name','?')+' events: '
    for z in x.get('counts') or []:
        if not(isinstance(z.get('n'),int) and z.get('by')): E.append(m+'counts는 {by, n} 꼴이고 n은 자연수')
    if not re.fullmatch(r'\d{4}-\d\d-\d\d',str(x.get('date'))) or any(not re.fullmatch(r'\d\d:\d\d',str(x.get(k))) for k in ('start','end')): E.append(m+'date·start·end 형식')
    if not 2<=len(x.get('steps') or [])<=5 or any(not re.fullmatch(r'\d\d:\d\d',q[0]) or not 2<=len(q[1])<=12 for q in x['steps']): E.append(m+'steps는 [["17:00","집회"],...] 2~5개')
    if x.get('at') is not None and (type(x['at']) is not int or not 0<=x['at']<=len(x['steps'])): E.append(m+'at은 0~단계 수')
    if x.get('count') and not x.get('countBy'): E.append(m+'count에는 누구 집계인지(countBy)가 필요하다')
    for q in x.get('log') or []:
        if not re.fullmatch(r'\d\d일 \d\d:\d\d',str(q.get('t'))) or not 5<=len(q.get('v') or '')<=80 or not q.get('src') or not URL(q.get('url')): E.append(m+'log는 {t:"23일 18:41", v:5~80자, src, url}: '+str(q)[:60])
    if x.get('log'): x['log'].sort(key=lambda q:(at(str(q['t']),x['date']),q['t']),reverse=True); x['asof'],x['src'],x['url']=(x['log'][0][k] for k in ('t','src','url'))
    if not x.get('asof') or not x.get('note') or not x.get('place') or not str(x.get('url')).startswith('https://'): E.append(m+'place·note·asof·url 필요')
for r in D['rounds']:
    for i in r['items']:
        if i['cat'] not in CAT: E.append('cat: '+i['cat'])
        if not URL(i.get('url')) or not i.get('src'): E.append('출처 없음: '+i['text'][:30])
        if not 4<=len(i.get('title',''))<=30: E.append('title 4~30자: '+i['text'][:30])
        if '\n' in i['text']: E.append('줄바꿈: '+i['text'][:30])
        if len(i['text'])>220: E.append('220자 초과: '+i['text'][:30])
TH=('campus','univ','rally','pro','court','judge','gov','opp','press')
for r in D['rounds']:
    for i in r['items']:
        if i.get('th') not in (None,)+TH: E.append('th(소식 갈래)는 '+'·'.join(TH)+': '+i['title'])
VO=D.get('voices') or {}
for x in VO.get('rows') or []:
    if x.get('side') not in ('비판','찬성') or not re.fullmatch(r'\d{4}-\d\d-\d\d',str(x.get('d'))) or not 2<=len(x.get('who') or '')<=18 or not 4<=len(x.get('v') or '')<=26 or len(x.get('n') or '')>18 or not x.get('src') or not URL(x.get('url')): E.append('voices.rows는 {side:비판·찬성, d:"2026-12-23", who:2~18자, n:18자 이내나 null, v:4~26자, src, url}: '+str(x)[:70])
if VO.get('tally') and (not VO['tally'].get('rows') or not URL(VO['tally'].get('url'))): E.append('voices.tally는 {t, rows:[[이름, 수],...], by, src, url}')
if len(D['summary'])>6: E.append('summary 6줄 초과')
for s in D['summary']:
    if not isinstance(s,dict) or s.get('k') not in CAT or not 8<=len(s.get('v',''))<=70: E.append('summary는 {k:분야, v:8~70자}: '+str(s)[:50])
for b in D['background']:
    v=b.get('viz')
    if v and v['type'] not in ('seats','grounds','sides','dates'): E.append('viz type: '+b['k'])
for s in D['schedule']:
    if len(s.get('steps') or [])>4: E.append('steps는 4개까지')
for b in D['background']+[D['polls']]:
    if not b['url'].startswith('https://') or not b['src']: E.append('배경·여론조사 출처 없음')
for p in D['polls']['rows']:
    if not 98<=p['yes']+p['no']+p['etc']<=102: E.append('여론조사 합계: '+p['when'])
if E: sys.exit('\n'.join(E))
import re as _r
def when(s):
    t=s['when']; d=str(_d.whenday(t,UP.date()) or '9'); h=_r.search(r'(\d+):(\d+)',t)
    return (d,int(h[1])*60+int(h[2]) if h else 0 if '새벽' in t else 1440)
D['schools'].sort(key=lambda s:(ST.index(s['state']),when(s)))
os.makedirs(H+'/page',exist_ok=True)
# 화면용 값(인원 그래프, 단계별 시각, 안건별 표 수)은 현장 기록에서 뽑는다. data.json에는 쓰지 않는다
no=[s['name'] for s in D['schools'] if not re.fullmatch(r'[a-z][a-z0-9-]{1,20}',s.get('id') or '')]
if no: print('알림: 영문 id가 없는 학교(주소에 쓴다. 예 "snu"):',', '.join(no))
ids=[s['id'] for s in D['schools'] if s.get('id')]
if len(ids)!=len(set(ids)): sys.exit('id가 겹친다: '+', '.join({i for i in ids if ids.count(i)>1}))
for s in D['schools']: _d.school(s)
for x in D['schools']+D['schedule']:
    d=_d.whenday(x.get('when') or '',UP.date())
    if d: x['d']=d.isoformat()
_d.news(D)
for x in D.get('events') or []: _d.event(x)
# 현장 기록의 출처는 같은 것이 수백 번 되풀이된다. 페이지에는 한 번만 싣고 줄마다 번호를 적는다(page.js가 처음에 되돌린다)
D['refs']=[]; RI={}
for s in D['schools']:
    l=s.get('live') or {}
    for x in l.get('log') or []:
        k=(x.pop('src'),x.pop('url')); x.pop('n',None)
        if k not in RI: RI[k]=len(RI); D['refs'].append(list(k))
        x['r']=RI[k]
t=open(H+'/template.html',encoding='utf8').read()
for k,f in (('/*CSS*/','page.css'),('/*JS*/','page.js')): t=t.replace(k,open(f'{H}/{f}',encoding='utf8').read().strip())  # 화면은 뼈대 template.html, 스타일 page.css, 동작 page.js 셋이다
t=t.replace('/*LOGO*/',open(H+'/assets/logo.b64').read().strip()).replace('/*MAP*/',json.dumps(json.load(open(H+'/assets/korea.json',encoding='utf8')),ensure_ascii=False)).replace('/*DATA*/',json.dumps(D,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c'))
open(H+'/page/index.html','w',encoding='utf8').write(t)
print('ok',len(D['rounds']),'구간',sum(len(r['items']) for r in D['rounds']),'건')
