"""只对六条原列分量做有限比较，校核示意图，不解释人员结果。"""
from pathlib import Path
from itertools import product
import csv
import xml.etree.ElementTree as ET


base = Path(__file__).resolve().parent
with (base / 'GONGDU-METHOD3-CLAUSE-AUDIT-R1.csv').open(encoding='utf-8-sig', newline='') as f:
    rows = list(csv.DictReader(f))[:6]


def normalize(n, row):
    assert row['entry'] == f'M3-{n:02}'
    values = [list(map(int, group.split('|'))) for group in row['明列分量_按文序'].split('+')]
    choices = set(product(*values))
    if n <= 3:
        # 形神声色 → 形色神声
        choices = {(a,d,b,c) for a,b,c,d in choices}
    if n in (3,4,5):
        lo, hi = map(int, row['原文明列总分条件'].split('–'))
        choices = {c for c in choices if lo <= sum(c) <= hi}
    return choices


cases = [normalize(n,r) for n,r in enumerate(rows,1)]
assert list(map(len,cases)) == [3,2,4,1,11,4]
assert cases[0] & cases[1] == {(30,20,25,15)}
assert cases[2].isdisjoint(cases[3])
assert all(sum(c[:3]) <= 65 and sum(c[:2])+c[3] <= 60 for c in cases[2])
assert min(sum(c[1:]) for c in cases[4]) == 35 > max(c[1] for c in cases[5])
assert set(c[0] for c in cases[4]) & set(c[0] for c in cases[5]) == {20}
assert min(sum(c) for c in cases[4] if c[0] == 20) == 55
assert max(sum(c) for c in cases[5] if c[0] == 20) == 45
with (base / 'GONGDU-FOUR-FACTOR-PAIR-PASSAGES-R1.csv').open(encoding='utf-8-sig', newline='') as f:
    p = {r['记录']: (r['第一组原序'],r['第二组原序']) for r in csv.DictReader(f)}
assert (p['V9-14'],p['V9-17']) == (('形色','声神'), ('神声','形色'))
svg = ET.parse(base.parent / 'assets/research/gongdu-three-equal-sums-r1.svg')
labels = {e.get('id'): e.text for e in svg.iter() if e.get('id')}
assert len([k for k in labels if k.startswith('r')]) == 22
for i in range(3):
    a,b = cases[2*i:2*i+2]
    total, = set(map(sum,a)) & set(map(sum,b))
    assert total == (90,70,50)[i]
    left, = (c for c in a if sum(c) == total)
    right, = (c for c in b if sum(c) == total)
    if i == 1:
        assert [sum(c[:2]) for c in (left,right)] == [40,40]
        assert tuple(y-x for x,y in zip(left,right)) == (0,0,5,-5)
    for n,c in enumerate((left,right),2*i+1):
        for k,x in enumerate(c,1):
            assert labels[f'r{n}c{k}'] == ('色、神、声抵折合计 ' if (n,k)==(6,2) else '') + str(x)
print('第三前三对各有一个共同列项和，已核图中22处标值及卷九两组次序。')
