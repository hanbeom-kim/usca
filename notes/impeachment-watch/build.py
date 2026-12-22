#!/usr/bin/env python3
"""data.json 검사 → page/index.html 생성. 형식이 틀리면 중단한다."""
import json,os,re,sys
H=os.path.dirname(os.path.abspath(__file__)); D=json.load(open(H+'/data.json',encoding='utf8')); E=[]
CAT={'대학가','정치권','정부·경찰','법조·헌재','학계','언론','커뮤니티'}
ST=['규탄 결의 가결','결의 부결·무산','오늘 총회','총회·투표 확정','소집 절차·검토','성명 발표']
AREA={'서울','경기·인천','강원·충청','영남','호남','제주'}
if not re.fullmatch(r'\d{4}-\d\d-\d\d \d\d:\d\d',D['updated']): E.append('updated 형식')
for s in D['schools']:
    if s['state'] not in ST: E.append('state: '+s['name'])
    if s.get('area') not in AREA: E.append('area: '+s['name'])
    if '·' in s['name']: E.append('학교는 한 칸에 하나씩: '+s['name'])
    v=s.get('votes')
    if v and (v['yes']>v['total'] or (None not in (v.get('no'),v.get('abstain')) and v['yes']+v['no']+v['abstain']!=v['total'])): E.append('표 합계 불일치: '+s['name'])
    if (s['state']==ST[0])!=bool(v): E.append('가결이면 votes 필요, 아니면 없어야 함: '+s['name'])
if len({s['name'] for s in D['schools']})!=len(D['schools']): E.append('대학 중복')
for r in D['rounds']:
    for i in r['items']:
        if i['cat'] not in CAT: E.append('cat: '+i['cat'])
        if not i.get('url','').startswith('https://') or not i.get('src'): E.append('출처 없음: '+i['text'][:30])
        if not 4<=len(i.get('title',''))<=30: E.append('title 4~30자: '+i['text'][:30])
        if len(i['text'])>220: E.append('220자 초과: '+i['text'][:30])
if len(D['summary'])>6: E.append('summary 6줄 초과')
for b in D['background']+[D['polls']]:
    if not b['url'].startswith('https://') or not b['src']: E.append('배경·여론조사 출처 없음')
for p in D['polls']['rows']:
    if not 98<=p['yes']+p['no']+p['etc']<=102: E.append('여론조사 합계: '+p['when'])
if E: sys.exit('\n'.join(E))
import re as _r
def when(s):
    t=s['when'].replace('오늘',D['updated'][8:10]+'일').replace('12월 ',''); d=_r.search(r'(\d+)일',t); h=_r.search(r'(\d+):(\d+)',t)
    return (int(d[1]) if d else 99,int(h[1])*60+int(h[2]) if h else 0 if '새벽' in t else 1440)
D['schools'].sort(key=lambda s:(ST.index(s['state']),when(s)))
os.makedirs(H+'/page',exist_ok=True)
open(H+'/page/index.html','w',encoding='utf8').write(open(H+'/template.html',encoding='utf8').read().replace('/*DATA*/',json.dumps(D,ensure_ascii=False).replace('<','\\u003c')))
print('ok',len(D['rounds']),'구간',sum(len(r['items']) for r in D['rounds']),'건')
