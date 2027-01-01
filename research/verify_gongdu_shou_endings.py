"""核物292–295两处收语。外部文字仅在调用者提供四份带行号摘录时读取。"""
import csv
import re
import sys
from pathlib import Path
from xml.etree import ElementTree as ET

root = Path(__file__).resolve().parent
table = root / 'GONGDU-V13-SHOU-ENDINGS-R1.csv'
diagram = root.parent / 'assets/research/gongdu-v13-shou-endings-r1.svg'
fields = ['次序', '物页', 'S194行', 'S187行', 'S559行', 'S235行',
          '底本前收', '底本后收', 'S187前收', 'S187后收']
standard = ('正受之厄年', '应受之厄年')
different = {(3, 0): '五受之厄年', (4, 3): '未见', (6, 3): '应受厄年',
             (17, 3): '应之厄年', (18, 2): '正受之厄字'}


def extract(path, source):
    # 网页行号只是复查位置。以文字顺序定条，避免被重号或两个条目共行干扰。
    chars, numbers = [], []
    for line in Path(path).read_text(encoding='utf-8-sig').splitlines():
        num, _, raw = line.partition(' ')
        part = ''.join(raw.split())
        chars.append(part)
        numbers.extend([int(num.removeprefix('L'))] * len(part))
    text = ''.join(chars).translate(str.maketrans('為應歲壽訣詳載於', '为应岁寿诀详载于'))
    pattern = r'\d+[.、，]' if source == 1 else r'[一二三四五六七八九十廿]+．'
    starts = list(re.finditer(pattern, text))
    assert len(starts) == 23, (source, len(starts))
    if source == 1:
        assert [int(m[0][:-1]) for m in starts] == [*range(1, 11), 10, *range(12, 24)]
    stop = text.index('公笃曰' if source != 3 else '公篤曰', starts[-1].end())
    assert '前已详载于量寿要' + ('决' if source == 1 else '诀') + '中' in text[stop:]
    ends = [m.start() for m in starts[1:]] + [stop]
    result = []
    for i, (start, end) in enumerate(zip(starts, ends), 1):
        body = text[start.end():end]
        a = re.findall(r'[正五]受之厄[年字]', body)
        b = re.findall(r'应受?之?厄年', body)
        assert len(a) == 1 and len(b) == (0 if source == 1 and i == 4 else 1)
        assert body.index('提' + ('後' if source == 3 else '后')) < body.index(a[0])
        if b:
            assert body.index(a[0]) < body.index(b[0])
        lo, hi = numbers[start.start()], numbers[end-1]
        result.append((str(lo) if lo == hi else f'{lo}–{hi}', a[0], b[0] if b else '未见'))
    return result


def compare(rows, paths):
    sources = [extract(p, j) for j, p in enumerate(paths)]
    for row, readings in zip(rows, zip(*sources)):
        assert [r[0] for r in readings] == row[2:6], (row[0], readings)
        for j, (_, a, b) in enumerate(readings):
            k = 8 if j == 1 else 6
            assert [a, b] == row[k:k+2], (row[0], j, a, b)


def verify():
    with table.open(encoding='utf-8', newline='') as f:
        header, *rows = csv.reader(f)
    assert header == fields and len(rows) == 23
    with (root / 'GONGDU-AGE-BASES-AND-ENDPOINTS-R1.csv').open(encoding='utf-8') as f:
        index = list(csv.DictReader(f))
    with (root / 'GONGDU-V13-RECEPTION-R1.csv').open(encoding='utf-8') as f:
        prior = list(csv.DictReader(f))
    assert len(prior) == len(rows)
    chart = ET.parse(diagram)
    cells = chart.findall('.//*[@data-slot]')
    labels = [t.text for t in chart.findall('.//{*}text') if t.get('x') == '40']
    assert labels[4:8] == ['底本   前收', 'S-187   前收', '底本   后收', 'S-187   后收']
    assert len(cells) == 92 and len(index) == len(rows)
    for i, row in enumerate(rows, 1):
        assert len(row) == 10 and row[:2] == [str(i), index[i-1]['卷十三页']]
        other = prior[i-1]
        assert [row[0], row[2], row[4]] == [other['序'], other['S194行'], other['S559行']]
        assert [s[:2] for s in row[6:8]] == [other['两端后'], other['结语']]
        for k, value in enumerate(row[6:]):
            assert value == different.get((i, k), standard[k % 2]), (i, k, value)
            cell = cells[(0, 2, 1, 3)[k]*23 + i-1]
            assert int(cell.get('y')) == (220, 333, 267, 380)[k]
            assert int(cell.get('x')) == 197 + 37*(i-1)
            assert cell.get('data-slot') == f'{i}-{k}' and cell.get('data-reading') == value
            assert cell.text == ('–' if value == '未见' else value[0] if value in standard else '异')
    first, second = [{r[0] for r in rows if r[j] == standard[0]} for j in (6, 8)]
    assert len(first) == len(second) == 22 and len(first & second) == 21
    assert sum(r[k] == r[k+2] for r in rows for k in (6, 7)) == 41
    if len(sys.argv) == 5:
        compare(rows, sys.argv[1:])
        print('四份摘录均按23条对齐。')
    elif len(sys.argv) != 1:
        sys.exit('用法：verify_gongdu_shou_endings.py [S194 S187 S559 S235]')
    print('两处收语共46格，41格同，5格异。两份正受各22处，重合21处。')


if __name__ == '__main__':
    verify()
