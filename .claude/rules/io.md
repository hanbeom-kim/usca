# 입출력 규칙

- 재료는 Drive `claude/<project>/in`. 앱에서 올린 파일은 `/mnt/user-data/uploads/`. 두 곳 외의 자료는 `index/`의 색인에서 찾아 요청한다.
- 결과물은 Drive `claude/<project>/out`. 파일명 `YYYY-MM-DD_<주제>_v<n>.<ext>` (예 `2026-10-17_정관개정_쟁점정리_v1.docx`). 띄어쓰기 대신 `_`.
- 같은 주제를 고치면 `v<n>`을 올린다. 기존 파일을 덮어쓰지 않는다.
- 텍스트 원본(md·txt·csv)은 저장소에 커밋한다. 결과물이 docx·pptx·pdf·png면 그 원본 md/html도 함께 커밋한다.
- 바이너리(이미지·pptx·pdf·zip)는 커밋하지 않는다. Drive로.
- Drive 폴더 ID는 `drive/folders.json`(home 저장소)에 있다. 검색으로 다시 찾지 않는다.
- Drive 올리기: `create_file`(`parentId`=out 폴더 ID). 텍스트는 `textContent`, 바이너리는 `base64Content`, Google 형식 변환은 `disableConversionToGoogleType: true`로 막는다.
- Drive 읽기: 먼저 `drive/inventory.csv`(또는 `index/drive-index.md`)에서 file_id를 찾고 `read_file_content`. 인벤토리를 다시 긁지 않는다. 긁어야 하면 `drive/tools/ingest.py`.
- 변환 도구: md→docx/pdf는 pandoc, pptx는 pptx 스킬, html→png는 Playwright(Chromium 사전 설치), 이미지는 ImageMagick.
- 결과물을 올린 뒤 채팅 보고에 Drive 경로와 파일명을 적는다.
