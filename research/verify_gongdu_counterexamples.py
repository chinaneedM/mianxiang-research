"""Audit clause locations. Optionally check one whitespace-free S-194 item per line."""
import argparse
import csv
from pathlib import Path

TABLE = Path(__file__).with_name('GONGDU-V13-COUNTEREXAMPLES-R1.csv')
MARKS = ['验者颇多', '然有', '余考']
PAIRS = list(zip(['起例', '反例', '补说一', '补说二', '结词', '自叙'], '甲乙丙丁戊己'))


def check(rows, paragraphs=None):
    assert [int(r['条']) for r in rows] == list(range(1, 6))
    if paragraphs is not None:
        assert len(paragraphs) == len(rows)
    for i, r in enumerate(rows):
        n = int(r['字位'])
        at = {s: int(r[s]) for s in MARKS}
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
        if i < 5:
            assert at[r['起例']] < at['验者颇多'] == at['然有']-5
            assert at['然有'] < at[r['反例']] < at['余考']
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
