# 하위규정 초안 폴더의 모든 .md를 같은 이름의 .docx로 만든다 (build_docx.py 재사용)
import io, json, re, subprocess, sys, pathlib
S = pathlib.Path(__file__).resolve().parents[1]
BUILD = S / "build_docx.py"
OUT = pathlib.Path(r"C:\Users\hanbu\Downloads\전총협 정관\정관 개정 기초조사\하위규정 초안")
MEET = pathlib.Path(r"C:\Users\hanbu\Downloads\전총협 정관\정관 개정 기초조사\회의운영규정 초안.md")

def title_of(md):
    for line in io.open(md, encoding="utf-8"):
        if line.startswith("# "):
            return line[2:].strip()
    return md.stem

targets = sorted(OUT.glob("*.md"))
if "--with-meet" in sys.argv:
    targets.append(MEET)
for md in targets:
    t = title_of(md)
    cfg = {
        "md_paths": [str(md).replace("\\", "/")],
        "out_path": str(md.with_suffix(".docx")).replace("\\", "/"),
        "title": t,
        "subtitle": "전국총학생회협의회 정관 전부개정 — 하위 규범 가안" if md.parent == OUT else "전국총학생회협의회 정관 전부개정 — 하위 규범 가안(용어 정비판)",
        "meta_lines": ["2026. 10. 8. 초안(집행부 검토 전)", "조 번호는 「정관 골격안 v2 (쟁점 v2 반영)」 기준 · 운영 모델 나 전제"],
    }
    cfgp = S / "subrules" / ("cfg_" + re.sub(r"[^0-9A-Za-z가-힣]+", "_", md.stem) + ".json")
    io.open(cfgp, "w", encoding="utf-8").write(json.dumps(cfg, ensure_ascii=False))
    r = subprocess.run([sys.executable, str(BUILD), str(cfgp)], capture_output=True, text=True, encoding="utf-8", errors="replace")
    print(md.name, "->", "ok" if r.returncode == 0 else "FAIL", (r.stdout or r.stderr).strip()[-120:])
