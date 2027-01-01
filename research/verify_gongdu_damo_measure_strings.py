"""只校分句长度和两表对应关系，不对人物赋分。"""
from pathlib import Path
import csv


def table(name):
    with Path(__file__).with_name('GONGDU-' + name + '-R1.csv').open(
            encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


versions = table('DAMO-MEASURE-STRINGS')
assert len(versions) == 3
for row in versions:
    lengths = []
    for part in ('全身', '头面'):
        groups = row[part + '分句'].split('/')
        assert all(g.isalpha() and g.endswith('分') for g in groups)
        assert sum('零一二三四五六七八九'.index(g[-2]) for g in groups) == 10
        lengths.append(sum(map(len, groups)))
        assert lengths[-1] == int(row[part + '字数'])
    assert lengths != [7, 22]
first = versions[0]
assert [len(t) for t in first['头面分句'].split('/')] == [3]*5 + [7]
assert [len(t) for t in first['全身分句'].split('/')] == [4, 4]
assert versions[1]['头面分句'] == versions[2]['头面分句']
assert versions[1]['全身分句'] != versions[2]['全身分句']

clauses = table('V12-FOUR-DESCRIPTIONS')
weights = [x for x in table('MEASUREMENT-WEIGHT-TRANSCRIPTION') if x['scheme'] in ('F1','F2')]
assert len(clauses) == len(weights) == 8
assert [(r['方案'], r['列序'], r['名目'], r['分值']) for r in clauses] == [
    (r['scheme'], r['index'], r['label'], r['points']) for r in weights]
assert all(x['物283谓语'] != y['物283谓语'] for x, y in zip(clauses[:4], clauses[4:]))
assert [(x['方案'], x['名目']) for x in clauses if '充聚' in x['物283谓语']] == [
    ('F1','声音'), ('F2','气色')]
assert [[sum(int(x['分值']) for x in clauses if x['物272内外'] == side and x['方案'] == scheme)
         for side in ('内','外')] for scheme in ('F1','F2')] == [[50,50],[40,60]]
print('三本字数与八项谓语通过。两表按物272内外重组为50/50、40/60。')
