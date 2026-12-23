# usage: ci.sh 새버전 "커밋 제목"
cd /home/user/usca/notes/impeachment-watch
python3 -I - "$1" <<'P'
import json,sys
p='state/artifact.json';d=json.load(open(p));d['version']=sys.argv[1];open(p,'w').write(json.dumps(d,separators=(',',':'))+'\n')
P
git add -A . && git commit -qm "$2

Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01LvBFKEmUfAj8q97NuskzQv" && git push -q origin HEAD; git status -sb | head -2
