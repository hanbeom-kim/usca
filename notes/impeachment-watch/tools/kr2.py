# 현황 사이트 학교별 요약(짧게)
import sys,re; sys.path.insert(0,'/home/user/usca/notes/impeachment-watch')
import collect
from concurrent.futures import ThreadPoolExecutor
def f(s):
    try:
        t=collect.txt(collect.get('https://krassemble.org/'+s,10)); g=lambda p:(re.search(p,t) or [''])[0]
        times=re.search(r'시각 인원 그때 (.*?) 진행 시간',t); a=re.search(r'안건과 표결 (.*?)(가결 기준|시간별 인원|진행 시간|총회 정보)',t)
        return f"## {s} | {g(r'학생총회: .{0,40}?(?= \d+월)')} | {g(r'참석 [\d,]+ 명.{0,60}')}\n  안건 {a[1][:420] if a else ''}\n  최근 {times[1][-200:] if times else ''}\n  {g(r'최근 진행 .{0,200}')}"
    except Exception as e: return f'## {s} {e}'
with ThreadPoolExecutor(8) as ex: print('\n'.join(ex.map(f,sys.argv[1:])))
