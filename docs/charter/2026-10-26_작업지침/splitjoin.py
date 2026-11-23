# 큰 마크다운 규정 파일을 장 단위로 나누고(split) 다시 합친다(join).
# split: python splitjoin.py split <md> <outdir> [maxchars=42000]  -> outdir/<stem>.manifest.json, part files
# join:  python splitjoin.py join <manifest.json> <out.md>
import sys, io, json, re, pathlib

def split(md, outdir, maxchars=42000):
    md = pathlib.Path(md); outdir = pathlib.Path(outdir); outdir.mkdir(parents=True, exist_ok=True)
    text = io.open(md, encoding='utf-8').read()
    lines = text.split('\n')
    # 경계: "## " 로 시작하는 줄(장·부칙·별지·부록). 머리(제목·작성 안내)는 첫 경계 전까지.
    bounds = [i for i, l in enumerate(lines) if l.startswith('## ')]
    secs = []
    prev = 0
    for b in bounds:
        if b > prev: secs.append((prev, b))
        prev = b
    secs.append((prev, len(lines)))
    # 머리(0~첫 ##)는 part0 단독. 나머지는 maxchars 안에서 묶는다.
    parts = []; cur = []; cur_len = 0
    for (a, b) in secs:
        seg = '\n'.join(lines[a:b]); L = len(seg)
        if not parts and not cur and a == 0 and bounds and bounds[0] > 0:
            parts.append([(a, b)]); continue
        if cur and cur_len + L > maxchars:
            parts.append(cur); cur = []; cur_len = 0
        cur.append((a, b)); cur_len += L
    if cur: parts.append(cur)
    manifest = {'source': str(md), 'parts': []}
    for k, segs in enumerate(parts):
        a = segs[0][0]; b = segs[-1][1]
        body = '\n'.join(lines[a:b])
        pf = outdir / f'{md.stem}.part{k:02d}.md'
        io.open(pf, 'w', encoding='utf-8', newline='\n').write(body)
        heads = [lines[s[0]] for s in segs if lines[s[0]].startswith('## ')]
        manifest['parts'].append({'file': str(pf), 'from': a, 'to': b, 'chars': len(body), 'headings': heads})
    mf = outdir / f'{md.stem}.manifest.json'
    io.open(mf, 'w', encoding='utf-8').write(json.dumps(manifest, ensure_ascii=False, indent=1))
    print(md.name, '->', len(parts), 'parts;', ', '.join(str(p['chars']) for p in manifest['parts']))
    return mf

def join(manifest, out):
    m = json.load(io.open(manifest, encoding='utf-8'))
    bodies = [io.open(p['file'], encoding='utf-8').read().rstrip('\n') for p in m['parts']]
    io.open(out, 'w', encoding='utf-8', newline='\n').write('\n\n'.join(bodies) + '\n')
    print('joined ->', out, sum(len(b) for b in bodies), 'chars')

if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'split':
        split(sys.argv[2], sys.argv[3], int(sys.argv[4]) if len(sys.argv) > 4 else 42000)
    elif cmd == 'join':
        join(sys.argv[2], sys.argv[3])
