"""기사 본문을 요약 없이 뽑는다: python3 -I fetch_text.py <url> [최대글자=6000]
제목·게시일(메타·본문에서)·본문 텍스트를 그대로 출력한다."""
import sys, re, html, urllib.request
url = sys.argv[1]; lim = int(sys.argv[2]) if len(sys.argv) > 2 else 6000
req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36', 'Accept-Language': 'ko-KR,ko;q=0.9'})
try:
    raw = urllib.request.urlopen(req, timeout=25).read()
except Exception as e:
    print('FETCH_ERROR', e); sys.exit(0)
m = re.search(rb'charset=["\']?([A-Za-z0-9_-]+)', raw[:3000]); enc = (m.group(1).decode() if m else 'utf-8')
try: h = raw.decode(enc, 'replace')
except Exception: h = raw.decode('utf-8', 'replace')
def meta(k):
    m = re.search(r'<meta[^>]+(?:property|name)=["\']%s["\'][^>]+content=["\']([^"\']+)' % k, h, re.I)
    return html.unescape(m.group(1)) if m else ''
print('URL:', url)
print('TITLE:', meta('og:title') or html.unescape((re.search(r'<title>(.*?)</title>', h, re.S) or [None, ''])[1]).strip())
print('DATE(meta):', meta('article:published_time') or meta('og:regDate') or meta('date') or '-')
d = re.findall(r'(?:입력|승인|등록|작성|게재|발행)\s*[:]?\s*(20\d\d[.\-/]\s?\d{1,2}[.\-/]\s?\d{1,2}[^<]{0,8})', h)
print('DATE(body):', ' / '.join(dict.fromkeys(x.strip() for x in d[:3])) or '-')
body = ''
for pat in [r'<article[^>]*id="article-view-content-div"[^>]*>(.*?)</article>', r'id="article-view-content-div"[^>]*>(.*?)</div>\s*</div>', r'itemprop="articleBody"[^>]*>(.*?)</div>', r'<article[^>]*>(.*?)</article>', r'class="[^"]*(?:view_con|view-content|article_txt|article-body|board_view|bbs_view|artclView|view_cont)[^"]*"[^>]*>(.*?)</div>']:
    m = re.search(pat, h, re.S | re.I)
    if m and len(re.sub(r'<[^>]+>', '', m.group(1))) > 200: body = m.group(1); break
if not body:
    body = re.sub(r'(?is)<(script|style|nav|header|footer)[^>]*>.*?</\1>', ' ', h)
t = re.sub(r'(?is)<(script|style)[^>]*>.*?</\1>', ' ', body)
t = re.sub(r'<br\s*/?>|</p>|</div>|</li>|</tr>', '\n', t); t = html.unescape(re.sub(r'<[^>]+>', ' ', t))
t = re.sub(r'[ \t\xa0]+', ' ', t); t = re.sub(r'\n\s*\n+', '\n', t).strip()
print('BODY:'); print(t[:lim])
