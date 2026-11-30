import json,subprocess,time,os,sys
D=os.path.dirname(os.path.abspath(__file__))
Q=json.load(open(f'{D}/queries.json'))
out=f'{D}/sp_results.jsonl'
done=set()
if os.path.exists(out):
    for l in open(out):
        r=json.loads(l)
        if not r.get('blocked') and r.get('status')==200: done.add(r['q'])
todo=[q for q in Q if q[3] not in done]
meta={q[3]:q for q in Q}
i=0; fails=0
while i<len(todo):
    chunk=todo[i:i+10]
    p=subprocess.run(['node','/home/user/usca/notes/contacts-2026-11/tools/sp_search.js']+[c[3] for c in chunk],capture_output=True,text=True,cwd='/tmp',timeout=900)
    try: res=json.loads(p.stdout)
    except Exception: res=[]
    blocked=any(r.get('blocked') or r.get('status')!=200 for r in res) or not res
    with open(out,'a') as f:
        for r in res:
            if r.get('blocked') or r.get('status')!=200: continue
            m=meta[r['q']]; r.update(school=m[0],role=m[1],name=m[2]); f.write(json.dumps(r,ensure_ascii=False)+'\n')
    ok=sum(1 for r in res if not r.get('blocked') and r.get('status')==200)
    print(time.strftime('%H:%M:%S'),'chunk',i,'ok',ok,'/',len(chunk),flush=True)
    if ok==len(chunk): i+=10; fails=0
    else:
        # drop done ones from chunk
        gotq={r['q'] for r in res if not r.get('blocked') and r.get('status')==200}
        todo=[t for t in todo if t[3] not in gotq]
        fails+=1
        if fails>6: print('giving up'); break
        time.sleep(180)
print('END')
