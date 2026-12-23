# 공용: from ed import *; 끝에 save("HH:MM")
import json
P='/home/user/usca/notes/impeachment-watch/data.json'
raw=open(P).read(); d=json.loads(raw)
S={s['name']:s for s in d['schools']}
D="23일 "
def log(n,t,v,src,url,c=0): S[n]['live'].setdefault('log',[]).insert(0,{**dict(t=D+t,v=v,src=src,url=url),**({'n':c} if c!=0 else {})})  # c: 그 시각 참석 인원, 없으면 None, 안 적으면 derive.py가 읽는다
def cnt(n,c,at,by=None):
    l=S[n]['live']; l['count']=c; l['countAt']=at
    if by: l['countBy']=by
    else: l.pop('countBy',None)
def save(t):
    d['updated']="2026-12-23 "+t
    open(P,'w').write(json.dumps(d,ensure_ascii=False,indent=1)+("\n" if raw.endswith("\n") else ""))
