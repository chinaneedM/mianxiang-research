"""按物286–287条界对读分表。字段序号在各自表内计算。"""
import csv
from pathlib import Path


def read(name):
    with Path(__file__).with_name('GONGDU-' + name + '-R1.csv').open(
            encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


weights = read('MEASUREMENT-WEIGHT-TRANSCRIPTION')
limits = read('V12-WEIGHT-GROUPS')
by_group = {}
for t in ('F4H', 'F4B', 'F5'):
    rows = [r for r in weights if r['scheme'] == t]
    covered = []
    groups = []
    for b in (g for g in limits if g['表号'] == t):
        start, end = int(b['起行序']), int(b['止行序'])
        members = rows[start-1:end]
        assert members[0]['label'] == b['首项'] and members[-1]['label'] == b['末项']
        assert all(r['S001_PDF页'] == b['物页'] for r in members)
        assert sum(int(r['points']) for r in members) == int(b['组和'])
        covered.extend(int(r['index']) for r in members)
        groups.append({r['label']: int(r['points']) for r in members})
    assert covered == list(range(1, len(rows)+1))
    by_group[t] = groups

h, body, f = (by_group[t] for t in ('F4H', 'F4B', 'F5'))
assert [sum(x.values()) for x in h] == [31,28,11]
assert [sum(x.values()) for x in f] == [45,28,27]
assert h[0]['印堂'] < h[1]['上停全额']
assert f[1]['人中'] == f[2]['两耳'] == 4
assert h[1].keys() & f[1].keys() == {'中岳','两眉','两颧'}
assert set(h[1]) - set(f[1]) == {'上停全额'}
assert set(f[1]) - set(h[1]) == {'人中'}
assert all('颈项' not in x for x in h)
assert body[0]['颈项'] == 2 and len(body[0]) == 18
assert (sum(sum(v.values()) for v in h), sum(body[0].values())) == (70,30)
assert h[2]['法令两腮合项'] == 1
assert (f[2]['法令'], f[2]['两腮']) == (2,1)
print('45个分项，七处条界。两组28分成员不同，颈项仅在身体细表。')
