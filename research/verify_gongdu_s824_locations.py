"""Check S-824 snapshots separately. Inputs contain a line number TAB the extraction line."""
import argparse
import csv
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parent
START = 2104
END = 2380
OUTSIDE = (1896, 2736, 4182, 4192, 4203)


def load(stem):
    with (ROOT / ('GONGDU-' + stem + '-R1.csv')).open(encoding='utf-8-sig') as file:
        return list(csv.DictReader(file))


def find(lines, n, terms):
    window = range(n - 1, n + 2)
    if not all(i in lines and lines[i].strip() for i in window):
        raise ValueError(f'L{n} incomplete window')
    hits = [i for i in window if all(t in lines[i] for t in terms)]
    if len(hits) != 1:
        raise ValueError(f'L{n} expected one match, got {len(hits)}')
    return hits[0]


def read(stream):
    result = {}
    for line in stream:
        n, body = line.rstrip('\r\n').split('\t', 1)
        if int(n) in result:
            raise ValueError('duplicate input number ' + n)
        result[int(n)] = body
    return result


def verify(rows, marks, lines=None, shift=0):
    sources = load('BAOQUE-PAGE-COLLATION') + load('V10-DETAIL-READINGS')[:67]
    assert len(rows) == len(sources) == 75
    assert len({r['key'] for r in rows}) == len(rows)
    grouped = {}
    for entry, src in zip(rows, sources):
        assert entry['key'] == src['key'] and entry['then'] == src['parallel_line']
        n = int(entry['then'])
        assert int(entry['lines_6123']) == n and int(entry['lines_6124']) == n + 1
        assert src['parallel']
        grouped.setdefault(n, []).append(src['parallel'])
    assert len({r['then'] for r in rows[:40]}) == 29
    assert len(marks) == 27
    assert [m['entry'] for m in marks] == [c+str(j+1) for c,k in zip('DLT',(11,12,4)) for j in range(k)]
    if lines is not None:
        for n, terms in grouped.items():
            if find(lines, n+shift, terms) != n+shift:
                raise ValueError(f'wrong snapshot or changed coordinates near {n}')
        hits = [(n, m[1], m[2]) for n in range(START+shift, END+shift+1)
                for m in re.finditer(r'(\d+)([.、·])', lines[n])]
        assert hits == [(int(r['other_line'])-1+shift, r['other_number'], r['other_mark']) for r in marks]
        assert '祖脉' in lines[START+shift] and '不足月' in lines[END+shift]
    return len(grouped)


def compare(a, b):
    sample = set(range(START, END+2)) | {n+d for n in OUTSIDE for d in (-1,0,1)}
    for n in sorted(sample):
        if n not in a or n+1 not in b or a[n] != b[n+1]:
            raise ValueError(f'unmatched line {n} and {n+1}')
    return len(sample)


def tests():
    probe = {9: '前', 10: '中', 11: '甲乙'}
    assert find(probe, 10, ['甲', '乙']) == 11
    assert find({9: '甲乙', 10: '中', 11: '后'}, 10, ['甲', '乙']) == 9
    for bad in [{9: '前', 11: '甲乙'}, {**probe, 10: '甲乙'},
                {**probe, 11: '甲'}, {9: '甲', 10: '乙', 11: '后'}]:
        try:
            find(bad, 10, ['甲', '乙'])
        except ValueError:
            continue
        raise AssertionError('bad input accepted')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run without -O')
    cli = argparse.ArgumentParser()
    mode = cli.add_mutually_exclusive_group()
    mode.add_argument('--stdin', choices=('6123', '6124'), help='identify snapshot explicitly')
    mode.add_argument('--pair', nargs=2, type=Path, metavar=('SHORT', 'LONG'))
    args = cli.parse_args()
    tests()
    rows, marks = load('S824-LOCATIONS'), load('V10-ENTRY-MARKS')
    count = verify(rows, marks)
    if args.pair:
        with args.pair[0].open(encoding='utf-8-sig') as f, args.pair[1].open(encoding='utf-8-sig') as g:
            short, long = read(f), read(g)
        verify(rows, marks, short, 0)
        verify(rows, marks, long, 1)
        print('Equal line pairs:', compare(short, long))
    elif args.stdin:
        verify(rows, marks, read(sys.stdin), int(args.stdin)-6123)
    print(f'75 loci on {count} lines. Input:', 'pair' if args.pair else args.stdin or 'none')
