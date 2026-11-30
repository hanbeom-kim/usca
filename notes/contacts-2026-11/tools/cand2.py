import json,re,os,collections
D=os.path.dirname(os.path.abspath(__file__))
PH=re.compile(r'01[0O][\s\-.)]?\d{3,4}[\s\-.]?\d{4}')
rows=[json.loads(l) for l in open(f'{D}/sp_results.jsonl')]
out=[];seen=set()
for r in rows:
    nm=r['name']
    for x in r['results']:
        t=(x['title']+' '+x['snippet']).replace('\n',' ')
        for m in PH.finditer(t):
            ph=re.sub(r'\D','',m.group().replace('O','0')); ph=f'{ph[:3]}-{ph[3:-4]}-{ph[-4:]}'
            win=t[max(0,m.start()-45):m.end()+15]
            if nm:
                if nm not in win: continue
            else:
                if not re.search(r'총학|회장|비대위|선본|후보',win): continue
            k=(r['school'],nm,ph,x['url'])
            if k in seen: continue
            seen.add(k); out.append(dict(school=r['school'],role=r['role'],name=nm,phone=ph,url=x['url'],ctx=win))
json.dump(out,open(f'{D}/cand2.json','w'),ensure_ascii=False,indent=0)
for o in out: print(o['school'][:8],o['name'],o['phone'],o['url'][:60],'|',o['ctx'])
print(len(rows),'q',len(out))
