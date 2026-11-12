# final.json(판정) + enum.csv → plan.csv(이동·개명), latest.csv(최신본 목록). python3 -I plan.py
import csv, json, os, re, collections
D = os.path.dirname(os.path.abspath(__file__))
enum = {r['file_id']: r for r in csv.DictReader(open(os.path.join(D, '2026-11-12_enum.csv'), encoding='utf-8'))}
parsed = {r['file_id']: r for r in csv.DictReader(open(os.path.join(D, 'parsed.csv'), encoding='utf-8'))}
final = {f['file_id']: f for f in json.load(open(os.path.join(D, 'final.json'), encoding='utf-8'))}
C_ROOT = '1qqwVpRMXri7Nxo-DFWxZgYvEFzwIf2XN'
TRASH = '168hACnWXkPfMvlkOdjqFEtlQXlFNUWd7'
ROOTPATH = {'A': 'Downloads/전총협 정관/최현준 파일/1. 총학생회칙', 'B': 'Downloads/전총협 정관/최현준 파일/2. 세칙 및 규칙, 단위자치규정',
            'C': 'Downloads/전총협 정관/총학생회칙 모음 (2026 최신)', 'D': 'Downloads/전총협 정관/총학생회칙 모음 (outdated)'}
REF = re.compile(r'개정안|대비표|미발효|해례|부결|미확정|요약|추출|수집 목록|수집목록')
KEEP = {'LATEST', 'ALT_FORMAT', 'REFERENCE', 'HOLD'}
done = {r['file_id'] for r in csv.DictReader(open(os.path.join(D, 'moves.csv'), encoding='utf-8'))}
rows, plan = [], []
for fid, e in enum.items():
    if e['mimeType'] == 'application/vnd.google-apps.folder': continue
    p = parsed[fid]
    f = final.get(fid)
    if f is None:  # 판정 대상 밖: C에만 있고 규정당 판 하나
        assert e['root'] == 'C', fid
        v = 'REFERENCE' if (e['rel_path'].startswith(('_신구비교/', '_목록/')) or REF.search(e['title']) or not p['school']) else 'LATEST'
        f = dict(file_id=fid, root='C', verdict=v, school=p['school'], doc=p['doc'], version_date=p['date'], superseded_by='',
                 proposed_title='', confidence='high', scope_note='', reason='판정 대상 밖(C 단독판)')
    keep = f['verdict'] in KEEP
    src = {'C': '내 모음', 'A': '최현준', 'B': '최현준', 'D': '내 outdated'}[e['root']]
    new_title = f.get('proposed_title') or ''
    final_title = (new_title if (keep and e['root'] != 'C' and new_title) else e['title'])
    if fid in done:
        pass
    elif keep and e['root'] != 'C':
        plan.append(dict(file_id=fid, action='integrate', title=e['title'], new_title=final_title, from_parent_id=e['parent_id'],
                         from_path=os.path.dirname(os.path.join(ROOTPATH[e['root']], e['rel_path'])), to_parent_id=C_ROOT,
                         to_path=ROOTPATH['C'], reason=f"bylaws-merge {f['verdict']}: {f['reason']}"))
    elif not keep:
        if f['verdict'] == 'UNCLEAR':
            raise SystemExit(f'UNCLEAR 남음: {fid} {e["title"]}')
        plan.append(dict(file_id=fid, action='trash', title=e['title'], new_title='', from_parent_id=e['parent_id'],
                         from_path=os.path.dirname(os.path.join(ROOTPATH[e['root']], e['rel_path'])), to_parent_id=TRASH,
                         to_path='archive/_trash/2026-11-12_총학생회칙_구판',
                         reason=f"bylaws-merge {f['verdict']} → {f['superseded_by']}: {f['reason']}"))
    rows.append(dict(verdict=f['verdict'], school=f['school'], doc=f['doc'], version_date=f['version_date'], ext=p['ext'],
                     size=e['size_bytes'], source=src, final_title=final_title, file_id=fid, superseded_by=f['superseded_by'],
                     scope_note=f.get('scope_note', ''), reason=f['reason']))
# 검사: 남는 쪽이 삭제 대상이면 안 된다
keepids = {r['file_id'] for r in rows if r['verdict'] in KEEP}
bad = [r for r in rows if r['verdict'] in ('OUTDATED', 'DUPLICATE') and r['superseded_by'] not in keepids]
# 검사: 같은 학교·규정 LATEST 중복
cnt = collections.Counter((r['school'], r['doc']) for r in rows if r['verdict'] == 'LATEST')
multi = [k for k, v in cnt.items() if v > 1]
# 검사: 최종 파일명 충돌(C 폴더 안)
names = collections.Counter(r['final_title'] for r in rows if r['verdict'] in KEEP)
coll = [k for k, v in names.items() if v > 1]
with open(os.path.join(D, 'plan.csv'), 'w', encoding='utf-8', newline='') as fo:
    w = csv.DictWriter(fo, fieldnames=list(plan[0].keys()) if plan else ['file_id']); w.writeheader(); w.writerows(plan)
rows.sort(key=lambda r: (r['verdict'] not in KEEP, r['school'], r['doc'], r['version_date'] or ''))
with open(os.path.join(D, 'latest.csv'), 'w', encoding='utf-8', newline='') as fo:
    w = csv.DictWriter(fo, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
print('rows', len(rows), collections.Counter(r['verdict'] for r in rows))
print('plan', collections.Counter(p['action'] for p in plan))
print('bad superseded_by', [(r['file_id'], r['final_title'], r['superseded_by']) for r in bad])
print('multi LATEST', multi)
print('name collisions', coll)
