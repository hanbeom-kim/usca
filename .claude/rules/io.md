# 입출력 규칙

- 재료는 Drive `claude/<project>/in`. 앱에서 올린 파일은 `/mnt/user-data/uploads/`. 두 곳 밖의 자료는 `index/`의 색인에서 위치를 찾아 세션이 직접 읽는다(아래 'Drive 읽기').
- 결과물은 Drive `claude/<project>/out`. 파일명 `YYYY-MM-DD_<주제>_v<n>.<ext>` (예 `2026-10-17_정관개정_쟁점정리_v1.docx`). 띄어쓰기 대신 `_`.
- 같은 주제를 고치면 `v<n>`을 올린다. 기존 파일을 덮어쓰지 않는다.
- 텍스트 원본(md·txt·csv)은 저장소에 커밋한다. 결과물이 docx·pptx·pdf·png면 그 원본 md/html도 함께 커밋한다.
- 바이너리(이미지·pptx·pdf·zip)는 커밋하지 않는다. Drive로.
- Drive 폴더 ID는 `drive/folders.json`(home 저장소)에 있다. 검색으로 다시 찾지 않는다.
- Drive 올리기: `create_file`(`parentId`=out 폴더 ID). 텍스트는 `textContent`, 바이너리는 `base64Content`, Google 형식 변환은 `disableConversionToGoogleType: true`로 막는다.
- Drive 읽기: 먼저 `drive/inventory.csv`(또는 `index/drive-index.md`)에서 file_id를 찾고 `read_file_content`. 인벤토리를 다시 긁지 않는다. 긁어야 하면 `drive/tools/ingest.py`.
- **발행은 `python3 -I tools/publish.py <md> --project <p> --topic <주제> --version <n>`**(파일명 규칙 강제, pandoc docx·html, pdf는 Playwright 인쇄, `out/<p>/`에 산출·manifest에 sha256·Drive out 폴더 ID; 업로드는 하지 않는다).
- **큰 파일 Drive 올리기는 파일 참조로(2026-11-12 실측).** `create_file`의 `base64Content`에 `sha256:<sha256sum 64자>:<절대 경로>`를 넣으면 앱이 내용을 채운다(md 311 KB·pdf 741 KB 크기 일치). base64를 직접 타이핑하지 않는다. md도 `contentMimeType: text/markdown`으로 같은 방식.
- 변환 도구: md→docx/pdf는 pandoc, pptx는 pptx 스킬, html→png는 Playwright(Chromium 사전 설치), 이미지는 ImageMagick.
- 결과물을 올린 뒤 채팅 보고에 Drive 경로와 파일명을 적는다.
- 사용자가 폰에서 열거나 붙여 넣을 산출물(md·txt)은 저장소 경로와 함께 Artifact 링크(또는 Drive 링크)로도 최종 보고에 준다. iOS 앱은 저장소의 한글·긴 경로 파일을 열지 못할 때가 있다.
- **HTML 결과물(안내 페이지·카드뉴스 미리보기·보드·대시보드)은 `Artifact` 도구로 발행하고 그 링크를 보고에 적는다(2026-10-18 사용자: iOS에서 HTML을 바로 보고 싶다).** 아티팩트는 비공개 기본값이고 폰의 Claude 앱·Safari에서 바로 열린다. 사용자는 https://claude.ai/code/artifacts 한 곳에서 전부 찾는다. Drive `out`의 .html은 보존용 사본이다(Drive 앱은 HTML을 렌더링하지 않는다). 다른 사람에게 보낼 페이지는 공유 설정 변경이 필요하므로 "사용자 할 일"에 남긴다. 같은 페이지를 고칠 때는 같은 파일 경로(또는 `url`)로 다시 발행해 링크를 유지한다.
- **나에게 보내는 보고·문서형 아티팩트(HTML 페이지·읽기용 보고서·브리프 페이지) 기본 사양(2026-11-12 사용자 "앞으로 나한테 개인적으로 전달하는 … 무조건"):** 세 가지를 완료 기준에 넣고, 워커(designer 등) 브리프에도 그대로 적는다. 카드뉴스·공문처럼 남에게 가는 산출물과 팀·사측 지정 형식(PM 템플릿 등)은 그 형식이 우선한다.
  1. **글꼴 골자: SBA 관련은 프리젠테이션(Freesentation), 그 밖의 모든 것은 프리텐다드(Pretendard).** 본문·제목의 기본 글꼴이 이것이고, 숫자·코드·보조 라벨에 다른 글꼴을 곁들이는 것은 허용한다. 아티팩트는 Google Fonts 외 외부 글꼴을 막으므로 `setup/fonts/freesentation-subset.css`·`setup/fonts/pretendard-subset.css`(한글 2,350자 서브셋 data URI `@font-face`)를 `<style>` 맨 앞에 그대로 넣는다. 서브셋 밖 글자는 시스템 글꼴로 대체되도록 대체 스택(`-apple-system, "Apple SD Gothic Neo", sans-serif`)을 함께 적는다.
  2. **아이폰 11 Pro·12 mini 기준 모바일 가독성.** 두 기기 모두 화면 375×812 CSS px(3× 레티나, 노치·홈 인디케이터 있음)이다. 375 px 폭에서 가로 스크롤 0, 좌우 여백 `max(16px, env(safe-area-inset-*))`, 본문 16~17 px·줄 간격 1.6~1.75, 표는 3 열 넘으면 카드·띠로 풀거나 자체 가로 스크롤, 고정 요소는 노치·홈 인디케이터 안전 영역 밖에 둔다. 점검은 Playwright `viewport 375×812, deviceScaleFactor 3`(라이트·다크)로 한다.
  3. **목차 위치 표시·빠른 이동(필수).** 읽는 중 어느 위치에서든 ① 지금 어느 절에 있는지(현재 절 이름과 전체 중 몇 번째인지)가 화면에 항상 보이고 ② 한 번 눌러 목차를 열어 원하는 절로 바로 이동할 수 있어야 한다. 기본 구현은 화면 위에 붙는 얇은 막대(현재 절 이름 + 진행률) → 누르면 목차 패널이 열리고 현재 절이 강조되며, 항목을 누르면 그 절로 이동하고 패널이 닫힌다. 현재 절 판정은 IntersectionObserver, 이동은 `#절id` 앵커(`scroll-margin-top`으로 막대 높이만큼 띄움)로 하고, 스크립트가 꺼져도 앵커 목차로 이동은 되게 한다. 재사용 부품은 `setup/page-kit/`.
