import sys,re
sys.path.insert(0,'/home/user/usca/notes/impeachment-watch'); import collect
from concurrent.futures import ThreadPoolExecutor
def f(i):
    try:
        u=i if i.startswith('http') else 'https://v.daum.net/v/'+i
        x=re.sub(r'<script.*?</script>|<style.*?</style>',' ',collect.get(u,10),flags=re.S)
        a=re.search(r'og:article:author" content="([^"]*)',x)
        b=' '.join(collect.txt(p) for p in re.findall(r'<p[^>]*>(.*?)</p>',x,re.S)); b=re.sub(r'요약보기 자동요약.*?(바랍니다\.|결과입니다\.)|\(예시\).*?전달하고 있습니다\.|글씨크기 조절하기.*?변경됩니다\.|Copyright.*','',b)
        return '## %s %s\n%s'%(i,a and a[1],b[:1500])
    except Exception as e: return '## %s %s'%(i,e)
with ThreadPoolExecutor(6) as ex: print('\n'.join(ex.map(f,sys.argv[1:])))
