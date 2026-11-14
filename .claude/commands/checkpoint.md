---
description: 체크포인트 — 변경 사항을 커밋·푸시하고 STATUS.md의 진행 상황을 갱신한다
---
1. `git status --short`로 변경 파일을 확인한다. 바이너리(png·pptx·pdf·zip·docx)가 섞여 있으면 커밋에서 빼고 Drive `out`으로 보낼 목록에 적는다.
2. `STATUS.md`의 "마지막 갱신"·"현재 단계"·"진행 상황"을 지금 상태로 고친다. "마지막 갱신"과 "현재 단계"에는 지금 것 하나만 두고, 바꾸기 전 내용은 `notes/status-history/<날짜>.md`로 옮긴다. 미완 루프가 있으면 "재시작 절차"에 재개 명령을 적는다.
2-1. (home 저장소일 때) 이번 변경에 `.claude/agents`·`rules`·`hooks`·`settings.json`·`commands/{task,checkpoint,status}.md`가 있으면 `notes/backlog.md` D절에 "sba·usca 재적용(`templates/project/README.md` 절차)" 한 줄이 열려 있는지 보고, 없으면 추가한다.
3. 이번 과제에서 띄운 워커의 모델·토큰을 `notes/usage.md`에 한 줄 추가한다(home 저장소일 때).
4. `git add -A && git commit -m "Phase <X>: <무엇을 어디까지>"` 후 `git push -u origin <현재 브랜치>`.
5. 채팅에 한 줄: 커밋 해시, 바뀐 파일 수, 다음에 할 일.
