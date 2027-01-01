"""Audit clause locations. Optionally check one whitespace-free S-194 item per line."""
import argparse
import csv
import re
from collections import defaultdict
from pathlib import Path

TABLE = Path(__file__).with_name('GONGDU-V13-COUNTEREXAMPLES-R1.csv')
MARKS = ['验者颇多', '然有', '然而有', '余考']
PAIRS = list(zip(['起例', '反例', '补说一', '补说二', '结词', '自叙'], '甲乙丙丁戊己'))


def check(rows, paragraphs=None):
    assert [int(r['条']) for r in rows] == list(range(1, 21))
    if paragraphs is not None:
        assert len(paragraphs) == len(rows)
    for i, r in enumerate(rows):
        n = int(r['字位'])
        at = {s: int(r[s]) for s in MARKS if int(r[s])}
        if paragraphs is not None:
            for s in MARKS:
                assert paragraphs[i].find(s)+1 == int(r[s]), (i+1, s)
        for k, letter in PAIRS:
            s = r[k]
            assert s and s not in at
            at[s] = int(r['位'+letter])
        occupied = {}
        for s, start in at.items():
            assert 1 <= start <= n-len(s)+1
            for j, ch in enumerate(s, start):
                assert occupied.setdefault(j, ch) == ch
            if paragraphs is not None:
                p = paragraphs[i]
                assert len(p) == n and p.index(s)+1 == start, (i+1, s)
        if i < 9:
            expected = '然而有' if i == 8 else '然有'
            assert [k for k in ('然有', '然而有') if k in at] == [expected]
            assert at[r['起例']] < at['验者颇多'] == at[expected]-5
            assert at[expected] < at[r['反例']] < at['余考']
            assert all(at[r[k]] > at['余考'] for k, _ in PAIRS[2:])
    one, two, three, four, five = rows[:5]
    assert sum(int(r['字位']) for r in rows[:5]) == 1163
    assert one['补说一'] == '中年眉运' and two['补说一'] == '中年之目运'
    assert int(one['位己']) < int(one['位丁']) and int(two['位丁']) < int(two['位己'])
    assert three['补说一'] == '有棱泪。印堂平宽小露' and three['位丙'] == '137'
    assert (four['补说一'], four['补说二']) == ('四十五之后', '五十八之前')
    assert int(four['位丁']) - int(four['位丙']) == 6
    assert ['相反之' in r['自叙'] for r in rows[:5]] == [True, True, True, False, True]
    assert five['结词'] == '不完全应夭殇'

    six, seven, eight, nine = rows[5:9]
    assert sum(int(r['字位']) for r in rows[5:9]) == 1042
    assert [r['自叙'] for r in rows[5:9]] == ['此为形格与事实相反之'+i+'也' for i in '六七八九']
    assert six['补说一'] == '准大尖坠眉尾陷弱' and six['结词'] == '功不补过'
    assert seven['结词'] == '财源当业' and eight['补说一'] == '又非当业厚禄'
    assert eight['补说二'] == '观隆大而下坠' and eight['结词'] == '二流技艺'
    assert nine['结词'] == '恶不掩美'

    check_closings(rows, paragraphs)
    check_age_offsets()
    check_orders(rows[9:14], paragraphs[9:14] if paragraphs else None)

