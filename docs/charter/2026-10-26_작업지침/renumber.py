# 하위 규범 초안의 "정관 제N조" 인용을 통합안의 새 번호로 바꾼다.
# 사용: python renumber.py <md 파일...> [--apply]   (기본은 보고만)
# 보고: 같은 폴더의 renumber_report.txt 에 바뀐 곳·확인 필요한 곳을 적는다.
import re, sys, io, pathlib

# 골격안(v2)·v3 변경안 번호 → 통합안 번호. 값이 None이면 사람이 봐야 한다.
MAP = {
    '1': '1', '2': '2', '3': '3', '4': '4', '5': '5', '5의2': '6', '5의3': '7', '6': '8', '6의2': '9',
    '7': '10', '8': '11', '9': '12', '10': '13', '11': '14', '12': '15', '13': '16', '14': '17', '15': '18', '15의2': '19',
    '16': '20', '17': '21', '18': '22', '18의2': '24', '19': '25', '19의2': '26', '19의3': '27', '19의4': '28',
    '20': '29', '20의2': '30', '21': '31', '21의2': '32', '21의3': '33', '22': '34',
    '23': '35', '23의2': '36', '24': '37', '24의2': '38', '25': '39', '25의2': '40', '25의3': '41', '26': '42',
    '27': None,  # v3 제27조(대표의 방법)→43, 골격안 제27조(임원의 종류)→50. 문맥 확인.
    '28': '44', '28의2': '45', '28의3': '46', '28의4': '47', '28의5': '48', '28의6': '49',
    '29': None,  # 부의장: 통합안에 없음(권역장은 60, 연서 위원은 36)
    '30': '86', '31': '52', '32': '51', '33': '53', '33의2': '54', '33의3': '55', '34': '56', '35': '57',
    '36': '58', '37': '59', '38': '60', '38의2': '61', '38의3': '62', '39': '63', '39의2': '64', '40': '65',
    '41': '66', '42': '67', '42의2': '68', '42의3': '69', '43': '70', '44': '71', '45': '72', '45의2': '73', '46': '74',
    '47': '75', '48': '76', '49': '77',
    '50': '78', '51': '79', '52': '80', '53': '81', '54': '82', '55': '83', '56': '84', '57': '85',
    '58': '86', '59': '87', '60': '88',
    '61': '89',  # 대외 협의 부분은 90. 보고에 표시.
    '62': '91', '63': '92',
    '64': '93', '65': '94', '66': '95', '67': '96', '68': '97',
    '69': '98', '69의2': '99', '69의3': '100', '70': '101', '70의2': '102',
    '71': '103', '71의2': '104', '71의3': '105', '71의4': '106', '71의5': '107', '71의6': '108',
    '72': '109', '72의2': '110', '73': '111',
}
# 항 번호까지 다시 봐야 하는 조(통합안에서 항이 재배열·압축된 조)
HANG_CHECK = {'12', '18', '21', '27', '41', '42', '43', '45', '55', '58', '61', '69', '70의2', '72', '72의2'}
FLAG_ALWAYS = {'27', '29', '61', '18'}

CITE = r'제(\d+)조(?:의(\d+))?((?:제\d+항)?(?:제\d+호)?(?:\s*(?:본문|단서|각\s*호))?)'
CHAIN = re.compile(r'정관(\s*)(' + CITE + r'(?:\s*(?:·|,|와|과|및|부터|까지|\s)\s*' + CITE + r')*)')
TOKEN = re.compile(CITE)

def conv(m, report, path, lineno, line):
    base = m.group(1); sub = m.group(2); tail = m.group(3) or ''
    key = base + ('의' + sub if sub else '')
    new = MAP.get(key)
    flag = []
    if key in FLAG_ALWAYS or base in FLAG_ALWAYS:
        flag.append('문맥 확인')
    hm = re.match(r'제(\d+)항', tail)
    if key == '18' and hm and int(hm.group(1)) >= 4:
        new = '23'; tail = re.sub(r'제(\d+)항', lambda h: '제%d항' % (int(h.group(1)) - 3), tail, count=1)
        flag.append('제18조④~⑦→제23조로 항 재배열')
    if new is None:
        report.append('%s:%d  [대응 없음] %s | %s' % (path.name, lineno, m.group(0), line.strip()[:120]))
        return m.group(0)
    if hm and (key in HANG_CHECK or base in HANG_CHECK):
        flag.append('항 번호 확인')
    out = '제' + new + '조' + tail
    report.append('%s:%d  %s -> %s%s | %s' % (path.name, lineno, m.group(0), out, (' [' + '; '.join(flag) + ']') if flag else '', line.strip()[:100]))
    return out

def process(path, apply):
    text = io.open(path, encoding='utf-8').read()
    report = []
    out_lines = []
    for i, line in enumerate(text.split('\n'), 1):
        def chain_repl(cm):
            body = cm.group(2)
            new_body = TOKEN.sub(lambda t: conv(t, report, path, i, line), body)
            return '정관' + cm.group(1) + new_body
        out_lines.append(CHAIN.sub(chain_repl, line))
    new_text = '\n'.join(out_lines)
    if apply and new_text != text:
        io.open(path, 'w', encoding='utf-8', newline='\n').write(new_text)
    return report, new_text != text

if __name__ == '__main__':
    apply = '--apply' in sys.argv
    files = [pathlib.Path(a) for a in sys.argv[1:] if a != '--apply']
    all_rep = []
    for f in files:
        rep, changed = process(f, apply)
        all_rep.append('==== %s (%s, %d곳)' % (f.name, '적용' if (apply and changed) else '보고만', len(rep)))
        all_rep.extend(rep)
    outp = files[0].parent / 'renumber_report.txt' if files else pathlib.Path('renumber_report.txt')
    io.open(outp, 'w', encoding='utf-8').write('\n'.join(all_rep))
    print('\n'.join(l for l in all_rep if l.startswith('====')))
    print('report:', outp)
