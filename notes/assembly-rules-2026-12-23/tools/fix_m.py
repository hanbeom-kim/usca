import json,re
B='/tmp/claude-0/s/981308813468/scratchpad/'
d=json.load(open(B+'orig_m.json'))
SP=["좋겠다는|의견을","의결정족수를|재확인한다","정족수로|집계한다","전부개정에|사용한다","제기되는|안건은","단일의안을|작성한다","생략하고|박수","우선하여|제29조","제7조(기타)|그","토론종결동의를|제출할","회의가|개의되어야","제28조(철회)|안건의","회의를|재소집할","소규모|회의 회의록","의사조정회를|열어","심의하자는|동의이다"]
JO=["속기방법으로 이를 기록| 한다","토론을 종결| 하고","먼저 표결하기 원","상정| 하여야","원안에 대한 표결| 한다","발언권을 얻어서 발언| 한다","이견안| 에","폐회| 가 선언","변경| 하려는","무기명 표결)| 에 의하여","제출| 하는 것으로","의사를 기록| 한다","재논의| 된 안건은"]
n={}
for k,a in d.items():
    for x in a:
        s=x[1]
        for p in SP:
            q=p.replace('|',''); r=p.replace('|',' ')
            if q in s: s=s.replace(q,r); n[p]=n.get(p,0)+1
        for p in JO:
            if '|' not in p: continue
            q=p.replace('|',''); r=p.replace('| ','')
            if q in s: s=s.replace(q,r); n[p]=n.get(p,0)+1
        if k=='hanyang_1' and x[0]=='14': s=re.sub(r'\s*부칙.*$','',s,flags=re.S)
        x[1]=s.strip()
json.dump(d,open(B+'orig_m2.json','w'),ensure_ascii=False,indent=1)
print(n); print('안 쓰인 것',[p for p in SP+JO if '|' in p and p not in n])
# 원문과 글자 대조(공백 무시)
F={'konkuk_1':'konkuk_1','korea_1':'korea_1','sogang_1':'sogang_1','snu_2':'snu_1','skku_1':'skku_2','yonsei_1':'yonsei_2','cau_1':'cau_2','hufs_1':'hufs_2','hanyang_1':'hanyang_1'}
w=lambda s:re.sub(r'\s','',s); bad=0;tot=0
for k,a in d.items():
    t=open(B+f'txt/{F[k]}.txt').read().replace('\f','\n')
    t=re.sub(r'\n\s*-\s*\d+\s*-\s*(?=\n|$)','\n',t); t=re.sub(r'\n\s*페이지\s*\d+\s*/\s*\d+\s*(?=\n)','\n',t); t=re.sub(r'\n\s*7[3-9]\s*(?=\n)','\n',t); T=w(t)
    for no,s in a:
        tot+=1
        if w(s) not in T: bad+=1; print('불일치',k,no,s[:80])
print('조문',tot,'불일치',bad)
for k,a in d.items():
    for no,s in a: print(f'[{k} {no}]',s.replace('\n',' / '))
