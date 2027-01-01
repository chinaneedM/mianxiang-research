"""Check the 34-entry index. Optionally compare two UTF-8 extracts, titles through end of entry 34."""
import csv
import re
import sys
from pathlib import Path


def require(condition, what):
    if not condition:
        raise ValueError(what)


def read_extract(path):
    raw = ''.join(Path(path).read_text(encoding='utf-8').split())
    slots = list(re.finditer(r'([一二三四五六七八九十廿卅]+)．([^：]{2})：', raw))
    require(len(slots) == 34 and slots[0].start() == 0, 'expected 34 numbered entries only')
    cuts = [s.start() for s in slots] + [len(raw)]
    return [raw[l:r] for l, r in zip(cuts, cuts[1:])]


def audit(rows, sources):
    require([int(r['序']) for r in rows] == list(range(1, 35)), 'order')
    require(len({r['题'] for r in rows}) == 34, 'duplicate title')
    require([int(r['S518行']) for r in rows] == list(map(int, '66 68 70 72 74 75 77 79 81 83 85 86 88 90 92 94 96 98 99 101 103 105 107 109 110 112 114 116 118 120 122 123 125 127'.split())), 'line')
    require([r['物页'] for r in rows] == ['121']*8 + ['122']*9 + ['122–123'] + ['123']*9 + ['124']*7, 'page')
    require(sum(int(r['压行字数']) for r in rows) == 2646, 'length')
    for name, expect in [('盛世', {3,7,22,29,30,31,32,33}), ('乱世', {3,6,7,9,10,16,18,22,23,29,30,31,32,33}), ('异位数', {20})]:
        require(all(r[name] == str(int(i in expect)) for i, r in enumerate(rows,1)), name)
    if sources:
        require(len(sources) == 2, 'give S-194 then S-518, or neither')
        a, b = map(read_extract, sources)
        diffs = []
        for i, (x, y, row) in enumerate(zip(a, b, rows), 1):
            require(len(x) == len(y) == int(row['压行字数']), ('size', i))
            for line in (x, y):
                require(line.split('：')[0].split('．')[1] == row['题'], ('title', i))
                require(all(int(row[k]) == int(k in line) for k in ['盛世','乱世']), ('era', i))
            diffs.extend((i,j,c,d) for j,(c,d) in enumerate(zip(x,y),1) if c != d)
        require(diffs == [(20,60,'征','徵')], diffs[:4])
    print('PASS', 'extracts + index' if sources else 'index only', '34 entries / 8 both / 6 luan only / 20 neither')


if __name__ == '__main__':
    with Path(__file__).with_name('GONGDU-V6-SHEN-34-R1.csv').open(encoding='utf-8',newline='') as f:
        audit(list(csv.DictReader(f)), sys.argv[1:])
