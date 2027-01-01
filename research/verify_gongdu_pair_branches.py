"""核对卷十二配对分支、未列项与局部异字。只读公开的研究表。"""
import csv
from pathlib import Path
from collections import Counter


def load(stem):
    with Path(__file__).with_name('GONGDU-' + stem + '-R1.csv').open(
            encoding='utf-8-sig', newline='') as src:
        return list(csv.DictReader(src))


pairs = load('FOUR-FACTOR-PAIR-PASSAGES')
clauses = load('METHOD3-CLAUSE-AUDIT')
for n in (7, 8):
    r = clauses[n-1]
    assert r['entry'] == f'M3-0{n}'
    sub = [p for p in pairs if p['记录'].startswith(f'V12-{n}')]
    assert len(sub) == int(r['配对数_择一']) == n-5
    missing = []
    shape, pair = r['明列分量_按文序'].split('+')
    for p in sub:
        assert p['合值'] == pair
        absent, = set('神色声') - set(p['第一组原序'])
        missing.append(absent)
    assert missing == list('声神色'[:n-5])
    partial = {int(x) + int(pair) for x in shape.split('|')}
    assert partial == set(map(int, r['列项可见值或小计或直接总值'].split('|')))
    if n == 7:
        lo, hi = map(int, r['原文明列总分条件'].split('–'))
        assert [(max(0, lo-x), hi-x) for x in sorted(partial)] == [(0,5),(0,0)]
        assert min(partial) > lo
    else:
        assert not r['原文明列总分条件']
        # 误将三种备选同时强制为真时，三个合值之和是三项之和的两倍。
        assert sum(int(p['合值']) for p in sub) == 60
        assert partial == {30,35}
assert {r['第一组原序'] for r in pairs if r['记录'].startswith('V10-B')} == {
    '形色','声神','神色','神形','声形'}
w = load('CISHI-WITNESSES')
assert [int(r['物理页']) for r in w] == [104,104,283,285,320,322,322,322]
assert len({r['S194行号'] for r in w}) == len(w)
glyphs = [{'朿':'刺','束':'剌'}[r['左部']] + r['后字'] for r in w]
assert Counter(glyphs) == {'刺史':3,'剌史':4,'刺吏':1}
assert all(g in r['所在短语'] for r,g in zip(w,glyphs))
print('五个配对与三种遗漏、八处字形转录的内部一致性通过。')
