# 학교 기준 묶음 + 판정 필요 묶음 추출. python3 -I group.py
import csv, re, os, json, collections
D = os.path.dirname(os.path.abspath(__file__))
rows = list(csv.DictReader(open(os.path.join(D, 'parsed.csv'), encoding='utf-8')))
def base(s):
    s = s.replace(' ', '')
    s = re.sub(r'^국립', '', s)
    m = re.search(r'(대학교|대학|UNIST)', s)
    return s[:m.end()] if m else s
def ndoc(d):
    d = re.sub(r'\s+', '', d)
    d = d.replace('학생회칙', '총학생회칙').replace('총총', '총')
    return d
G = collections.defaultdict(list)
for r in rows:
    r['base'] = base(r['school']) if r['school'] else '(학교미상)'
    G[r['base']].append(r)
need = {}
for b, rs in G.items():
    has_new = any(r['root'] in 'ABD' for r in rs)
    c = [r for r in rs if r['root'] == 'C']
    cnt = collections.Counter(ndoc(r['doc']) for r in c)
    multi = [k for k, v in cnt.items() if v > 1]
    if has_new or multi:
        need[b] = dict(has_new=has_new, multi=multi)
json.dump({b: [dict(root=r['root'], file_id=r['file_id'], title=r['rel_path'], size=r['size'], ext=r['ext'],
                    school=r['school'], doc=r['doc'], date=r['date'], note=r['note']) for r in G[b]] for b in need},
          open(os.path.join(D, 'groups_need.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('groups', len(G), 'need', len(need), 'with_new', sum(1 for v in need.values() if v['has_new']),
      'c_multi_only', sum(1 for v in need.values() if not v['has_new']))
print('files in need groups', sum(len(G[b]) for b in need))
for b, v in sorted(need.items()):
    print(b, len(G[b]), 'NEW' if v['has_new'] else '', '|'.join(v['multi']))
