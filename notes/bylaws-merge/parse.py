# 총학생회칙 대조용 파일명 파서. python3 -I parse.py
import csv, re, json, os
D = os.path.dirname(os.path.abspath(__file__))
rows = list(csv.DictReader(open(os.path.join(D, '2026-11-12_enum.csv'), encoding='utf-8')))
FOLDER = 'application/vnd.google-apps.folder'

def norm_school(s):
    s = s.strip()
    s = s.replace('민중서울시립대학교', '서울시립대학교')
    s = re.sub(r'\s+', ' ', s)
    return s

def key_school(s):
    # 비교용 느슨한 키: 국립 접두, 공백, '대학교'→'대' 정리
    k = norm_school(s)
    k = re.sub(r'^국립', '', k)
    k = k.replace(' ', '')
    return k

def parse_new(title):
    stem, ext = os.path.splitext(title)
    m = re.match(r'^(\d{8}|\d{6}|일자미상)[_ ](.+)$', stem)
    date = None; rest = stem
    if m:
        d, rest = m.group(1), m.group(2)
        if d == '일자미상': date = None
        elif len(d) == 8: date = f'{d[:4]}-{d[4:6]}-{d[6:]}'
        else: date = f'20{d[:2]}-{d[2:4]}-{d[4:]}'
    rest = rest.replace('_', ' ')
    m2 = re.search(r'(대학교|대학|UNIST)( (서울캠퍼스|미래캠퍼스|다빈치캠퍼스|학부|광주 전남지역))?', rest)
    if m2:
        school = rest[:m2.end(1)]
        camp = m2.group(3)
        doc = rest[m2.end():].strip()
        if camp and camp not in ('학부',): school = school + ' ' + camp
        if camp == '학부': doc = '학부 ' + doc
    else:
        school, doc = rest, ''
    return dict(school=norm_school(school), doc=doc.strip(), date=date, ext=ext.lower().lstrip('.'))

def parse_c(title):
    stem, ext = os.path.splitext(title)
    m = re.match(r'^\[([^\]]+)\]\s*(.*)$', stem)
    if not m: return dict(school='', doc=stem, date=None, note='', ext=ext.lower().lstrip('.'))
    school, rest = m.group(1), m.group(2)
    m3 = re.match(r'^(.*?)\s*\((.*)\)\s*$', rest)
    doc, note = (m3.group(1), m3.group(2)) if m3 else (rest, '')
    dm = re.search(r'(\d{4})\.(\d{1,2})\.(\d{1,2})', note) or re.search(r'(\d{4})\.(\d{1,2})\.(\d{1,2})', doc)
    date = f'{dm.group(1)}-{int(dm.group(2)):02d}-{int(dm.group(3)):02d}' if dm else None
    return dict(school=norm_school(school), doc=doc.strip(), date=date, note=note, ext=ext.lower().lstrip('.'))

def parse_d(title):
    stem, ext = os.path.splitext(os.path.basename(title))
    m = re.match(r'^\[([^\]]+)\]\s*(.*)$', stem)
    school = m.group(1) if m else ''
    rest = m.group(2) if m else stem
    if '민중서울시립대학교-' in rest:
        school = '서울시립대학교'; rest = rest.split('-', 1)[1]
    dates = re.findall(r'(\d{2,4})[.\-](\d{1,2})[.\-](\d{1,2})', rest)
    date = None
    if dates:
        y, mo, da = dates[-1]
        y = int(y); y = y + 2000 if y < 100 else y
        date = f'{y}-{int(mo):02d}-{int(da):02d}'
    else:
        m6 = re.search(r'(?<!\d)(\d{2})(\d{2})(\d{2})(?!\d)', rest)
        if m6: date = f'20{m6.group(1)}-{m6.group(2)}-{m6.group(3)}'
        m8 = re.search(r'(?<!\d)(20\d{2})(\d{2})(\d{2})(?!\d)', rest)
        if m8: date = f'{m8.group(1)}-{m8.group(2)}-{m8.group(3)}'
    ab = {'건국대':'건국대학교','한국외대':'한국외국어대학교 서울캠퍼스','한양대':'한양대학교','동국대':'동국대학교','성균관대':'성균관대학교','경희대':'경희대학교 서울캠퍼스','연세대':'연세대학교','홍익대':'홍익대학교','시립대':'서울시립대학교','서울대':'서울대학교'}
    school = ab.get(school, school)
    return dict(school=school, doc=rest.replace('_', ' '), date=date, ext=ext.lower().lstrip('.'))

out = []
for r in rows:
    if r['mimeType'] == FOLDER: continue
    t = r['title']
    p = parse_new(t) if r['root'] in 'AB' else parse_c(t) if r['root'] == 'C' else parse_d(r['rel_path'])
    p.setdefault('note', '')
    out.append(dict(root=r['root'], file_id=r['file_id'], size=r['size_bytes'], rel_path=r['rel_path'],
                    modified=r['modified'], skey=key_school(p['school']), **p))
with open(os.path.join(D, 'parsed.csv'), 'w', encoding='utf-8', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(out[0].keys())); w.writeheader(); w.writerows(out)
print(len(out))
