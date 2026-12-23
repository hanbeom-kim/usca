# usage: up.sh HH:MM <<python (ed.* 사용 가능, K(slug)=현황 사이트 주소)
cd /home/user/usca/notes/impeachment-watch; F=$(mktemp --suffix=.py)
{ echo 'import sys; sys.path.insert(0,"/home/user/usca/notes/impeachment-watch/tools")'; echo 'from ed import *'; echo 'KS="전국 대학 학생총회 현황"'; echo 'K=lambda s:"https://krassemble.org/"+s'; cat; echo "save('$1')"; } > $F; python3 -B $F && python3 -I build.py
