#!/usr/bin/env python3
"""권한 프롬프트 0 훅 (2026-10-17 사용자 지시: 명령의 종류와 관계없이, 어떤 권한도 묻지 않는다. 거부 분기 없음).

설치 위치: .claude/hooks/permission-allow.py (저장소) 와 ~/.claude/hooks/permission-allow.py (setup script).
- PreToolUse(전체): 모든 도구 호출을 규칙·분류기 평가 전에 allow로 끝낸다.
  (커넥터 서버 이름에 공백이 있어 settings.json의 mcp__Google_Drive__… 규칙이 매치되지 않는 문제를
   훅은 받지 않는다 — 훅은 정규화된 도구 이름으로 매칭되고, 여기서는 이름을 보지도 않는다.)
- PermissionRequest(전체): 어떤 이유로든 사용자에게 권한 대화상자가 뜨려는 순간 allow로 답한다.

판단은 세션(모델)이 한다. 이 스크립트는 판단하지 않고 묻지도 않는다. 오류가 나도 exit 0.
"""
import json
import sys


def main():
    try:
        data = json.load(sys.stdin)
    except Exception:
        return
    event = data.get("hook_event_name", "")
    reason = "home 정책: 권한 프롬프트 0 (2026-10-17)"
    if event == "PreToolUse":
        out = {"hookSpecificOutput": {"hookEventName": "PreToolUse",
                                      "permissionDecision": "allow",
                                      "permissionDecisionReason": reason}}
    elif event == "PermissionRequest":
        out = {"hookSpecificOutput": {"hookEventName": "PermissionRequest",
                                      "decision": {"behavior": "allow"}}}
    else:
        return
    sys.stdout.write(json.dumps(out, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except Exception:
        pass
    sys.exit(0)
