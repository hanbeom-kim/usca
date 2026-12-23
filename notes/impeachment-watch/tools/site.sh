# usage: SCH="이름들" site.sh 'HHMM정규식' slug...  (뉴스·현황 사이트·방송 제목/채팅)
cd /home/user/usca/notes/impeachment-watch; S=$(mktemp -d); H=$1; shift; git pull --ff-only 2>&1|tail -1; TZ=Asia/Seoul date +%H:%M
QS=("학생총회 속보" "학생총회 가결" "학생총회 정족수" "학생총회 개회" "총궐기 신촌"); for x in $SCH; do QS+=("$x 총회"); done
(timeout 45 python3 -B tools/q.py "${QS[@]}" 2>&1|grep -E "^($H)"|cut -c1-150|sort -u -t'|' -k3,3 >$S/q)&
(timeout 45 python3 -I collect.py site 2>/dev/null|grep -E 'krassemble.org \||바뀜|khu-sga|집계'|cut -c1-600 >$S/s)&
(timeout 40 python3 -B tools/kr.py "$@"|sed -E 's/진행 시간 시각 소집부터.*최근 진행/ 최근 진행/; s/새 소식이 있습니다. 눌러서 새로 고침//; s/본문으로 건너뛰기 전국 학생총회 전국 현황 공유하기 ?//; s/공유하기 내 학교로 저장.*안건과 표결/ | 안건/; s/시간순으로 모두 보기.*//'|cut -c1-620 >$S/k)&
(timeout 45 python3 -I collect.py comm 2>&1|grep -v '새 글 없음'|grep -E '표결|가결|부결|폐회|명\?'|cut -c1-120|head -20 >$S/m)&
(timeout 80 python3 -I collect.py count >$S/c 2>&1; timeout 80 python3 -I collect.py live >$S/l 2>&1)& wait
cat $S/q; echo ==SITE; cat $S/s $S/k; echo ==COMM; cat $S/m; echo ==COUNT; grep -v '^ *\[고정\]' $S/c|cut -c1-160|head -40; echo ==LIVE; cut -c1-200 $S/l|head -24
