# 매시간 수집 한 번에(병렬, 40초쯤). usage: hr.sh '<q.py 시각 정규식 예: ^(135|14)>' '<new 시각 정규식 예: 12-25 (13:5|14)>'
cd /home/user/usca/notes/impeachment-watch; git pull -q --ff-only; T=$(mktemp -d)
for c in new press brief live; do timeout 50 python3 -I collect.py $c >$T/$c 2>&1 & done
timeout 50 python3 -B tools/q.py "조희대 탄핵 민주당 의원" "조희대 탄핵 국민의힘" "김민석 대표 탄핵" "장동혁 탄핵" >$T/p1 2>/dev/null &
timeout 50 python3 -B tools/q.py "대통령 대법원장 탄핵 청와대" "조희대 탄핵 여론조사" "대법원장 탄핵 사설" "조희대 탄핵 칼럼" >$T/p2 2>/dev/null &
timeout 50 python3 -B tools/q.py "헌재 탄핵심판 조희대" "탄핵소추단 헌재" "대법원장 탄핵 학생총회" "총학생회 공동행동" >$T/p3 2>/dev/null &
timeout 50 python3 -B tools/q.py "조국혁신당 개혁신당 탄핵" "탄핵 찬성 파면 촉구" "제주대 총회" "대법원장 탄핵 집회" >$T/p4 2>/dev/null &
wait; TZ=Asia/Seoul date +%H:%M; echo ==NEW; sed '/커뮤니티 새/,$d' $T/new | grep -E "$2" | cut -c1-115
echo ==Q; cat $T/p[1-4] | grep -E "$1" | grep "v/$(TZ=Asia/Seoul date +%Y%m%d)" | sort -u -t'|' -k3,3 | sort | cut -c1-165
echo ==P; tail -3 $T/press | cut -c1-300; head -c 400 $T/brief; tail -4 $T/live | cut -c1-300; rm -r $T
