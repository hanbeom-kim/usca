"""1차 판정 + 보충 조사 + 반박 검토 반영 → results_final/final.json
python3 -I finalize.py <base>"""
import json, re, sys, os
base = sys.argv[1]
R = json.load(open(f'{base}/results_all_v1.json'))
for b in ('S1', 'S2'):
    for s in json.load(open(f'{base}/results2/{b}.json')):
        R[str(s['row'])] = s

def upd(row, **kw):
    R[str(row)].update(kw)

# 반박 검토(R1·R2) 반영 — 근거는 review/R1.json·R2.json
upd(4, vote_period='2026-11-23~26(25일까지 예정, 26일 18시까지 연장)')
upd(10, candidates='동력 단독(찬반 투표)')
upd(11, conflict='', detail=(R['11'].get('detail') or '') + ' 기수: 현 총학 제59대 위드(2026-11-09 동덕여대학보) → 차기 제60대 도약(2026-11-30 동덕여대학보, 2027년 1월 1일 출범).')
upd(15, approval='92.69 %(2,728/2,943표, 요건: 전체 투표수 3분의 2 이상)', vote_period='2026-11-24~26', result_date='2026-11-26 투표 종료 뒤(보도 11-30)',
    candidates='새벽 단독', confidence='2차(언론)',
    sources=[{'type': '학내언론', 'where': '서강학보 1465', 'date': '2026-11-30', 'url': 'https://sghakbo.sogang.ac.kr/news/articleView.html?idxno=1465', 'quote': '단독 후보로 출마한 선거 운동 본부 새벽이 최종 당선됐다'}] + (R['15'].get('sources') or []))
upd(17, turnout='42.69 %(투표자 3,610명, 개표 요건 투표율 40 %)', approval='찬성 83.10 %', candidates='LISTEN 단독(찬반 투표)', conflict='')
upd(20, result_date='2026-10-18(선관위 무산 공고)')
upd(22, result_date='2026-11-20(개표)', turnout='52.4 %', approval='찬성 87.9 %(누적 3,993표)')
upd(24, vote_period='2026-11-24~26(연장 11-27)')
upd(25, approval='찬성 84.09 %(8,189명), 반대 15.91 %(1,549명)', turnout='52.36 %(유권자 18,598명, 연석 선거 단위 수치)')
s26 = R['26'].get('sources') or []
upd(26, sources=[x for x in s26 if '연장투표' not in (x.get('quote') or '') and '개표 불가' not in (x.get('quote') or '')] or s26[:1],
    detail=(R['26'].get('detail') or '') + " 성신학보: '이번 선거를 통해 선발되는 자치 기구는 2027학년도 1학기부터 공식 출범'.")
upd(29, turnout='54.49 %(학생회 정기선거 전체)', next_step='2026-12-22부터 2027학년도 2학기 종강일까지 임기')
upd(30, council_no='제58대', sources=(R['30'].get('sources') or []) + [{'type': '인스타', 'where': '@yonsei_election', 'date': '2026-11-28', 'url': 'https://www.instagram.com/yonsei_election/', 'quote': "YBS 포스터 '2027 개표생중계 2026.12.3 ~ 2026.12.7'"}])
upd(31, turnout='54.7 %(8,153/14,893)', conflict='')
upd(33, candidates='단독')
upd(38, candidates='단독(총/원학생회 선거 공청회 안내의 단선 문구 기준)')
upd(41, status='결과 미확인', confidence='정황(간접)', president='', vice='', slate='',
    turnout='총선거 전체 58.76 %(11/26 23:00, 총학 단위 수치 아님)',
    detail="11-25 학교 공지(중앙선관위 명의)에 투표 단위로 총학생회가 들어 있어 총학 투표는 11-25~26에 있었다. 11-28 중앙선관위 '2026 11월 총선거 당선 공고 [중앙기구]'는 표지 한 장만 보이고(뒷장 미수집) 총학 선본·당선자 명단이 없다.")
upd(46, status='투표 중', vote_period='2026-11-30 10:00 ~ 12-01 16:00(전자투표)',
    candidates='경선 2명: 임소현(스마트경영과 유통마케팅전공 1학년), 이나경(글로벌호텔관광과 1학년)', next_step='최다득표자 총학생회장, 차득표자 부회장(총학생회선거규정 제15조 2호)')
upd(52, candidates='단독(찬반 투표)', vote_period='2026-11-19')
upd(27, status='결과 미확인')

