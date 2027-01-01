"""Cross-check figure order and pigment groups. No OCR."""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def read(stem):
    with (ROOT / (stem + '-R1.csv')).open(encoding='utf-8-sig') as stream:
        return list(csv.DictReader(stream))


def verify(rows):
    assert len(rows) == len({r['题名'] for r in rows}) == 16
    for i, r in enumerate(rows):
        assert (int(r['物页']), int(r['印页']), int(r['右起'])) == (87+i//4, 39+i//4, 1+i%4)
    entries = {r['旧表号']: r['题名'] for r in read('GONGDU-V7-MOUTH-19')}
    assert entries['M01'] == rows[1]['题名']
    assert entries['M05'] + '口' == rows[2]['题名']
    assert entries['M14'] == '涂朱' and all(r['题名'] != '涂朱口' for r in rows)
    hits = [(r['题名'], r['图下唇色']) for r in rows if r['图下唇色'] != '未明写']
    assert hits == [('方口', '朱砂'), ('仰月口', '丹'), ('弯弓口', '丹'),
                    ('樱桃口', '胭脂'), ('覆船口', '牛肉色')]


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run without -O')
    data = read('MAYI-GONGDU-RED-LIPS')
    verify(data)
    for idx, key, change in [(0, '右起', '4'), (3, '图下唇色', '未明写'), (15, '图下唇色', '丹')]:
        altered = [dict(r) for r in data]
        altered[idx][key] = change
        try:
            verify(altered)
        except AssertionError:
            continue
        raise AssertionError('Unexpected acceptance')
    print('16 columns, 5 comparisons, 3 negative tests passed')
