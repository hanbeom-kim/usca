"""결과 엑셀 만들기: python3 -I build_xlsx.py <원본.xlsx> <results 폴더> <출력.xlsx>
원본 탭은 그대로 두고 서울권역 탭 G열에 '11/30 확인'을 넣고, 상세 탭·범례 탭을 붙인다."""
import json, glob, sys
import openpyxl
from openpyxl.styles import PatternFill, Font, Alignment, Border, Side
from openpyxl.utils import get_column_letter

src, rdir, out = sys.argv[1:4]
res = {}
for f in sorted(glob.glob(f'{rdir}/*.json')):
    for s in json.load(open(f)):
        res[int(s['row'])] = s

COLOR = {'당선': 'C6EFCE', '무산': 'FFC7CE', '확인 불가': 'EDEDED'}
def fill_of(st):
    c = COLOR.get(st, 'FFEB9C' if st else 'FFFFFF')
    return PatternFill('solid', start_color=c, end_color=c)
thin = Side(style='thin', color='BFBFBF')
B = Border(left=thin, right=thin, top=thin, bottom=thin)

wb = openpyxl.load_workbook(src)
ws = wb['서울권역']
from copy import copy
ws['G1'] = '11/30 확인(인스타·학내 언론)'
ws['G1'].font = copy(ws['F1'].font); ws['G1'].fill = copy(ws['F1'].fill); ws['G1'].border = copy(ws['F1'].border); ws['G1'].alignment = copy(ws['F1'].alignment)
ws.column_dimensions['G'].width = 48
for r in range(2, ws.max_row + 1):
    s = res.get(r)
    if not s: continue
    c = ws.cell(r, 7, s.get('sheet_note', ''))
    c.fill = fill_of(s.get('status', '')); c.border = copy(ws.cell(r, 6).border); c.font = copy(ws.cell(r, 6).font)

# 상세 탭
ds = wb.create_sheet('서울권역_11.30조사', index=wb.sheetnames.index('서울권역') + 1)
cols = [('학교', 26), ('시트 기존 비고', 22), ('11/30 상태', 11), ('한 줄 요약', 34), ('기수', 8), ('선본', 14), ('정후보·당선자', 12), ('부후보', 12),
        ('경선 후보', 22), ('투표 기간', 18), ('결과 발표', 12), ('투표율', 9), ('찬성률·득표율', 12), ('다음 절차', 24), ('근거 요약', 60),
        ('근거 1', 30), ('링크 1', 40), ('근거 2', 30), ('링크 2', 40), ('근거 3', 30), ('링크 3', 40), ('확인 수준', 12), ('상충·메모', 30), ('확인한 계정·사이트', 40)]
for i, (h, w) in enumerate(cols, 1):
    c = ds.cell(1, i, h); c.font = Font(bold=True, color='FFFFFF'); c.fill = PatternFill('solid', start_color='305496', end_color='305496')
    c.alignment = Alignment(vertical='center', wrap_text=True); c.border = B
    ds.column_dimensions[get_column_letter(i)].width = w
src_ws = wb['서울권역']
out_r = 2
for r in range(2, src_ws.max_row + 1):
    school = src_ws.cell(r, 1).value
    if not school: continue
    s = res.get(r, {})
    srcs = s.get('sources') or []
    def sv(k):
        return k
    row = [school, (src_ws.cell(r, 6).value or '').strip(), s.get('status', '미조사'), s.get('sheet_note', ''), s.get('council_no', ''), s.get('slate', ''),
           s.get('president', ''), s.get('vice', ''), s.get('candidates', ''), s.get('vote_period', ''), s.get('result_date', ''), s.get('turnout', ''),
           s.get('approval', ''), s.get('next_step', ''), s.get('detail', '')]
    for k in range(3):
        if k < len(srcs):
            x = srcs[k]
            row += [f"{x.get('type', '')} {x.get('where', '')} ({x.get('date', '')}): {x.get('quote', '')}".strip(), x.get('url', '')]
        else:
            row += ['', '']
    row += [s.get('confidence', ''), s.get('conflict', ''), s.get('checked', '')]
    for i, v in enumerate(row, 1):
        if isinstance(v, (list, dict)): v = json.dumps(v, ensure_ascii=False)
        c = ds.cell(out_r, i, v); c.border = B
        c.alignment = Alignment(vertical='top', wrap_text=i in (4, 9, 14, 15, 16, 18, 20, 23, 24))
        if i in (17, 19, 21) and isinstance(v, str) and v.startswith('http'):
            c.hyperlink = v; c.font = Font(color='0563C1', underline='single')
    ds.cell(out_r, 3).fill = fill_of(s.get('status', ''))
    out_r += 1
ds.freeze_panes = 'B2'
ds.auto_filter.ref = f'A1:{get_column_letter(len(cols))}{out_r - 1}'

# 범례 탭
lg = wb.create_sheet('조사_기준', index=wb.sheetnames.index('서울권역_11.30조사') + 1)
lines = [
    ('조사 기준일', '2026-11-30(월) 오후(KST)'),
    ('대상', '2026년 11월 전후에 치르는, 2027년에 활동할 총학생회(장단) 선거. 2025-11·2026-03 선거(2026년 현 총학)는 맥락으로만 씀'),
    ('출처 우선순위', '중선관위 공고 > 총학·비대위 공지 > 학내 언론(신문·방송) > 일반 뉴스'),
    ('인스타 확인 방식', '로그인 없이 공개 프로필 임베드로 계정별 최근 게시물 6개(이미지·작성일)를 받아 이미지 글자를 읽음. 6개보다 오래된 게시물·캡션·스토리는 보지 못함'),
    ('기사 확인 방식', '네이버 뉴스·웹문서(기간 2026-11-01~30)와 학내 언론 웹사이트 기사 원문'),
    ('상태: 당선', '개표 결과·당선 공고로 당선 확정'),
    ('상태: 개표 대기', '투표가 끝나 개표 일시가 공고됨(결과 전)'),
    ('상태: 결과 미확인', '선거는 끝났으나 결과(당선 여부) 원문을 확인하지 못함'),
    ('상태: 투표 중 / 투표 예정', '11-30이 투표 기간 안 / 투표 일정이 11-30 뒤로 공고됨'),
    ('상태: 선거운동 중 / 선거 공고', '후보 확정·투표일 미확인 / 공고·후보 등록 단계'),
    ('상태: 무산', '후보 없음·투표율 미달·찬성 미달·자격 박탈 등. 다음 절차(재선거·보궐·비대위)를 함께 적음'),
    ('상태: 확인 불가', '2026-11 게시물·기사에서 이번 선거 정보를 찾지 못함(선거가 없다는 뜻은 아님)'),
    ('확인 수준', '1차 = 중선관위·총학 공식 게시물, 2차 = 언론 보도, 정황 = 간접 근거'),
    ('색', '초록 당선 · 노랑 진행·예정·결과 대기 · 빨강 무산 · 회색 확인 불가'),
    ('G열(서울권역 탭)', '11/30 확인 한 줄 요약. 시트 원래 칸(A~F)은 바꾸지 않음. 근거 링크는 서울권역_11.30조사 탭'),
]
for i, (k, v) in enumerate(lines, 1):
    lg.cell(i, 1, k).font = Font(bold=True); lg.cell(i, 2, v).alignment = Alignment(wrap_text=True, vertical='top')
lg.column_dimensions['A'].width = 24; lg.column_dimensions['B'].width = 100
wb.save(out)
print('저장', out, '결과 행', len(res))