NOTE = {
 2: '미확인(11월 공개 게시물·기사 없음)', 3: "미확인(현 37대 '담온' 계정에 선거 글 없음)", 4: "단독 '청록' 당선(11/27 공고)·제58대",
 5: '미확인(총학 계정 못 찾음·대학주보 접속 차단)', 6: '무산(고대답게 자격 박탈)·3차 재선거 3월', 7: '무산(투표율 36.1 %)·3월 재선거',
 8: '무산(투표율 49.479 %)·비대위 유지', 9: '미확인(계정·기사 없음)', 10: "단독 '동력' 당선(찬성 97.53 %)·제59대",
 11: "단독 '도약' 당선(11/20 확정)·제60대", 12: "단독 '동행' 당선(찬성 94.91 %)·제54대", 13: '미확인(현 66대 비대위·선거 공지 없음)',
 14: '미확인(서울캠 총학 선거 공지 없음, 단과대만)', 15: "단독 '새벽' 당선(92.69 %)·제54대", 16: '개표 11/30 18:15 예정(3차 연장 뒤)·제55대',
 17: "단독 'LISTEN' 당선(찬성 83.10 %)·제43대", 18: '제41대 총학생회장단 당선 공고(학교 공지 10/29)', 19: '미확인(계정·기사 없음)',
 20: '제65대 3차 선거 무산(10월)·연석회의 체제', 21: "경선 '찬란' 당선(66.4 %)·제63대", 22: "단독 '포커스' 당선(87.9 %)·제57대",
 23: '미확인(계정·기사 없음)', 24: '제42대 무산 공고(11/27)', 25: "단독 'S:KNOW' 당선(84.09 %)·11/29 확정",
 26: '제38대 2차 재선거 무산·3월 3차 재선거', 27: '선거 종료(11/27 중선관위 해산)·결과 미확인', 28: '미확인(총학 선거 기사 없음, 단과대만)',
 29: "단독 'SSUTAY' 당선(84.17 %)·제67대", 30: '3자 경선(파란·Y-not·WAVE)·투표 12/1~3', 31: "단독 'E-ffect' 당선(97.2 %)·제59대",
 32: "미확인(현 44대 '온정' 계정에 선거 글 없음)", 33: "단독 'ON:DO' 당선(91.64 %)", 34: '미확인(비상특위 계정에 선거 글 없음)',
 35: "미확인(현 43대 '청파' 계정에 선거 글 없음)", 36: '미확인(전국·서울 총학 공고 없음, 지역 총학만)', 37: '단독 당선(찬성 96.60 %)',
 38: '제31대 단선·전자투표 11/30~12/2', 39: '미확인(중선관위 최근 게시물은 단과대·동연뿐)', 40: "단독 '이룸' 당선(93.19 %)·제49대",
 41: '투표 11/25~26 종료·당선 공고 내용 미확인', 42: '제55대 입후보자 없어 무산·비대위 유지', 43: "단독 'N:TRY' 당선(92.56 %)·제61대",
 44: '단독 기호1 당선(92.47 %)', 45: '미확인(계정·기사 없음, 명지대 통합 추진)', 46: '제42대 경선 2명·전자투표 11/30~12/1',
 47: '미확인(계정·기사 없음)', 48: '미확인(계정·기사 없음)', 49: '미확인(총학 계정에 선거 글 없음)', 50: '미확인(계정·기사 없음)',
 51: '미확인(현 38대 계정에 11월 선거 글 없음)', 52: "단독 '여울' 당선(찬성 50.33 %)·제51대",
}
for r, n in NOTE.items():
    R[str(r)]['sheet_note'] = n

# 숫자와 % 사이 띄어쓰기(한국어 규칙), URL은 건드리지 않음
def fix(v):
    if isinstance(v, str) and not v.startswith('http'):
        return re.sub(r'(\d)%', r'\1 %', v)
    if isinstance(v, list): return [fix(x) for x in v]
    if isinstance(v, dict): return {k: (x if k == 'url' else fix(x)) for k, x in v.items()}
    return v
R = {k: fix(v) for k, v in R.items()}
os.makedirs(f'{base}/results_final', exist_ok=True)
json.dump(sorted(R.values(), key=lambda s: int(s['row'])), open(f'{base}/results_final/final.json', 'w'), ensure_ascii=False, indent=1)
import collections
print(len(R), collections.Counter(s['status'] for s in R.values()))
