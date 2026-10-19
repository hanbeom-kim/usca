# docs/

산출물의 **텍스트 원본**(md·csv)을 둔다. docx·pptx·pdf·png 같은 바이너리는 Drive `claude/<project>/out`에만.

```
docs/
  research/   리서치 브리프   YYYY-MM-DD_<주제>.md
  letters/    공문·안내문     YYYY-MM-DD_<제목>.md
  decks/      덱 스토리라인   YYYY-MM-DD_<주제>.md
  pages/      단일 HTML 페이지 원본
  notes/      회의 메모·결정
```

## 반입 자료 색인 (2026-10-19, home `setup/pending/usca/docs/`에서 — 관리 세션 5)

모든 문서 첫 3 줄은 출처·처리·상태 머리글이다(지우지 않는다). 원자료는 claude.ai 내보내기(2026-10-17)의 프로젝트 「전총협 등록금 공지」「전총협 정관」. 대외비 원본(비공개 규칙 문서, 타임라인 원본)은 넣지 않았다.

| 파일 | 원 문서 | 상태 | 주의 |
|---|---|---|---|
| tuition/02-existing-notices.md | 등록금 공지 02 기존 공지 전문 | 원문 그대로 | 문체 참고용, 금지 표현 포함. 번호·링크·실명 치환 |
| tuition/03-key-documents-summary.md | 등록금 공지 03 핵심 문서 요약 | 원문 그대로 | 미검증. 원문 PDF 대조 전 인용 금지 |
| tuition/glossary.md | 등록금 공지 05 용어·인물·형식 | 원문 그대로 | 인물은 역할로, 번호는 [연락처] |
| tuition/06-notice-draft-v1-20260907.txt | 등록금 공지 06 공지 초안 v1.3 | 원문 그대로 | 【확인】 4 곳 유지. 게시 확정본 아님. 게시용 새 공지는 `notices/`에 새 파일 |
| tuition-timeline.md | 등록금 공지 01 타임라인 | 발췌 | 공개 가능한 행만 |
| charter/CONTEXT.md | 정관 파생 | 파생 | 진단 6 개·설계 권고 10 개·미확인 8 건 |

정관 01 현행 회칙 전문 ~ 09 개정 추진안은 home 저장소 `docs/usca/bylaws/`에 있다(2026-10-18 반입). `bylaw` 스킬은 그 경로와 여기 `charter/`를 함께 참조한다.
