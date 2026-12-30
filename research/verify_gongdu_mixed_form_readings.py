"""Textual consistency of eight historical arithmetical examples only."""
import csv
from itertools import product
from pathlib import Path

KEY = '水火金木土'
BASE = Path(__file__).resolve().parent
with (BASE/'GONGDU-MIXED-FORM-NUMERICAL-CHECKS-R1.csv').open(encoding='utf8',newline='') as stream:
    ROWS = list(csv.DictReader(stream))


def check_old_verse():
    path = BASE/'GONGDU-OLD-VERSE-WITNESS-READINGS-R1.csv'
    with path.open(encoding='utf-8', newline='') as stream:
        tab = {r['证据']:r for r in csv.DictReader(stream)}
    assert set(tab) == {'S-099','S-146','S-150','S-169','S-194','S-558','S-559','S-560'}
    for k,r in tab.items():
        ws = tuple(int(r[c+'数']) for c in KEY)
        assert ws == ((1,5,3,3,4) if k=='S-169' else (1,5,3,2,4))
        assert r['反求组合'] == ('木火' if k in {'S-146','S-194','S-559','S-169'} else '水火')
        assert r['第七句起'] == ('此是' if k in {'S-194','S-559','S-169'} else '土自')
        assert r['读取层'] and r['校读说明']


def check_text():
    assert [int(r['次序']) for r in ROWS] == list(range(1,9))
    assert [r['物理页'] for r in ROWS] == ['7']*4 + ['7–8'] + ['8']*3
    assert [r['两形'] for r in ROWS] == '水木 金木 木土 金水 水火 木火 火土 金火'.split()
    assert [r['试算'] for r in ROWS] == '加 和半 和半 加 和半 加 加 和半'.split()
    for r in ROWS:
        number = '零一二三四五六七'.index(r['数词'][0].replace('两','二'))
        lower = 2*number + int(r['数词'].endswith('半'))
        excess = r['数词'].endswith('余')
        assert int(r['下端两倍']) == lower
        assert int(r['上端两倍']) == lower + 2*int(excess)
        assert r['端点'] == ('开区间' if excess else '等值')


def failures(values, overrides=None):
    lookup = dict(zip(KEY,values))
    failed = set()
    for i,row in enumerate(ROWS,1):
        a,b = row['两形']
        op = (overrides or {}).get(i,row['试算'])
        assert op in ('加','和半')
        doubled = (lookup[a]+lookup[b]) * (2 if op=='加' else 1)
        low,high = int(row['下端两倍']),int(row['上端两倍'])
        passed = doubled==low if low==high else low<doubled<high
        if not passed:
            failed.add(i)
    return failed


def check_models():
    # Positive integers only. Four exact equations give w+m=5, g+w=4,
    # m+t=9, f+t=7. No assumption of distinctness or a cap of 5.
    def from_wood(m):
        return (5-m,m-2,m-1,m,9-m)
    core = {1,3,4,7}
    candidates = [from_wood(m) for m in range(1,9) if min(from_wood(m))>0]
    assert candidates == [(2,1,2,3,6),(1,2,3,4,5)]
    assert all(failures(c).isdisjoint(core) for c in candidates)
    assert failures(candidates[0]) == {2,6,8}
    expected = (1,2,3,4,5)
    assert not failures(expected)
    assert failures((1,2,2,4,5)) == {2,4,8}
    # Let both less explicit operators vary. Do not use either '余' line.
    trial = [(c,x,y) for c in candidates for x,y in product(('加','和半'),repeat=2)
             if failures(c,{5:x,6:y}) <= {2,8}]
    assert trial == [(expected,'和半','加')]
    # Independent search with a loose bound; the algebra above justifies
    # completeness for the full problem. For the omissions this is a finite test.
    leaveout = {i:[] for i in range(1,9)}
    exact_only = []
    for c in product(range(1,9),repeat=5):
        misses = failures(c)
        if misses <= {2,8}:
            exact_only.append(c)
        if len(misses)<=1:
            for i in leaveout:
                if misses <= {i}:
                    leaveout[i].append(c)
    assert exact_only == [expected]
    assert all(x == [expected] for x in leaveout.values())
    assert failures((1,2,7,4,5)).isdisjoint({1,3,5,6,7})
    return len(candidates),len(trial)


if __name__ == '__main__':
    check_old_verse()
    check_text()
    a,b = check_models()
    print(f'PASS: 8 mixed-form statements, {a} core assignments, {b} full exact fit; '
          '8 bounded omissions checked. No rule for personal timelines.')
