import csv, re, collections
D='/home/user/usca/notes/bylaws-merge/'
OUT='/home/user/usca/docs/charter/2026-11-12_총학생회칙_색인.csv'
EXCL={'1BXi1zQilwpXKAhQkqh1eVT5Xih52LLVe'}
VM={'LATEST':'최신','ALT_FORMAT':'같은 판 다른 형식','REFERENCE':'참고','HOLD':'보류','OUTDATED':'구판'}
ORDER=['최신','같은 판 다른 형식','참고','보류','정리 메모(검증 전)','구판']
after=list(csv.DictReader(open(D+'2026-11-12_after.csv',encoding='utf-8-sig')))
title={r['file_id']:r['title'] for r in after}
folder={}
for r in after:
    if r['folder'] in('C_list','C_cmp') and 'folder' not in r['mimeType']:
        folder[r['file_id']]=r['folder']
latest=[r for r in csv.DictReader(open(D+'latest.csv',encoding='utf-8-sig')) if r['verdict']!='DUPLICATE' and r['file_id'] not in EXCL]
rows={}
def link(i): return '=HYPERLINK("https://drive.google.com/file/d/%s/view","열기")'%i
for r in latest:
    i=r['file_id']; g=VM[r['verdict']]
    if folder.get(i)=='C_cmp': g='정리 메모(검증 전)'
    rows[i]=[r['school'],r['doc'],g,r['version_date'],r['ext'].lower(),title.get(i,r['final_title']),link(i)]
for i,f in folder.items():
    if i in rows or i in EXCL: continue
    t=title[i]; ext=t.rsplit('.',1)[-1].lower() if '.' in t else ''
    if f=='C_list': rows[i]=['','수집 목록','참고','',ext,t,link(i)]
    else:
        m=re.match(r'\[([^\]]*대학교?)\]',t)
        rows[i]=[m.group(1) if m else '','신구 비교 메모','정리 메모(검증 전)','',ext,t,link(i)]
data=list(rows.values())
data.sort(key=lambda r:r[3],reverse=True)
data.sort(key=lambda r:(r[0]!='',r[0],r[1],ORDER.index(r[2])))
# stable: date desc preserved within equal keys
hdr=['학교','규정','구분','개정일','형식','파일명','링크']
with open(OUT,'w',encoding='utf-8',newline='') as f:
    w=csv.writer(f)
    w.writerow(['총학생회칙 모음 색인 — 기준일 2026-11-12. 개정일은 파일명 기준(본문 검증 전)이며 틀릴 수 있음.']+['']*6)
    w.writerow(['구분: 최신=학교·규정별 가장 최근 판 / 같은 판 다른 형식=최신과 내용 같은 hwp·docx 등 / 참고=자료집·요람·수집 목록 등 / 보류=시행본 미확정 / 구판=이전 판, 폴더 "_구판 (연혁 참고)"에 있음 / 정리 메모(검증 전)=폴더 "_신구비교"의 신구 비교 메모.']+['']*6)
    w.writerow(hdr); w.writerows(data)
chk=list(csv.reader(open(OUT,encoding='utf-8')))[3:]
print('데이터 행 수',len(chk))
print('구분별',dict(collections.Counter(r[2] for r in chk)))
ids=[re.search(r'/d/([^/]+)/',r[6]).group(1) for r in chk]
print('file_id 중복',len(ids)-len(set(ids)))
print('링크 비정상',sum(not r[6].startswith('=HYPERLINK(') for r in chk))
print('열 수 비정상',sum(len(r)!=7 for r in chk))
