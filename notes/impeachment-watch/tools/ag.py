import sys,re
sys.path.insert(0,'/home/user/usca/notes/impeachment-watch'); import collect
from concurrent.futures import ThreadPoolExecutor as T
def f(s):
    try:
        z=collect.txt(re.sub(r'<script.*?</script>|<style.*?</style>',' ',collect.get('https://krassemble.org/'+s,12),flags=re.S)); i=z.find('안건 진행'); j=z.find('출처',z.find('전체 타임라인')); a=z.find('열리고 있습니다'); 
        return f"## {s} {z[a:a+90] if a>0 else z[60:260]} | {z[i:i+620] if i>0 else ''}\n   TL {z[max(0,j-170):j]}"
    except Exception as e: return f'{s} {e}'
with T(5) as p:
    for r in p.map(f,sys.argv[1:]): print(r)
