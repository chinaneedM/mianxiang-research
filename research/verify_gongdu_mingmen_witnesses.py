"""Check witness layers, not the truth of any historical claim."""
from verify_gongdu_three_entries import read


def check():
    rows = read('MINGMEN-WITNESSES')
    assert all(all(r.values()) for r in rows)

    def group(r, fields):
        return tuple(r[k] for k in fields.split())

    rec = {(r['来源'], r['层']): r for r in rows}
    assert len(rec) == len(rows) == 7
    assert [r['层'] for r in rows if r['脉停'] == '必'] == ['白话栏按语']
    assert all(r['脉停'] == r['下陷'] for r in rows)
    assert {group(r,'来源 过眼后 动脉可后 脉停 下陷字 下陷') for r in rows
            if r['下陷字'] != '-'} == {
                ('S-001','运','诊','不','内','不'),('S-194','运','诊','不','内','不'),
                ('S-488','缺','缺','不','内','不'),('S-824','运','诊','亦','肉','亦')}
    terms = [r for r in rows if r['听后'] != '-']
    assert len(terms) == 5
    for r in terms:
        expected = ('宫','亦为','耳','如') if r['来源']=='S-824' else ('官','不写','再','加')
        assert group(r,'听后 命根前 突高前 平而前') == expected
        assert group(r,'旧说 当时') == ('不能满三十','难满十二')
    for page, ids in [(241, ['D6','D7']), (253, ['H02','H06'])]:
        for key, name in zip(ids, ['命门','交关']):
            marks = [r for r in read(f'{page}-LABELS') if r['entry'] == key]
            assert len(marks)==2 and {group(r, 'viewer_side reading') for r in marks} == {
                ('左',name),('右',name)}
    assert [r['jue_reading'] for r in read('V10-SIX-FU-SEASON')
            if r['entry'] in ('D6','D7')] == ['肾绝','两绝']
    print('D6–7 OK | 7 witness rows, 5 age parallels, 8 chart labels, 2 jue readings')


if __name__ == '__main__':
    check()
