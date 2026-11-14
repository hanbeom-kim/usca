# usca

전국총학생회협의회(전총협) 활동 지원. 이 저장소는 **맥락과 산출물 규칙**만 둔다. 공통 역량(에이전트·규칙·스킬)은 `home` 저장소가 원본이고 여기엔 복사본(`.claude/agents`, `.claude/rules`, `.claude/settings.json`)이 있다. 바꿀 땐 home에서 바꾸고 `templates/project/apply.sh`로 다시 적용한다.

## 프로젝트
- 정식 명칭: 전국총학생회협의회(전총협)
- 내 역할: 학생자치협력국장
- 구성원·역할: 현행 직제(정관 개정 전, 2026-08-24 회의 참석 기준)는 사무총장·학생자치협력국·교류운영국(국장·차장)·미디어홍보국·권역(경기권역장·경기권역 부의장·대전세종권역장). 정관 개정안은 의장·부의장을 두지 않는 방향이다(`docs/charter/2026-10-30_확정전제와_남은결정.md`). 정관 개정은 사무총장과 학생자치협력국장이 함께 맡는다(2026-08-24). 개인별 명단은 미정(2026-10-30 반입 자료 근거: `docs/charter/2026-10-30_집행부회의록_0824_0928.md` 12행 '참석 직함 약어'). 대외 연락처는 `usca.korea@gmail.com`·인스타그램 `@usca_korea` — 대외 문서에 개인 번호 대신 쓴다(`docs/major-choice/2026-10-30_사업개요_일정_문안정리.md`)
- 주요 산출물: 공문·안내문, 설문 설계·결과 정리, 정관 개정 자료, 간담회 의제 정리, 카드뉴스
- 진행 상황: `STATUS.md`. 산출물 원본(md)은 `docs/`. 반입 자료 색인은 `docs/README.md`(2026-10-19: `tuition/`·`tuition-timeline.md`·`charter/CONTEXT.md`; 정관 01~09 전문은 home `docs/usca/bylaws/`; 2026-10-30: `sources/`·`charter/2026-10-30_*`·`major-choice/`). 정관 작업 최신 기준은 `docs/charter/2026-10-30_확정전제와_남은결정.md`(합의체 대표·회비 없음 — `CONTEXT.md`의 직선 의장·연회비 권고보다 우선).
- 저장소 전용 스킬: `.claude/skills/usca-notice`(카톡·게시 공지), `.claude/skills/bylaw`(회칙·정관 개정). 공통 스킬 14개는 claude.ai 등록분(home `setup/claude-ai-skills-upload.md`). 공문은 공통 `official-letter`.
- `docs/tuition/` 원문은 미검증 — 원문 PDF 대조 전 인용 금지. 게시용 새 공지는 `docs/notices/`에 새 파일.
- 공통 자산 복사본 기준: 규칙 5·에이전트 10·훅 2(`permission-allow.py` 포함)·커맨드 3·settings.json 전부 home main 5d2bd83(2026-11-14, `templates/project/apply.sh` 재적용 — Fable 5.2 가이드 정리 반영).
- 공문 문서번호 `[공문 26-001]`: 연도 2자리-일련 3자리, 연도별 리셋. **발신 명의: 전국총학생회협의회 사무총장 최종규**(기본값, 달리 지시가 없으면 이 명의로 초안). 담당자 표기는 학생자치협력국장(나).
- 등록금심의위원회(등심위)는 겨울 일정이며 2026년 건은 종료. 등심위 자료는 Drive `archive/student-union/tuition-committee/`, 전총협 등심위 교육 세션 자료는 `archive/usca/2026/`.

## Drive 경로
- 재료: `claude/usca/in` — 내가 올린다.
- 결과물: `claude/usca/out` — Claude가 올린다. 파일명 `YYYY-MM-DD_<주제>_v<n>.<ext>`.
- 이 프로젝트의 과거 자료는 Drive `archive/usca/<연도>/`(구조는 home `drive/plan.md`). file_id는 home `drive/inventory.csv`.

## 모델 정책 (요약, 전체는 `.claude/rules/models.md`)
- 출력물은 최소 Sonnet. Opus가 주력 워커이고 디자인도 기본 Opus. Fable은 사용자가 연 세션의 메인·뼈대와 확정본의 최종 손질 1 회.
- 운영 모델: Fable 세션 + ultracode. 메인은 구조화 → 모델 배정·위임 → 검수 → 보고만 하고 긴 출력물은 Sonnet·Opus 워커가 쓴다. 모든 호출에 모델 지정, 미지정 상속 금지. 규모·비용 규칙은 `.claude/rules/models.md`.

## home 규칙 적용
- 입출력 `.claude/rules/io.md`, 한국어 `.claude/rules/korean.md`, 안전 `.claude/rules/safety.md`, 세션 `.claude/rules/session.md`.
- Drive `trash_file`은 쓰지 않는다(삭제는 되돌릴 수 없어 `archive/_trash/`로 옮기기만 한다). 바이너리는 저장소 이력이 커지므로 커밋하지 않고 Drive에 둔다.
- 질문은 모아서 한 번에. 판단이 안 서면 "미정"으로 두고 진행.

## 소통
- 한국어, 결론 먼저, 밀도 높게. 종료 시 `STATUS.md` 갱신 + 한 문단 보고.
