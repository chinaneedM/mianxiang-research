"""Verify the printed index alone, or also pass S-194 and S-824 numbered text extracts."""
import csv
from pathlib import Path
import re
import sys
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parent
BASE, ALT = '如发现后至首句号前', 'S824后接词组'
LETTERS = '赤黑枯惨腻自白'


def table(name):
    with (ROOT / f'GONGDU-{name}-R1.csv').open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


def index(seasons, rows):
    assert [s['heading'] for s in seasons] == [c+'色' for c in LETTERS[:6]]
    assert [s['other'] for s in seasons] == [c+'色' for c in '赤黑枯惨腻白']
    labels, names = table('253-LABELS'), table('V11-TWO-TWELVES')
    assert len(labels) == 18 and len(names) == 12 and len(rows) == 34
    svg = ElementTree.parse(ROOT.parent / 'assets/research/gongdu-v11-color-clauses-r1.svg')
    cells = {t.get('id'): t.text for t in svg.iter() if t.get('id')}
    for i, (n, count) in enumerate(zip(names, [5,2,3,4,2,4,2,2,2,2,4,2]), 1):
        key = f'H{i:02}'
        group = [r for r in rows if r['键'] == key]
        assert n['键'] == key and [int(r['句次']) for r in group] == list(range(1, count+1))
        signs = [x['reading'] for x in labels if x['entry'] == key]
        assert set(signs) == {n['甲名']} and {r['乙分题'] for r in group} == {n['乙分题']}
        b = {4:'后卫', 9:'前卫', 10:'宝关'}.get(i, n['乙分题'])
        assert {r['S824分题'] for r in group} == {b}
        values = [key[1:], len(signs), n['甲名'], n['乙分题'], count]
        values.extend(sum(c in r[BASE] for r in group) for c in LETTERS)
        values.append('、'.join(r['句次'] for r in group if r[BASE] != r[ALT]) or '—')
        assert [cells[f'{key}-{j}'] for j in range(13)] == list(map(str, values)), key
    assert [(r['键'], r['句次'], r[BASE], r[ALT]) for r in rows if r[BASE] != r[ALT]] == [
        ('H03','1','枯惨腻之各气色','枯惨赋之各气色'), ('H06','3','青腻色','青赋色'),
        ('H12','2','黑黯惨滞之气色','黯惨滞之气色')]
    assert len({r[BASE] for r in rows}) == 26
    for col, counts in [(BASE,[12,13,11,11,10,0,1]), (ALT,[12,12,11,11,8,0,1])]:
        assert [sum(c in r[col] for r in rows) for c in LETTERS] == counts
    for chars, counts in [('赤黑枯惨腻自',[2,14,11,7]), ('赤黑枯惨腻白',[2,13,12,7])]:
        hits = [len(set(r[BASE]) & set(chars)) for r in rows]
        assert [hits.count(i) for i in range(4)] == counts
    print('Index OK: 18 labels, 12 pairs, 6 headings, 34 clauses, 31 identical, 3 differing')


def read(path, start, end):
    lines = {}
    for line in Path(path).read_text(encoding='utf8').splitlines():
        m = re.fullmatch(r'L?(\d+)(?:@P[\d-]+)?(?:[:：] |\t)(.*)', line)
        if m and start <= int(m[1]) <= end:
            assert int(m[1]) not in lines
            lines[int(m[1])] = ''.join(m[2].split())
    assert list(lines) == list(range(start, end+1)), path
    return lines


def sources(seasons, rows, first, second):
    a, b = read(first,5964,6266), read(second,2387,2760)

    def span(d, start, end):
        return ''.join(d[i] for i in range(start,end+1))

    for s in seasons:
        x,y = int(s['first194']),int(s['first824'])
        assert a[x].startswith('一二三四五六'[int(s['id'])-1]+'．'+s['heading'])
        assert b[y].startswith(s['id']+'.'+s['other'])
    glyphs = table('V11-ZHU')
    assert len(glyphs) == 17
    for d, lo, hi, col, line in [(a,6062,6096,'S001_S194','S194_line'),
                                  (b,2510,2551,'S824','S824_line')]:
        positions = [str(i) for i in range(lo,hi+1) for _ in d[i]]
        matches = re.finditer('[乌鸟]珠',span(d,lo,hi))
        actual = []
        for m in matches:
            x, y = positions[m.start()], positions[m.end()-1]
            actual.append((m[0][0], x if x == y else x+'-'+y))
        assert actual == [(r[col],r[line]) for r in glyphs]
    for d,lo,hi in [(a,6080,6083),(b,2532,2535)]:
        pairs = re.findall('平日(..)之[乌鸟]珠[。，]忽变为(.{5})',span(d,lo,hi))
        assert pairs == [(r['baseline'],r['change']) for r in glyphs if r['item']=='神变']
    assert span(a,6119,6175).count('为判断吉凶之标准') == 19
    assert '夏秋次之;三时' in b[2485] and '春夏冬三时' in b[2489]
    for line, other, old, new in [(5970,2395,'末发现','未发现'), (6022,2463,'正受应受连带受','正受连带受'),
                                  (6093,2547,'末穿瞳人','未穿瞳人'), (6156,2624,'念旧率员','念旧率真'),
                                  (6170,2641,'怆惶为判斯','枪惶为判断')]:
        assert old in span(a,line-1,line) and new in span(b,other-1,other)
    eyes = span(a,6062,6096)
    assert re.findall('当列(..)为第[一二三四五]重要也',eyes) == '神脱 神退 神定 神变 贯瞳'.split()
    assert eyes.count('立见死亡之灾厄') == 5 and re.findall('此为(凶.)之现象',eyes) == '凶危 凶危 凶亡 凶亡 凶危'.split()
    assert span(a,6107,6114).split('内中有正受')[0].count('一为') == 8
    assert '五形兼体取法要诀' in a[6266] and '右评' in b[2759] and '五形兼体取法要诀' in b[2760]

    for data, start, end, pattern, cols in [
        (a, 6187, 6265, r'[一二三四五六七八九十]+．', ['乙分题','S194起行','S194止行',BASE]),
        (b, 2662, 2756, r'\d+[.，]?', ['S824分题','S824起行5908','S824止行5908',ALT])]:
        starts = [n for n in range(start,end+1) if re.match(pattern,data[n])] + [end+1]
        assert len(starts) == 13
        actual = []
        for i,(left,right) in enumerate(zip(starts,starts[1:]),1):
            text = span(data,left,right-1)
            name = re.sub('^'+pattern, '', text)[:3 if i == 12 else 2]
            loc = [n for n in range(left,right) for _ in data[n]]
            stop = '。' if data is a else '。;，：:'
            for j,m in enumerate(re.finditer(f'如发现([^{stop}]+)',text),1):
                actual.append([f'H{i:02}',str(j),name,str(loc[m.start()]),str(loc[m.end()-1]),m[1]])
        assert actual == [[r[c] for c in ['键','句次',*cols]] for r in rows]
    print('Source OK: 17 eye pairs, 5 changes, both sets of 34 extracted with line spans, 5 endings and 8 turns')


if __name__ == '__main__':
    seasons = table('V11-SIX-COLOURS')
    rows = table('V11-COLOR-CLAUSES')
    index(seasons, rows)
    if len(sys.argv) > 1:
        sources(seasons, rows, *sys.argv[1:])
