# 고려대 대자보 아카이브 「2026헌나1」 전수 열람 (2026-12-13)

- 대상: https://kuposterarchive.studentgovernance.com/2026헌나1/ — 40건, 사진 60장(2026. 12. 9.~12. 12.)
- 결과: `docs/statements/2026-12-13_고려대대자보_탄핵소추_40건정리.md`, 아티팩트 「고려대 대자보 40건: 대법원장 탄핵소추」(d0fbae8e-b4ab-47b1-8b9e-b1252dbca74b, https://claude.ai/artifact/SokpGco3o8GrfLi6rghULa)
- 분류: 탄핵소추 비판 35·지지 3(23·37·40)·기타 2(38·39). 메인이 16을 기타→비판으로 고침(`synth.json` override).
- 다시 만들기: 사이트의 `data.js`를 받아 `window.ARCHIVE_DATA` JSON을 꺼내 날짜순 번호(no)를 붙인 `posters.json`을 만든다(전문·서명이 있어 저장소에 넣지 않았다). `batch/b1.json`·`b2.json`은 대자보별 요약(sonnet), `synth.json`은 메인 종합. Pretendard 1.3.9(npm)를 `font/pkg`에 풀고 `python3 -I tools/build.py <작업폴더> <out.html> <out.md>` → 페이지 글자만 서브셋해 data URI로 넣는다. 점검은 `node tools/shot.js`(375×812, 라이트·다크).
