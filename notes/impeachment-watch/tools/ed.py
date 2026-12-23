# 공용: from ed import *; 끝에 save("HH:MM")
import json
from datetime import datetime,timezone,timedelta
NOW=datetime.now(timezone(timedelta(hours=9)))
P='/home/user/usca/notes/impeachment-watch/data.json'
raw=open(P).read(); d=json.loads(raw)
S={s['name']:s for s in d['schools']}
D=NOW.strftime("%d일 ")  # 자정 앞뒤는 log(학교,"23일 23:58",...)처럼 날짜까지 적는다
def log(n,t,v,src,url,c=0): S[n]['live'].setdefault('log',[]).insert(0,{**dict(t=t if "일" in t else D+t,v=v,src=src,url=url),**({'n':c} if c!=0 else {})})  # c: 그 시각 참석 인원, 없으면 None, 안 적으면 derive.py가 읽는다
def cnt(n,c,at,by=None):
    l=S[n]['live']; l['count']=c; l['countAt']=at
    if by: l['countBy']=by
    else: l.pop('countBy',None)
def save(t):
    d['updated']=NOW.strftime("%Y-%m-%d ")+t
    open(P,'w').write(json.dumps(d,ensure_ascii=False,indent=1)+("\n" if raw.endswith("\n") else ""))
