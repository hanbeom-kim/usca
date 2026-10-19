---
description: 과제 시작 — "과제 | 재료 | 결과물"을 받아 구조화 → 모델 배정 → 실행 → 검수 → 보고 루프를 돈다
argument-hint: 과제 | 재료 위치 | 결과물 형식·위치
---
입력 `$ARGUMENTS`를 `과제 | 재료 | 결과물`로 나눈다(없는 칸은 추론하되 결과물 위치 기본값은 Drive `claude/<project>/out`).

1. **구조화 표를 먼저 출력**한다(실행 전): 단계 · 담당 모델(Haiku/Sonnet/Opus/Fable) · 입력 · 출력 · 완료 기준. 뼈대(목차·분류 체계·장표 메시지)가 필요한 과제면 뼈대도 여기서 메인이 직접 만든다. 규모는 `.claude/rules/models.md`의 규모 규칙(단독 / 에이전트 1~3 / 워크플로우).
2. 재료를 찾는다: Drive 폴더 ID는 `drive/folders.json`, file_id는 `drive/inventory.csv`·`index/drive-index.md`, 앱 업로드는 `/mnt/user-data/uploads/`. 큰 파일은 메인이 읽지 않고 summarizer(sonnet)에게 읽힌다.
3. 표대로 위임한다. 모든 Agent 호출에 모델을 지정한다. 맞는 스킬(`report`·`research-brief`·`card-news`·`html-page`·`deck`·`official-letter`·`fiction`)이 있으면 그 스킬의 단계와 완료 기준을 쓴다.
4. 검수: 각 산출물을 스킬의 "완료 기준·검수"로 확인한다. 미달이면 같은 워커에게 수정 지시(최대 2회), 그래도 미달이면 미달 상태로 보고.
5. 보고: 한 문단(무엇을·어디에·다음 할 일) + 단계별 모델 한 줄 + 검수 잔여 + 워커 토큰 합계(`notes/usage.md`에 한 줄 추가).
묻지 않는다. 판단이 안 서는 항목은 "미정"으로 두고 진행한다.
