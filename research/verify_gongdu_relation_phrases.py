"""核物286、287关系摘组与原分表。只比较原词和表内数。"""
from pathlib import Path
import csv


def table(name):
    with Path(__file__).with_name('GONGDU-' + name + '-R1.csv').open(
            newline='', encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


rows = table('V12-RELATION-PHRASES')
original = [r for r in table('MEASUREMENT-WEIGHT-TRANSCRIPTION') if r['scheme'] in ('F4H','F5')]
assert len(rows) == 27
assert [(r['表号'],r['表内序'],r['名目'],r['物页'],r['分值']) for r in rows] == [
    (r['scheme'],r['index'],r['label'],r['S001_PDF页'],r['points']) for r in original]
a,b = [{r['名目']:r for r in rows if r['表号']==s} for s in ('F4H','F5')]
common = a.keys() & b.keys()
assert len(common) == 10
assert a.keys()-common == {'上停全额','法令两腮合项'}
assert b.keys()-common == {'天仓','地库','泪堂','法令','两腮'}
assert [sum(int(t[k]['分值']) for k in common) for t in (a,b)] == [59,86]
assert [k for k in common if a[k]['分值'] == b[k]['分值']] == ['水星']
assert {k for k in common if a[k]['关系词摘组'] == b[k]['关系词摘组']} == set()
assert a['发鬓']['关系词摘组'] == '刑克劳逸' and b['发鬓']['关系词摘组'] == '劳逸刑克'
assert all([k for k,r in t.items() if '船行' in r['关系词摘组']] == ['人中'] for t in (a,b))
assert [k for k,r in b.items() if '水运' in r['关系词摘组']] == ['地库']
assert a['法令两腮合项']['关系词摘组'] == '寿征间接/奴仆牛马'
assert [b[k]['关系词摘组'] for k in ('法令','两腮')] == ['寿征兼谋','奴仆六畜']
print('27行，10个同名项。水星同值异辞，船行两见，水运另列。')
