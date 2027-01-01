"""核卷十三物302的五例与卷十二五十段。只比较字面题名、五行与得减。"""
import csv
from pathlib import Path


def read(stem):
    with Path(__file__).with_name('GONGDU-' + stem + '-R1.csv').open(
            encoding='utf-8-sig', newline='') as fh:
        return list(csv.DictReader(fh))


cases = read('V13-FIVE-TONE-CASES')
rows = read('VOICE-FORM-CLOSINGS')
parallel = read('QING-VOICE-PARALLELS')
assert len(cases) == len(parallel) == 5 and len(rows) == 50
target = dict(zip('金木土水火', '木土水火金'))
assert ''.join(c['形'] for c in cases) == '木土火金水'
assert [c['音词'] for c in cases] == ['铿锵', '清秀', '韵长', '躁急', '沉迟']
matched, exact = [], []
for i, c in enumerate(cases, 1):
    shape, tone = c['形'], c['音行']
    assert str(i) == c['物302序'] and target[tone] == shape
    assert c['原句后半'].startswith('而使' if i == 3 else '而反')
    group = [r for r in rows if r['形行'] == shape and r['音行'] == tone]
    assert len(group) == 2
    assert '/'.join(r['条序'] for r in group) == c['卷十二同音行条']
    names = [r for r in group if r['总列'] == c['音词']]
    assert '/'.join(r['条序'] for r in names) == c['卷十二同名条']
    assert all('减少分数' in r['结语'] for r in group)
    related, = [p for p in parallel if p['形'] == c['物274相应形']]
    assert related['形'] == tone and related['卷十二声条'] == group[0]['条序']
    if i == 1:
        assert c['音词'] in related['物274比声']
    if i == 4:
        assert related['物274比声'].endswith(c['音词'][::-1])
    matched.extend(group)
    exact.extend(names)
assert {r['条序'] for r in matched} == set(map(str, range(1, 11)))
assert len([r for r in rows if target[r['音行']] == r['形行']]) == 10
assert [r['条序'] for r in exact] == ['1', '4', '5']
assert sum('减少分数' in r['结语'] for r in rows if target[r['形行']] == r['音行']) == 5
print('物302五例，三题同名，十段同向皆减。反向十段仅五减。')
