#!/usr/bin/env bash
# SessionStart 훅(단일 저장소 세션에서만 settings.json이 읽힌다). 1초 안에 끝나는 요약만 출력한다.
cd "${CLAUDE_PROJECT_DIR:-.}" 2>/dev/null || exit 0
echo "[session-start] 운영 모델: Fable 메인 + ultracode. 꺼져 있으면 /effort ultracode. 루프: 구조화 → 모델 배정 → 검수 → 보고 (.claude/rules/models.md)"
if [ -f STATUS.md ]; then
  echo "[session-start] STATUS: $(grep -m1 '^현재 단계' STATUS.md)"
  echo "[session-start] 진행 중: $(grep -c '^- \[~\]' STATUS.md)건, 사용자 할 일 미완: $(grep -c '^- \[ \]' STATUS.md)건"
fi
if [ -d /mnt/user-data/uploads ] && [ -n "$(ls -A /mnt/user-data/uploads 2>/dev/null)" ]; then
  echo "[session-start] 업로드 파일: $(ls /mnt/user-data/uploads | head -5 | tr '\n' ' ')"
fi
exit 0
