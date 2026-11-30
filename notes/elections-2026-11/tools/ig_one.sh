#!/bin/bash
# 새로 찾은 인스타 계정 하나를 수집(최근 6개 게시물 이미지)하고 OCR: bash ig_one.sh <handle> <행번호>
D=/home/user/usca/notes/elections-2026-11
echo "[{\"row\":$2,\"school\":\"\",\"handle\":\"$1\",\"role\":\"추가\"}]" > /tmp/ig_one_$1.json
cd /tmp && node $D/tools/ig_batch.js /tmp/ig_one_$1.json $D/igdata 1 && python3 -I $D/tools/fix_ids.py $D/igdata >/dev/null && bash $D/tools/ocr.sh $D/igdata/$1
python3 -I -c "
import json,os
d=json.load(open('$D/igdata/$1/profile.json'))
print(d.get('header'))
for r in d.get('recent',[]):
    t=r.get('file','')[:-4]+'.txt'
    s=open(t).read().replace(chr(10),' ')[:300] if os.path.exists(t) else ''
    print(r['taken_kst'], r['url'], r.get('file'), '|', s)
"
