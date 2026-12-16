#!/usr/bin/env python3
"""docx → pdf (LibreOffice). LibreOffice가 w:autoSpaceDE=0을 읽지 않아 숫자·한글 사이에 간격이 생기므로
odt로 한 번 바꾼 뒤 text-autospace를 끄고 pdf로 낸다. 글꼴 '맑은 고딕'은 fontconfig 별칭(Noto Sans CJK KR)으로 렌더.
사용: python3 -I render_pdf.py <입력.docx> <출력.pdf>
"""
import os
import shutil
import subprocess
import sys
import tempfile
import zipfile


def main(src, out):
    wk = tempfile.mkdtemp()
    shutil.copy(src, os.path.join(wk, "in.docx"))
    subprocess.run(["soffice", "--headless", "--convert-to", "odt", "in.docx"], cwd=wk,
                   check=True, capture_output=True, timeout=180)
    odt = os.path.join(wk, "in.odt")
    fixed = os.path.join(wk, "fix.odt")
    with zipfile.ZipFile(odt) as zin, zipfile.ZipFile(fixed, "w") as zout:
        for item in zin.infolist():
            data = zin.read(item.filename)
            if item.filename in ("styles.xml", "content.xml"):
                data = data.replace(b'text-autospace="ideograph-alpha"', b'text-autospace="none"')
            comp = zipfile.ZIP_STORED if item.filename == "mimetype" else zipfile.ZIP_DEFLATED
            zout.writestr(item, data, compress_type=comp)
    subprocess.run(["soffice", "--headless", "--convert-to", "pdf", "fix.odt"], cwd=wk,
                   check=True, capture_output=True, timeout=180)
    shutil.copy(os.path.join(wk, "fix.pdf"), out)
    shutil.rmtree(wk)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
