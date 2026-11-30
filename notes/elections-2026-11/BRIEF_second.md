# 5단계 브리프: 보충 조사 (2026-11-30)

1차 판정에서 '확인 불가'나 '개표 대기'가 나온 학교를 다시 찾는다. 판정 규칙·상태 라벨·출력 형식은 `/home/user/usca/notes/elections-2026-11/BRIEF_judge.md`를 그대로 따른다(먼저 읽는다). 1차 결과는 `/home/user/usca/notes/elections-2026-11/results_all_v1.json`(키 = 시트 행 번호)에 있고, 그 `checked`에 적힌 곳은 다시 보지 않아도 된다.

찾는 것: **2026년 11월(전후)에 치르는, 2027년에 활동할 총학생회장단 선거**. 작년 11월·올해 3월 선거는 대상이 아니다.

## 1차에서 못 본 경로 (우선순위 순)
1. 학내 언론 웹사이트 기사 목록·검색: 스크립트 접속이 403이면 `cd /tmp && node /home/user/usca/notes/elections-2026-11/tools/fetch_page.js "<기사목록 또는 검색 URL>"`. ndsoft 계열 신문은 `<도메인>/news/articleList.html?sc_area=A&view_type=sm&sc_word=총학생회` 꼴의 검색 URL이 있다.
2. 학교 공식 홈페이지의 학생자치·공지 게시판(선거 공고·당선 공고가 학교 게시판에 올라오는 학교가 있다).
3. 이미지에 태그된 선본·중선관위 계정, 또는 흔한 이름 꼴(`<영문약칭>_vote`, `_election`, `_council`, `_stu`)을 `bash /home/user/usca/notes/elections-2026-11/tools/ig_one.sh <handle> <행번호>`로 확인(학교당 2개까지). 결과에 최근 6개 게시물의 이미지 경로가 나오면 Read로 연다.
4. `python3 -I /home/user/usca/notes/elections-2026-11/tools/naver_q.py "<검색어>"`로 다른 낱말(예: '<약칭> 총학 당선', '<약칭> 선거운동본부', '<약칭> 학생회 선거 공고').
5. WebSearch는 학내 언론 웹사이트 주소를 찾을 때만 쓴다.

새로 찾은 것이 없으면 1차 판정을 그대로 두되 `checked`에 이번에 본 곳을 더한다.

## 출력
`/home/user/usca/notes/elections-2026-11/results2/<배치>.json` — BRIEF_judge.md와 같은 형식(학교마다 객체 전체). 도구 호출은 학교당 3~5회, 전체 40회 안팎. 마지막 답은 한 줄.
