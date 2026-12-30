"""Recompute within-page label order. The inputs are historical text centres only."""
from decimal import Decimal as D
from pathlib import Path
from itertools import product
from io import StringIO
import csv
import sys

ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / 'GONGDU-EYE-AND-MOUTH-LABEL-ORDERS-R1.csv'
SIZES = {177: 50, 223: 39, 239: 39, 241: 38, 253: 18}
EPS = (0, 1, 2, 3, 5)
# Left to right or top to bottom in the viewer's frame.
CHAINS = [
    (177, 'x', 'P11L P09L M04 P09R P11R', '元武 中勾陈 命宫 中勾陈 元武'),
    (241, 'x', 'P10L P07L M04 P07R P10R', '玄武 中勾陈 后卫 中勾陈 玄武'),
    (239, 'x', 'P08L P07L M05 P07R P08R', '元后 天真 后卫 天真 元后'),
    (253, 'x', 'P06L P04L M03 P04R P06R', '元武 三阴 后卫 三阴 元武'),
    (223, 'x', 'P14L M09 P14R', '小肠 丹田 大肠'),
    (239, 'x', 'P03L M03 P03R', '右弼 前卫 左辅'),
    (241, 'x', 'P03L M03 P03R', '弼 元首 辅'),
]
for side in 'LR':
    CHAINS.extend([
        (177, 'y', f'P06{side} P09{side} P13{side} P14{side}', '上勾陈 中勾陈 下勾陈 泪堂'),
        (177, 'y', f'P09{side} P14{side}', '中勾陈 泪堂'),
        (241, 'y', f'P04{side} P07{side} P08{side}', '上勾陈 中勾陈 下勾陈'),
        (239, 'y', f'M08 P13{side} M09 M10', '宝仓 命符 气海 血海'),
        (241, 'y', f'M07 P14{side} M08 M09', '宝仓 命符 气海 血海'),
    ])


def labels():
    pages = {}
    for p, n in SIZES.items():
        with (ROOT / f'GONGDU-{p}-LABELS-R1.csv').open(encoding='utf-8', newline='') as f:
            raw = list(csv.DictReader(f))
        rows = {r['id']: r for r in raw}
        assert len(raw) == len(rows) == n
        for key, r in rows.items():
            assert int(r['pdf_page']) == p
            assert r['viewer_side'] == ('中' if key[0] == 'M' else {'L': '左', 'R': '右'}[key[-1]])
        pages[p] = rows
    for word, counts in [('中勾陈', [2, 0, 0, 2, 0]), ('命符', [2, 0, 2, 2, 0])]:
        assert [sum(r['reading'] == word for r in rows.values())
                for rows in pages.values()] == counts
    assert all(pages[177]['P14'+s]['relation'] == '疑读' for s in 'LR')
    assert all(pages[239]['P13'+s]['entry'] == 'C22' for s in 'LR')
    assert not any(r['entry'] == 'C12' for r in pages[239].values())
    return pages


def stable(a, b, e):
    # Each endpoint may move independently. Equality is NOT strict order.
    check = all(a + i*e < b + j*e for i, j in product([-1, 1], repeat=2))
    assert check == (b - a > 2*e)
    return '保序' if check else '未保'


def render():
    pages = labels()
    pairs = {}
    for p, axis, ids, words in CHAINS:
        ids = ids.split()
        assert [pages[p][k]['reading'] for k in ids] == words.split(), (p, ids)
        for k, h in zip(ids, ids[1:]):
            a, b = (pages[p][i] for i in (k, h))
            left, right = (D(r[axis+'_pt']) for r in (a, b))
            assert left < right
            pairs[p, axis, k, h] = [p, axis, k, a['reading'], a['relation'], h, b['reading'],
                                    b['relation'], right-left, (right-left)/2,
                                    *(stable(left, right, e) for e in EPS)]
    out = StringIO()
    writer = csv.writer(out, lineterminator='\n')
    writer.writerow(['物理页', '递增轴', '甲号', '甲签', '甲原录', '乙号', '乙签', '乙原录',
                     '字心差pt', '严格保序的单端误差上界pt不含', *(f'假设±{e}pt' for e in EPS)])
    writer.writerows(pairs[k] for k in sorted(pairs))
    assert stable(D(0), D(2), 1) == '未保'
    assert stable(D(0), D('2.25'), 1) == '保序'
    assert len(pairs) == 44
    return out.getvalue()


if __name__ == '__main__':
    data = render()
    if sys.argv[1:] == ['--write']:
        OUTPUT.write_bytes(data.encode())
    elif sys.argv[1:]:
        raise SystemExit('use --write to regenerate or no arguments to verify')
    if data.encode() != OUTPUT.read_bytes():
        raise SystemExit('stale label orders, check inputs and run --write')
    print('PASS: 184 indexed labels on 5 pages, 44 distinct ordered pairs, 5 tolerances.')
