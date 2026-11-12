# latest.csv → docs/charter/2026-11-12_총학생회칙_최신본_목록.md + latest_final.csv. python3 -I gen_list.py
import csv, os, collections
D = os.path.dirname(os.path.abspath(__file__))
R = list(csv.DictReader(open(os.path.join(D, 'latest.csv'), encoding='utf-8')))
KEEP = {'LATEST', 'ALT_FORMAT', 'REFERENCE', 'HOLD'}
byid = {r['file_id']: r for r in R}
c_schools = {r['school'] for r in R if r['source'] == '내 모음'}
keep = [r for r in R if r['verdict'] in KEEP]
gone = [r for r in R if r['verdict'] not in KEEP]
new_school = sorted({r['school'] for r in keep if r['source'] != '내 모음' and r['school'] not in c_schools})
upd = [r for r in gone if r['source'] == '내 모음' and byid.get(r['superseded_by'], {}).get('source') != '내 모음']
upd_c = [r for r in gone if r['source'] == '내 모음' and byid.get(r['superseded_by'], {}).get('source') == '내 모음']
added = [r for r in keep if r['source'] != '내 모음']
LBL = {'LATEST': '최신', 'ALT_FORMAT': '같은 판 다른 형식', 'REFERENCE': '참고(개정안·대비표 등)', 'HOLD': '보류(판 순서 미확정, 보존)'}
def d(r): return r['version_date'] or '미상'
L = []
L.append('출처: Drive `Downloads/전총협 정관/총학생회칙 모음 (2026 최신)/`(노트북 동기화 폴더, id `1qqwVpRMXri7Nxo-DFWxZgYvEFzwIf2XN`) — 2026-11-12 최현준 파일(2026-07 수집, A 총학생회칙 70·B 세칙 16)과 `총학생회칙 모음 (outdated)/`(29)를 대조해 정리한 뒤의 상태')
L.append('처리: 학교·캠퍼스×규정 단위 판정(Opus 4 배치) → 원문 확인 22 개교(Sonnet) → 반박 검토(Opus 2, 지적 29 건 반영) → hwp 사본 해시·원문 대조. 판정 원자료 `notes/bylaws-merge/final.json`, 이동 기록 `notes/bylaws-merge/moves.csv`')
L.append('주의: 개정일은 파일명 기준이다(원문 확인분은 비고에 [원문]·[검토]). 학교 표기는 내 모음의 대괄호 표기를 따른다')
L.append('')
L.append('# 총학생회칙 모음 최신본 목록 (2026-11-12)')
L.append('')
L.append('## 1. 요약')
L.append(f"- 남은 파일 {len(keep):,} 개, 학교·캠퍼스 표기 {len({r['school'] for r in keep}):,} 곳. 최신 {sum(r['verdict']=='LATEST' for r in keep)}, 같은 판 다른 형식 {sum(r['verdict']=='ALT_FORMAT' for r in keep)}, 참고 {sum(r['verdict']=='REFERENCE' for r in keep)}, 보류 {sum(r['verdict']=='HOLD' for r in keep)}")
L.append(f"- 최현준 파일에서 편입 {len(added)} 개(새 학교 {len(new_school)} 곳: {', '.join(new_school)})")
L.append(f"- 내 모음 판을 최현준 판으로 갱신 {len(upd)} 건, 내 모음 안의 구판·캠퍼스 중복 사본 정리 {len(upd_c)} 건")
L.append(f"- `archive/_trash/2026-11-12_총학생회칙_구판/`으로 옮김 {len(gone)} 개(구판 {sum(r['verdict']=='OUTDATED' for r in gone)}·사본 {sum(r['verdict']=='DUPLICATE' for r in gone)}). 휴지통(trash_file)은 쓰지 않았다")
L.append('')
L.append('## 2. 이번에 바뀐 것')
L.append('### 2.1 최현준 파일에서 편입(새 파일명)')
for r in sorted(added, key=lambda r: r['final_title']):
    L.append(f"- {r['final_title']} — {LBL[r['verdict']]}{' · '+r['scope_note'] if r['scope_note'] else ''}")
L.append('### 2.2 최현준 판으로 갱신된 내 모음 파일(→ _trash)')
for r in upd:
    L.append(f"- {r['final_title']} → {byid[r['superseded_by']]['final_title']}")
L.append('### 2.3 보류(지우지 않음)')
for r in keep:
    if r['verdict'] == 'HOLD': L.append(f"- {r['final_title']} — {r['reason']}")
L.append('### 2.4 _trash로 옮긴 파일')
L.append('')
L.append('| 출처 | 옮긴 파일 | 사유 | 남은 판 |')
L.append('|---|---|---|---|')
for r in sorted(gone, key=lambda r: (r['school'], r['final_title'])):
    L.append(f"| {r['source']} | {r['final_title']} | {'구판' if r['verdict']=='OUTDATED' else '사본'} | {byid.get(r['superseded_by'],{}).get('final_title','')} |")
L.append('')
L.append('## 3. 최신본 전체 목록')
L.append('')
L.append('| 학교 | 규정 | 개정일 | 형식 | 구분 | 비고 |')
L.append('|---|---|---|---|---|---|')
for r in sorted(keep, key=lambda r: (r['school'], r['verdict'] != 'LATEST', r['doc'])):
    note = []
    if r['source'] != '내 모음': note.append('최현준 편입')
    if r['scope_note']: note.append(r['scope_note'])
    if r['reason'].startswith(('[원문]', '[검토]')): note.append(r['reason'].replace('|', '/')[:90])
    L.append(f"| {r['school']} | {r['doc'].replace('|','/')} | {d(r)} | {r['ext']} | {LBL[r['verdict']]} | {'; '.join(note)} |")
L.append('')
L.append('## 4. 남은 확인')
L.append('- 보류 3 건(신라대 09.11본 2·광주교대 2025.03.05 hwp): 시행본 확인 뒤 정리')
L.append('- 상명대 천안 총학생회칙: 원문 부칙은 2025.05.07 시행, 파일명은 2026.05.07(오기 추정, 파일명 미수정)')
L.append('- 강릉원주대 2019 학생회칙: 2026-03 강원대 통합 뒤 강릉캠퍼스 후속 회칙 미확인')
L.append('- 개정일은 파일명 기준이다. 구판 의심 판정(수집 목록 38 개교)은 이번 대조 범위 밖')
out = '/home/user/usca/docs/charter/2026-11-12_총학생회칙_최신본_목록.md'
open(out, 'w', encoding='utf-8').write('\n'.join(L) + '\n')
with open(os.path.join(D, 'latest_final.csv'), 'w', encoding='utf-8', newline='') as f:
    w = csv.DictWriter(f, fieldnames=['school', 'doc', 'version_date', 'ext', 'verdict', 'source', 'final_title', 'file_id', 'scope_note', 'reason'])
    w.writeheader()
    for r in sorted(keep, key=lambda r: (r['school'], r['doc'])): w.writerow({k: r[k] for k in w.fieldnames})
print(out, len(keep), len(gone), len(added), len(upd), len(upd_c), new_school)
