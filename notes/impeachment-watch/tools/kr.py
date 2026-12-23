import sys; sys.path.insert(0,'/home/user/usca/notes/impeachment-watch')
import collect
for s in sys.argv[1:]:
    try: t=collect.txt(collect.get('https://krassemble.org/'+s,10)); i=t.find('지금 총회'); print('##',s,t[max(0,i-60):i+1300].split('총회가 열리기까지')[0])
    except Exception as e: print(s,e)