def check_closings(rows, paragraphs):
    keys = '验者颇多 然有 然而有 然于 余考 似为不合法 不刑夫何也 似为不验 易位'.split()
    with TABLE.with_name('GONGDU-V13-CLAUSE-MARKERS-R1.csv').open(encoding='utf-8') as stream:
        source = csv.DictReader(stream)
        assert source.fieldnames == ['条'] + keys
        marks = list(source)
    assert len(marks) == len(rows) == 20
    assert sum(int(r['字位']) for r in rows) == 4858
    total = dict.fromkeys(keys, 0)
    for i, (row, m) in enumerate(zip(rows, marks)):
        assert m['条'] == row['条']
        expected = {}
        for k in keys:
            hits = [] if m[k] == '0' else list(map(int, m[k].split('|')))
            assert hits == sorted(set(hits))
            assert all(0 < x <= int(row['字位'])-len(k)+1 for x in hits)
            if paragraphs is not None:
                assert [v.start()+1 for v in re.finditer(k, paragraphs[i])] == hits
            if k in MARKS:
                assert (hits or [0])[0] == int(row[k])
            total[k] += len(hits)
            expected[k] = hits
        assert len(expected['余考']) == 1
        turn = sorted(expected['然有']+expected['然而有']+expected['然于'])
        assert [v+5 for v in expected['验者颇多']] == turn
        assert len(turn) == (0 if i == 19 else 2 if i in (9,10,11,12,13,18) else 1)
    assert list(total.values()) == [25, 23, 1, 1, 20, 23, 6, 1, 4]
    assert marks[8]['然而有'] == '71' and marks[15]['然于'] == '41'
    assert marks[18]['验者颇多'] == '39|102'
    assert marks[19]['不刑夫何也'] == '19|37|56|73|94|111'
    assert [r['补说一'] for r in rows[14:]] == [
        '木火形','后六年之目运','发达了发达','前十年之眉目运中','而反克妻二三','中岳必高隆有染']
    assert rows[15]['补说二'] == '后十年之中岳运'
    assert rows[16]['反例'] == '至印掌运'
    assert rows[19]['补说二'] == '其两颧必平厚'


def check_age_offsets():
    with TABLE.with_name('GONGDU-AGE-INDEX-R1.csv').open(encoding='utf-8') as stream:
        ages = {int(r['岁次']): r for r in csv.DictReader(stream) if 29 <= int(r['岁次']) <= 50}
    brow, eye, center = [{a for a, r in ages.items() if r['卷十三段'] == name}
                         for name in ('两眉', '两目', '中岳')]
    assert [sorted(x) for x in (brow, eye, center)] == [
        list(range(29, 35)), list(range(35, 41)), list(range(41, 51))]
    assert {a+6 for a in brow} == eye
    assert {a for a in brow if a+10 in center} == {31, 32, 33, 34}
    assert {a+6+10 for a in brow} == set(range(45, 51)) <= center
    assert {a-10 for a in center} == set(range(31, 41)) <= brow | eye
    same = lambda a, b: ages[a]['组与名'][0] == ages[b]['组与名'][0]
    assert {a for a in brow if same(a, a+6)} == {30}
    assert {a for a in brow if a+10 in center and same(a, a+10)} == {34}
    assert {a for a in brow if same(a, a+16)} == {29, 31, 34}


def check_orders(items, extracts):
    base = TABLE.with_name('GONGDU-V13-FIVE-ORDERS-R1')
    with base.with_suffix('.csv').open(encoding='utf-8', newline='') as stream:
        data = list(csv.DictReader(stream))
    assert len(data) == len(items) == 5
    # Read the actual first gloss of every row, not the first character of the pair.
    groups = defaultdict(list)
    with TABLE.with_name('GONGDU-FIVE-ELEMENT-SEASONAL-CLAUSES-R1.csv').open(encoding='utf-8') as stream:
        for r in csv.DictReader(stream):
            groups[r['时令原字'][0], r['色题原字'][0]].append(r['分释形'][0])
    assert len(groups) == 25 and all(len(v) == 5 and len(set(v)) == 1 for v in groups.values())
    seq = []
    assert sum(int(t['字位']) for t in items) == 1345
    assert [r['四形'] for r in data] == '水木火金 木火金土 土金水木 金水木火 火土金水'.split()
    assert [r['首引']+r['三引'] for r in data] == '旺者为不古者为 吉者为不吉者为 吉者为不吉者为 利者为不吉者为 吉者为不吉者为'.split()
    for i, (item, row) in enumerate(zip(items, data)):
        assert int(row['条']) == int(item['条']) == i+10
        assert row['令'] == '春夏秋冬土'[i] and row['令行'] == '木火金水土'[i]
        positions = [int(row[k]) for k in '本合时令 甲验 甲然 甲似 本不合时令 乙验 乙然 乙似 余考'.split()]
        assert positions == sorted(set(positions))
        assert (positions[1], positions[2], positions[8]) == tuple(int(item[s]) for s in ('验者颇多', '然有', '余考'))
        assert positions[5]+5 == positions[6] and positions[1]+5 == positions[2]
        assert (positions[-1] < int(item['位己'])) == (i == 0)
        assert item['自叙'] == '此为气色与时令相反之'+['十','十一','十二','十三','十四'][i]+'也'
        if extracts:
            p = extracts[i]
            assert [m.start()+1 for m in re.finditer('本合时令|验者颇多|然有|似为不合法|本不合时令|余考', p)] == positions
            for k, a, b in zip(('合初','合复','不合初','不合复'), (1,positions[2],positions[3],positions[6]), (positions[0],positions[3],positions[4],positions[7])):
                assert row[k] in p[a-1:b-1]
            assert re.findall('([木火土金水])形', p[positions[-1]-1:]) == list(row['四形'])
            assert all(word in p for word in (row['首引'], row['三引']))
        order = row['四形']
        missing, = set('木火土金水') - set(order)
        forms = order+missing
        terms = ''.join(groups['春夏秋冬三'[i], f][0] for f in forms)
        assert terms == (['旺相死废囚', '旺相囚死废'] + ['旺相死囚废']*3)[i]
        seq.append((row['令'], forms, terms))
    assert base.with_suffix('.svg').read_text(encoding='utf-8') == figure(seq)


