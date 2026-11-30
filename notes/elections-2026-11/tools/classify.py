"""후보 handle 병합·선별 → jobs, 수집 뒤 표시 이름으로 학교·역할 판정.
python3 -I classify.py jobs <base>      : discover_*.json + handles/B*.json → jobs_disc.json
python3 -I classify.py judge <base>     : igdata/*/profile.json 표시 이름 → accounts.json(학교별 확정 계정)
"""
import json, glob, re, sys, os, collections, unicodedata
base = sys.argv[2]
TOK = {2:'mtu|methodist',3:'gangseo|kangseo',4:'konkuk|kku',5:'khu|kyunghee',6:'korea|kubs|kunews|ku_',7:'kw_|kwangwoon|kwu',8:'kookmin|kmu',9:'duksung|du_',10:'dongguk|dgu',11:'dongduk|ddwu',12:'mju|myongji',13:'syu|sahmyook',14:'smu|sangmyung',15:'sogang',16:'sku|skuniv|seokyeong',17:'seoultech|snust',18:'snue',19:'scu|seoulchristian',20:'snu',21:'uos',22:'swu',23:'hytu|hanyoung|shyu',24:'skhu',25:'skku',26:'sungshin|sswu',27:'sejong',28:'sookmyung|smwu',29:'ssu|soongsil',30:'yonsei',31:'ewha',32:'puts|pcts',33:'cau|chungang',34:'chongshin|csu',35:'chugye|cufa',36:'knou',37:'bible|kbu',38:'karts|knua',39:'hufs',40:'knsu',41:'hansung',42:'hanyang|hy_|hyu',43:'hongik|hiu',44:'dongyang|dmu',45:'mjc',46:'baewha|bhwu',47:'shu',48:'snjc',49:'seoil',50:'soongeui|sewc',51:'induk',52:'hywu'}
KO = {2:['감리교신학','감신'],3:['강서대'],4:['건국대'],5:['경희대'],6:['고려대','고대'],7:['광운대'],8:['국민대'],9:['덕성여'],10:['동국대'],11:['동덕여'],12:['명지대'],13:['삼육대'],14:['상명대'],15:['서강'],16:['서경대'],17:['서울과학기술','과기대','서울과기'],18:['서울교대','서울교육대'],19:['서울기독'],20:['서울대학교','서울대 '],21:['서울시립','시립대'],22:['서울여대','서울여자대'],23:['한영대','서울한영'],24:['성공회'],25:['성균관','성대'],26:['성신여'],27:['세종대'],28:['숙명','숙대'],29:['숭실','숭대'],30:['연세','연대'],31:['이화','이대'],32:['장로회신학','장신대'],33:['중앙대','중대'],34:['총신'],35:['추계'],36:['방송통신','방송대'],37:['성서대'],38:['한국예술종합','한예종'],39:['한국외','외대'],40:['한국체육','한체대'],41:['한성대'],42:['한양대'],43:['홍익','홍대'],44:['동양미래'],45:['명지전문'],46:['배화'],47:['삼육보건'],48:['간호대'],49:['서일대'],50:['숭의'],51:['인덕'],52:['한양여']}
ROLE = [('중선관위', r'선거관리|선관위|중선위|election|vote'), ('총학생회', r'총학|student\s?council|studentunion|student union'), ('비대위·연석회의', r'비상대책|비대위|연석회의|중앙운영위|중운위'), ('신문사', r'신문|학보|신보|시보|press|news|times|weekly|chunchu|herald|post'), ('방송국', r'방송|broadcast|bs\d|tv'), ('대의원회', r'대의원'), ('선본', r'선거운동본부|선본|정후보|후보'), ('교지·영자', r'교지|영자|argus|annals|magazine')]
def role_of(name, handle):
    s = f'{name} {handle}'.lower()
    for r, pat in ROLE:
        if re.search(pat, s, re.I): return r
    return ''
mode = sys.argv[1]
if mode == 'jobs':
    cand = collections.defaultdict(lambda: {'rows': set(), 'hits': 0})
    for f in glob.glob(f'{base}/discover*.json'):
        try: d = json.load(open(f))
        except Exception: continue
        for r, v in d.items():
            for c in v['candidates']:
                h = c['handle'].lower(); cand[h]['rows'].add(int(r)); cand[h]['hits'] += c['hits']
    for f in glob.glob(f'{base}/handles/B*.json'):
        for s in json.load(open(f)):
            for a in s.get('ig', []):
                h = (a.get('handle') or '').lower().lstrip('@')
                if h: cand[h]['rows'].add(int(s['row'])); cand[h]['hits'] += 99
    jobs = []
    for h, v in cand.items():
        tokrows = [r for r, t in TOK.items() if re.search(t, h)]
        if re.search(r'official|univ$|_univ|university|alumni|festival|festa|wedding|insta$|^[a-z]+\d{3,}$', h) and v['hits'] < 99: continue
        if not tokrows and v['hits'] < 3: continue
        rows = sorted(set(tokrows) & v['rows']) or sorted(v['rows'])
        jobs.append({'row': rows[0], 'rows': rows, 'school': '', 'handle': h, 'role': '', 'hits': v['hits']})
    jobs.sort(key=lambda j: (j['row'], -j['hits']))
    json.dump(jobs, open(f'{base}/jobs_disc.json', 'w'), ensure_ascii=False, indent=1)
    print('후보', len(cand), '수집 대상', len(jobs))
else:
    acc = collections.defaultdict(list)
    for pf in glob.glob(f'{base}/igdata/*/profile.json'):
        d = json.load(open(pf)); h = d['handle']
        hdr = unicodedata.normalize('NFC', d.get('header') or ''); parts = [x.strip() for x in hdr.split('|')]
        name = parts[1] if len(parts) > 1 else ''
        if d.get('status') != 200 or d.get('blocked') or re.search(r'잘못되었거나|삭제되었습니다', hdr): continue
        rows = [r for r, ks in KO.items() if any(k in name for k in ks)]
        if 31 in rows and not re.search(r'이화|이대학보|이대 ', name): rows.remove(31)
        if 25 in rows and re.search(r'한성대|성대점', name): rows.remove(25)
        if 5 in rows and '국제캠' in name: rows.remove(5)
        if 42 in rows and '한양여' in name: rows.remove(42)
        if not rows: rows = [r for r, t in TOK.items() if re.search(t, h.lower())] if not re.search(r'[가-힣]', name) else []
        latest = max([p['taken_kst'] for p in d.get('recent', []) if p['taken_kst'] < '2027'] or [''])
        for r in rows[:1]:
            acc[r].append({'handle': h, 'name': name, 'role': role_of(name, h), 'latest': latest, 'header': hdr})
    json.dump({str(k): v for k, v in sorted(acc.items())}, open(f'{base}/accounts.json', 'w'), ensure_ascii=False, indent=1)
    for r in sorted(acc): print(r, ' / '.join(f"@{a['handle']}[{a['role'] or '?'}]{a['name'][:18]}({a['latest'][:10]})" for a in acc[r]))
