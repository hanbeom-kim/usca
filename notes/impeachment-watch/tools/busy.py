"""총회 여러 곳이 한꺼번에 열리는 밤의 화면을 미리 본다. 가짜 인원을 넣은 시험용 html을 만든다. 발행하지 않는다.
python3 -I tools/busy.py <나올 파일> [2026-12-28] [19:40]   이어서 node tools/shot.js <그 파일> <폴더> 2026-12-28T19:42:00"""
import json,os,re,sys
H=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
out,day,at=sys.argv[1],(sys.argv[2:]+['2026-12-28'])[0],(sys.argv[3:]+['19:40'])[0]
if os.path.abspath(out).startswith(H): sys.exit('저장소 밖에 만든다. 시험용 숫자가 올라가면 안 된다')
t=open(H+'/page/index.html',encoding='utf8').read(); m=re.search(r'(<script id="data" type="application/json">)(.*?)(</script>)',t,re.S); D=json.loads(m[2])
now=int(at[:2])*60+int(at[3:]); D['updated']=f'{day} {at}'; k=0
for s in D['schools']:
    l=s.get('live')
    if not l or l.get('date')!=day or not l.get('start'): continue
    a=int(l['start'][:2])*60+int(l['start'][3:]); q=l.get('quorum') or s.get('quorum')
    if a>now or not q: continue
    k+=1
    if k%5==0: continue  # 소식이 없는 곳도 섞는다
    sp=[.35,.62,.9,1.15][k%4]; pts=[[u,int(q*sp*((u-a+10)/(now-a+10))**.8),0] for u in range(a,now+1,10)]; c=pts[-1][1]
    l.update(pts=pts,count=c,countAt=at,step='참석 집계 중' if c<q else '개회·토론',mk={'s':a,**({'q':now-20,'o':now-10} if c>=q else {})},agenda=[{'t':'규탄 결의안','s':'토론 중' if c>=q else '대기'}],log=[{'t':f'{day[8:]}일 {at}','v':f'시험용 기록 {c}명 참석','src':'시험','url':'https://example.com'}])
open(out,'w',encoding='utf8').write(t[:m.start(2)]+json.dumps(D,ensure_ascii=False).replace('<','\\u003c')+t[m.end(2):]); print('시험용',k,'곳',out)