def figure(seq):
    lines = ['<svg xmlns="http://www.w3.org/2000/svg" width="1160" height="678" viewBox="0 0 1160 678">',
             '<title>补遗第四的形质次序与五行生化诀分释</title>',
             '<desc>前四列依五条原序，末列为反查缺项。以秋冬土为对照，春令末两格和夏令中间两格的位置不同。</desc>',
             '<rect width="1160" height="678" fill="#fbf9f4"/>',
             '<g font-family="Noto Sans CJK SC, sans-serif" text-anchor="middle">']

    def label(x, y, word, size, color='#173044', weight=400):
        lines.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" font-weight="{weight}">{word}</text>')

    label(580, 51, '每令列四形，余下一形在卷末怎样分释？', 33, weight=700)
    label(580, 94, '前四列依《补遗第四》原序，形质右侧列《五行生化诀》同形同令的分释字', 22)
    for j, word in enumerate(['第一位','第二位','第三位','第四位','未列的一形']):
        label(224+j*201, 151, word, 22, '#526879', 600)
    for i, (season, forms, terms) in enumerate(seq):
        y = 172 + i*79
        label(69, y+43, season+'令', 26, weight=700)
        for j, (f, t) in enumerate(zip(forms, terms)):
            x = 224+j*201
            fill = '#edeae4' if j == 4 and i != 0 else '#fce3c8' if (i,j) in ((0,3),(0,4),(1,2),(1,3)) else '#ddede9'
            lines.append(f'<rect x="{x-94}" y="{y}" width="188" height="67" rx="6" fill="{fill}"/>')
            label(x-30, y+43, f+'形', 25)
            label(x+45, y+44, t, 28, '#81401d' if fill == '#fce3c8' else '#194e52', 700)
    label(580, 606, '以秋、冬、土为对照，春异在第四位和缺项，夏异在第三、四位。末列为推算。', 22)
    label(580, 646, '物309–311 对读物326–338  ·  共核125段  ·  关系字只供校读，不表示个体结局', 20, '#526879')
    return '\n'.join(lines+['</g>', '</svg>', ''])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--text', type=Path)
    args = parser.parse_args()
    with TABLE.open(encoding='utf-8', newline='') as stream:
        rows = list(csv.DictReader(stream))
    paragraphs = None
    if args.text:
        paragraphs = [''.join(line.split()) for line in args.text.read_text(encoding='utf-8').splitlines() if line.strip()]
    check(rows, paragraphs)
    print('PASS', len(rows), 'items', 'with extracts' if args.text else 'published anchors only')


if __name__ == '__main__':
    main()
