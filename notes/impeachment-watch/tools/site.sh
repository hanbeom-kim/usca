# usage: SCH="이름들" site.sh 'HHMM정규식' slug...  (뉴스·현황 사이트·방송 제목/채팅)
cd /home/user/usca/notes/impeachment-watch; S=$(mktemp -d); H=$1; shift; git pull --ff-only 2>&1|tail -1; TZ=Asia/Seoul date +%H:%M
QS=("학생총회 속보" "학생총회 가결" "학생총회 정족수" "학생총회 개회" "총궐기 신촌"); for x in $SCH; do QS+=("$x 총회"); done
(timeout 45 python3 -B tools/q.py "${QS[@]}" 2>&1|grep -E "^($H)"|cut -c1-150|sort -u -t'|' -k3,3 >$S/q)&
(timeout 45 python3 -I collect.py site 2>/dev/null|grep -E 'krassemble.org \||바뀜|khu-sga|집계'|cut -c1-600 >$S/s)&
(timeout 40 python3 -B tools/kr2.py "$@" >$S/k)&
(timeout 45 python3 -I collect.py comm 2>&1|grep -v '새 글 없음'|grep -E '표결|가결|부결|폐회|명\?'|cut -c1-120|head -20 >$S/m)&
(timeout 60 python3 -I collect.py press now >$S/p 2>&1)&
(timeout 80 python3 -I collect.py count >$S/c 2>&1; timeout 80 python3 -I collect.py live >$S/l 2>&1)& wait
cat $S/q; echo ==SITE; cat $S/s $S/k; echo ==COMM; cat $S/m; echo ==COUNT; grep -v '^ *\[고정\]' $S/c|cut -c1-160|grep -vE '^  [^ ].* \| ' | head -30; echo ==PRESS; cut -c1-900 $S/p; echo ==LIVE; cut -c1-190 $S/l|grep -v '구글 뉴스 제목'|head -16
