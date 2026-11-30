#!/bin/bash
# 받은 이미지 중 .txt가 없는 것만 OCR(한국어+영어). 사용: bash ocr.sh <outdir>
export OMP_THREAD_LIMIT=1; find "$1" -name '*.jpg' | while read -r f; do t="${f%.jpg}.txt"; [ -s "$t" ] || tesseract "$f" "${f%.jpg}" -l kor+eng --psm 3 >/dev/null 2>&1; done
