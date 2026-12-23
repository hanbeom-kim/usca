"""회의진행 규정 원문 뽑기. orig.py와 같은 줄바꿈 판정."""
import re,json,collections,glob
B='/tmp/claude-0/s/981308813468/scratchpad/'
ALL=None
P={ # 키: (파일, 시작 표지 정규식, 끝 표지, 조 목록)
 'konkuk_1':('konkuk_1',r'\n\s+회의 진행 규정\s*\n',r'건국대학교 학생회 관련 규정집',['1','2','3','4','5']),
 'korea_1':('korea_1',r'\n\s+회의진행세칙\s*\n',r'\n\s+사무처리세칙\s*\n',['5','7','10','14','15','18','19','22','24','28','29','31','33','34','38','41','42','44','45','48','51','54','55']),
 'sogang_1':('sogang_1',r'\n\s+전체학생대표자회의 시행세칙\s*\n',r'< 부칙 >',['1','4','6','10','15','16','17','19','21','22','23','24','25','26','27','28','31','33']),
 'snu_2':('snu_1',r'\n\s+전체학생대표자회의 회의운영 시행세칙\s*\n\s*\n?\s*개정 2025',r'총학생회운영위원회 회의운영 시행세칙\s*\n',['3','5','7','9','11','12','13','14','18','19','20','22','26','27','28','30']),
 'skku_1':('skku_2',r'^',r'\Z',['1','3','4','5','6','7']),
 'yonsei_1':('yonsei_2',r'^',r'제3장 중앙운영위원회',['4','10','14','15','16의4','17의4','17의5','18','19','20','22','22의2','22의3','22의4','22의5','23','24','24의2','25','26','27','28','31','32','33','34']),
 'cau_1':('cau_2',r'^',r'\Z',['2','3','5','8','9','10','11','12','13','14','15','16']),
 'hufs_1':('hufs_2',r'제1장 총칙\s*\n(?!.*···)',r'\Z',['5','6','9','13','14','17','18','19','21','23','26','28','29','31','33','34','44','45','46','49','51','53','54','55']),
 'hanyang_1':('hanyang_1',r'\n\s+한양대학교 의사진행세칙\s*\n',r'한양대학교 총학생회 회원기본세칙',['1','3','5','7','8','10','11','12','13','14']),
}
voc=collections.Counter()
for f in glob.glob(B+'txt/*.txt'):
    for l in open(f).read().split('\n'):
        for x in l.split()[1:-1]: voc[re.sub(r'[^\w가-힣]','',x)]+=1
cl=lambda x: re.sub(r'[^\w가-힣]','',x)
A=re.compile(r'^[ \t]*제\s*(\d+)\s*조(?:\s*의\s*(\d+))?\s*(?=[\(\[【])',re.M)
out={};log=[]
for k,(f,st,en,ns) in P.items():
    t=open(B+f'txt/{f}.txt').read().replace('\f','\n')
    m=list(re.finditer(st,t)); assert m,(k,'시작 없음')
    t=t[m[-1].end() if k not in('korea_1','hanyang_1','snu_2') else m[0].end():]
    if k=='korea_1' and '제1조【목적】이 세칙은 고려대학교 총학생회의 각종 의결기구 회의' not in t: raise SystemExit('korea')
    e=re.search(en,t); t=t[:e.start()] if e else t
    if k=='korea_1': t=t[t.index('제1조【목적】이 세칙은 고려대학교 총학생회의 각종'):]
    t=re.sub(r'\n\s*-\s*\d+\s*-\s*(?=\n|$)','\n',t); t=re.sub(r'\n\s*페이지\s*\d+\s*/\s*\d+\s*(?=\n)','\n',t); t=re.sub(r'\n\s*7[3-9]\s*(?=\n)','\n',t)
    ms=[(x.start(),x.group(1)+(('의'+x.group(2)) if x.group(2) else ''),) for x in A.finditer(t)]
    # 본문 속 줄머리 인용(제21조(회순) 제6호, 제53조(무기명 표결) 에, 제18조(서기)에) 제외: 번호가 커지는 순서만 조문으로 본다
    seq=[];last=(0,0)
    for i,(a,n) in enumerate(ms):
        x=tuple(int(v) for v in (n.split('의')+['0'])[:2])
        tail=t[a:a+60].split('\n')[0]
        if x<=last or re.search(r'\)\s*(에|을|를|제\d+호)',tail): continue
        seq.append((a,n)); last=x
    seq.append((len(t),None)); got=[]
    for (a,n),(b,_) in zip(seq,seq[1:]):
        if n not in ns: continue
        ls=[re.sub(r'[ \t]+',' ',x).strip() for x in t[a:b].split('\n')]; ls=[x for x in ls if x]
        r=ls[0]
        for x in ls[1:]:
            if re.match(r'(①|②|③|④|⑤|⑥|⑦|⑧|⑨|➀|➁|➂|➃|➄|\d{1,2}\.\s|제\s*\d+\s*(장|절)|<\s*제\s*\d+)',x): r+='\n'+x; continue
            p,q=r.split()[-1],x.split()[0]
            j,sp=voc[cl(p+q)],min(voc[cl(p)],voc[cl(q)])
            join=(j>0 and j*3>=sp) or sp==0
            if not re.search(r'[가-힣]$',p) or not re.match(r'[가-힣]',q): join=False
            log.append(f"{k} {n} {'JOIN' if join else 'SPC '} {p}|{q} ({j},{sp})")
            r+=x if join else ' '+x
        r=re.sub(r"\n<?\s*제\s*\d+\s*(장|절).*$","",r,flags=re.S)
        got.append([n,r])
    out[k]=got; miss=[n for n in ns if n not in [g[0] for g in got]]
    print(k,len(got),'없음',miss,sum(len(g[1]) for g in got))
json.dump(out,open(B+'orig_m.json','w'),ensure_ascii=False,indent=1)
open(B+'orig_m.log','w').write('\n'.join(log))
