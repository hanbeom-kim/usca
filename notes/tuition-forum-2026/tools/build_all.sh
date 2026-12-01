#!/usr/bin/env bash
# 기획안 v2 docx 2회 빌드: 1회차 렌더로 각 H1의 쪽 번호를 찾아 목차에 넣는다.
# 사용: build_all.sh <원본.docx> <원고.md> <출력.docx> <작업폴더>
set -euo pipefail
SRC="$1"; MD="$2"; OUT="$3"; WK="$4"
TOOLS="$(cd "$(dirname "$0")" && pwd)"
mkdir -p "$WK"
python3 -I "$TOOLS/build_docx.py" "$SRC" "$MD" "$WK/pass1.docx"
(cd "$WK" && timeout 180 soffice --headless --convert-to pdf pass1.docx >/dev/null 2>&1)
PAGES=$(python3 -I "$TOOLS/find_pages.py" "$MD" "$WK/pass1.pdf")
echo "pages: $PAGES"
python3 -I "$TOOLS/build_docx.py" "$SRC" "$MD" "$OUT" --pages "$PAGES"
cp "$OUT" "$WK/final.docx"
(cd "$WK" && timeout 180 soffice --headless --convert-to pdf final.docx >/dev/null 2>&1)
python3 -I "$TOOLS/find_pages.py" "$MD" "$WK/final.pdf" --check "$PAGES"
