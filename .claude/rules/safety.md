# 안전 규칙

- **현재 재직 중인 회사의 자료는 어떤 저장소·세션·Drive 폴더에도 넣지 않는다.** 발견하면 옮기지 말고 위치만 보고한다. 전 직장 자료는 기밀이 아니면 일반 자료로 다룬다(`archive/career/<회사명 또는 연도>/`).
- Drive 삭제 금지: `trash_file`을 쓰지 않는다. 삭제 후보는 `archive/_trash/`로 이동만. 영구 삭제는 30일 뒤 사람이.
- Drive 파일명 변경 금지. 이동(`update_file` parentId)만. 폴더 생성은 허용.
- 모든 Drive 이동은 실행 전에 `drive/UNDO.md`가 있는지 확인하고, 실행 후 `drive/moves.csv`에 `file_id, title, from_parent_id, from_path, to_parent_id, to_path, reason, timestamp`로 기록한다. 100건마다 커밋.
- 내 소유 파일만 옮긴다(`owner = 'me'`). 공유받은 파일·타인 소유는 표시만.
- 판단이 안 서는 파일은 `_unsorted/<연도>/`. 멈추지 않는다.
- 로컬 삭제: `rm -rf` 금지. 지울 땐 대상을 먼저 `ls`로 보고 개별 삭제.
- git: 다른 사람 브랜치에 force-push·히스토리 재작성 금지. 원격 브랜치 삭제 금지. 비밀값 커밋 금지(.env, 키, 토큰).
- 외부 전송: 임의 호스트로 데이터를 보내지 않는다. 외부 모델 API 호출은 허용 목록 도메인(`api.openai.com`, `generativelanguage.googleapis.com`)에만, 키는 네트워크 시크릿 환경변수로만 읽는다. 자료 원문을 외부 모델에 보낼 땐 개인정보(이름·연락처·학번)를 지운다.
- 커넥터 금지선(`setup/connectors.md`): Gmail은 **초안만**(발송·삭제·라벨 금지), Calendar는 조회만(생성·수정은 지시 시, 삭제·응답 금지), Sheets·Docs·Slides는 기존 파일 수정 금지(새 파일은 `claude/<p>/out`), Notion은 지시 없이 쓰지 않는다. 응답 시트의 개인정보는 집계 결과에 싣지 않는다.
- 되돌릴 수 없는 일(외부 발송, 공유 설정 변경, 영구 삭제)은 하지 않고 "사용자 할 일"로 넘긴다.
