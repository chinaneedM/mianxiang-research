"""复核详解第二的条界和第三前两条相同列项。无人物输入，不推算品级。"""
import csv
import itertools
from pathlib import Path


def read(name):
    with Path(__file__).with_name('GONGDU-' + name + '-R1.csv').open(
            encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


rows = read('V12-GRADE-WORDING')
assert len(rows) == 14
assert ''.join(r['详解第二条'] for r in rows) == '三三三四四四五五五六六六七七'
assert [(r['等'], r['品末']) for r in rows[:12]] == list(itertools.product(
    ('特等', '上等', '中等', '下等'), ('上上品', '上中品', '上下品')))
assert [r['品末'] for r in rows[12:]] == ['不列品之一', '不列品之二']
assert not any(r['等'] for r in rows[12:])
assert [r['原文分数短语'] for r in rows[:9]] == [
    '得' + s + '分' for s in ('一百','九十','八十','七十','六十','五十','四十','三十','二十')]
assert [r['原文分数短语'] for r in rows[9:]] == [
    '而得十分', '而无分数', '而欠十分', '而欠分数', '而欠分数之多']
assert [r['明说两相抵折'] for r in rows] == ['否']*9 + ['是']*5
assert [r['物页'] for r in rows] == ['283']*10 + ['283–284'] + ['284']*3
# 第三前两条的分量按形、神、声、色排列，不沿用第二的列序。
a, b = read('METHOD3-CLAUSE-AUDIT')[:2]
assert (a['entry'], b['entry']) == ('M3-01', 'M3-02')


def alternatives(row):
    v = [tuple(map(int, group.split('|'))) for group in row['明列分量_按文序'].split('+')]
    combos = set(itertools.product(*v))
    assert set(map(sum, combos)) == set(map(int, row['列项可见值或小计或直接总值'].split('|')))
    return combos


x, y = alternatives(a), alternatives(b)
assert x & y == {(30,25,15,20)}
assert len(x | y) == 4 and (30,25,15,0) not in x | y
f2 = {r['名目']: int(r['分值']) for r in read('V12-FOUR-DESCRIPTIONS') if r['方案'] == 'F2'}
assert tuple(f2[k] for k in ('形质','精神','声音','气色')) == (30,25,15,30)
assert (30,25,15,30) in x - y
print('详解第二四等各三品，外列两句。第三前两条共一组相同四项。')
