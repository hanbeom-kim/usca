import urllib.request,re,html,sys
t=urllib.request.urlopen(urllib.request.Request("https://krassemble.org/"+(sys.argv[2] if len(sys.argv)>2 else "jejunu"),headers={"User-Agent":"Mozilla/5.0"}),timeout=30).read().decode()
t=html.unescape(re.sub(r'<(script|style).*?</\1>','',t,flags=re.S)); t=re.sub(r'\s+',' ',re.sub(r'<[^>]+>',' ',t))
i=t.find('학생총회: '); print(t[i:i+330])
j=t.find('최근 진행'); print('최근',t[j+5:j+700]) if j>0 else None
t=t[t.find('시간순으로 모두 보기'):]
p=[m.start() for m in re.finditer(r'24일 \d+:\d\d ',t)]+[len(t)]
for a,b in zip(p,p[1:]):
    m=re.match(r'24일 (\d+):(\d\d)',t[a:]); k='%02d:%s'%(int(m[1]),m[2])
    if k>=sys.argv[1] : print(t[a:min(b,a+330)])
