"""Audit eight historical phrases, not anatomical positions."""
from pathlib import Path
import csv
import sys
from xml.etree import ElementTree
from verify_gongdu_v8_59_sites import load

ROOT = Path(__file__).resolve().parent


def table(key):
    with (ROOT / ('GONGDU-' + key + '-R1.csv')).open(encoding='utf-8-sig') as f:
        return list(csv.reader(f))[1:]


def check(rows, nodes):
    assert [r[0] for r in rows] == list('ABCDEFGH')
    assert [r[2] for r in rows] == ['蚕囊']*3 + ['元武']*3 + ['玄武']*2
    assert [r[1] for r in rows] == ['八']*4 + ['十']*2 + ['十一']*2
    assert [r[6] for r in rows] == '649 651 652 657 2359 2360 2746–2747 2747'.split()
    for key, volume, _, _, base, alt, _, total in rows:
        assert total == ('5957' if volume == '十' else '5908')
        assert (base,alt) == (nodes[key+'-base'],nodes[key+'-alt'])
        for j, c in enumerate('下斜露'):
            assert nodes.get(f'{key}-{j}') == (c if c in base else None)
    for c, ids in [('下','ABD'),('斜','EFGH'),('露','ACEFGH'),('斜插','GH')]:
        assert ''.join(r[0] for r in rows if c in r[4]) == ids
    assert [r[0] for r in rows if r[4] != r[5].replace('，','。')] == list('ABF')
    detail = {r[0]: r for r in table('V10-DETAIL-READINGS')}
    for row, code in zip(rows[4:6], ['T2d','T2e']):
        old = detail[code]
        assert (row[4],row[5]) == (old[3],old[5])
    pair = [r for r in table('V11-COLOR-CLAUSES') if r[0]=='H11' and r[2] in ['3','4']]
    assert [r[4].split('。')[0] for r in rows[6:]] == [r[5] for r in pair]
    assert [r[5].split('，')[0] for r in rows[6:]] == [r[9] for r in pair]


if __name__ == '__main__':
    rows = table('JIN-EIGHT-PHRASES')
    svg = ElementTree.parse(ROOT.parent / 'assets/research/gongdu-jin-eight-phrases-r1.svg')
    check(rows, {e.get('id'): e.text for e in svg.iter() if e.get('id')})
    if sys.argv[1:]:
        web, other = map(load, sys.argv[1:])
        for r in rows[:4]:
            assert r[4] in web[int(r[3].split('下')[1])]
            assert r[5] in other[int(r[6])]
        assert (other[657]+other[658]).count('三年') == 2
    print('PASS: eight phrases, three word columns, two cross-volume tables')
