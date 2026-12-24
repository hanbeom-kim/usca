# usage: SCH="제주대 계명대" fld.sh '18:0' 17:40 jejunu jnu-yeosu  (짧은 현장 확인: 새 기사 시각 정규식, 진행 글을 볼 시작 시각, 현황 사이트 주소들)
cd /home/user/usca/notes/impeachment-watch; S=$(mktemp -d); H=${1//:/}; F=$2; shift 2; git pull --ff-only 2>&1|tail -1; TZ=Asia/Seoul date +%H:%M
QS=("학생총회 속보"); for x in $SCH; do QS+=("$x 총회"); done
(timeout 45 python3 -B tools/q.py "${QS[@]}" 2>&1|grep -E "^($H)"|cut -c1-150|sort -u -t'|' -k3,3 >$S/q)&
for u in "$@"; do (timeout 40 python3 -I tools/jj.py $F $u|grep -v '비공식 기록입니다'|cut -c1-420 >$S/j_$u; timeout 40 python3 -B tools/kr2.py $u|grep -E '최근.*[0-9]명'|sed 's/.*\(.\{160\}\)$/  인원 \1/' >>$S/j_$u)& done
(timeout 45 python3 -I collect.py comm 2>&1|grep -v '새 글 없음'|grep -E '표결|가결|부결|폐회|명\?'|cut -c1-130|head -8 >$S/m)&
(timeout 50 python3 -I collect.py press now 2>&1|grep -v '새 기사 0건'|cut -c1-700 >$S/p)&
(timeout 50 python3 -I collect.py count 2>&1|grep -E '^## |명|\[운영\]'|cut -c1-150|head -12 >$S/c)& wait
cat $S/q; for u in "$@"; do echo "== $u"; cat $S/j_$u; done; echo ==COMM; cat $S/m; echo ==COUNT; cat $S/c; echo ==PRESS; cat $S/p; git status -s