- 복붙용 텍스트(지침·프롬프트·세션 첫 메시지·카톡 공지)는 문서 속 코드 블록이 아니라 각각 별도 파일로 준다. 사용자가 파일을 열어 전체 복사만 하면 되게 한다(2026-10-17 claude.ai 메모리 반영).
- Drive 커넥터 한계(2026-10-17 실측): `download_file_content`는 10 MB 상한이고, 실제로는 원본 약 3 MB(base64 약 4 M자)를 넘으면 MCP 연결이 끊긴다. 큰 파일은 노트북에서 2.5 MB 조각으로 나눠 올리고 조각별로 받는다(`setup/laptop/README.md`). `search_files` 페이지 경계 중복은 id로 제거한다.
- **큰 MCP 결과는 컨텍스트에 들어오지 않는다(2026-10-26 실측).** 약 25,000 토큰을 넘는 도구 결과는 하네스가 `~/.claude/projects/<slug>/<세션>/tool-results/mcp-<서버>-<도구>-<ts>.txt`에 저장하고 "exceeds maximum allowed tokens. Output has been saved to <경로>" 한 줄만 돌려준다. 2.5 MB 조각·매니페스트는 verifier(sonnet)가 받아 그 파일을 `python3 -I`로 json.load → `content` 키 base64 디코드한다(워커 컨텍스트 비용 거의 0). 작은 결과는 통째로 오므로 Write로 .b64에 옮긴 뒤 디코드.
- **`search_files` 날짜 질의(`createdTime`·`modifiedTime > …`)는 pageSize 1000에서 페이지네이션이 깨진다(2026-10-26 실측: 28쪽 중 고유 1,101건, 한 쪽 안에서도 중복).** 대량 열거는 `parentId = '<id>'` 폴더 BFS(`drive/tools/ingest.py --next/--result`, 첫 페이지 5건이라 폴더당 2회)만 쓴다. rclone이 올린 파일은 `modifiedTime`이 원본 수정시각이므로 유입 확인은 `createdTime`으로.
- 노트북 → Drive 대량 반입은 rclone(`setup/laptop/`): `--tpslimit 8 --transfers 8`, Drive 데스크톱은 그동안 일시중지. 반입 인벤토리는 Drive를 다시 긁지 않고 rclone 매니페스트(`claude/home/in/laptop-reports/manifest-*.json`)로 만든다.
