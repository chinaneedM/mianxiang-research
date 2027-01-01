"""Compare a bounded re-read with historical S-824 locations, without changing either."""
import argparse
import csv
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent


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


def verify(rows, lines=None):
    anchors = load('BAOQUE-PAGE-COLLATION') + load('V10-DETAIL-READINGS')[:32]
    assert len(rows) == len(anchors) == 40
    assert len({r['key'] for r in rows}) == 40
    grouped = {}
    for entry, src in zip(rows, anchors):
        assert entry['key'] == src['key'] and entry['then'] == src['parallel_line']
        assert src['parallel']
        n, m = int(entry['then']), int(entry['observed'])
        assert abs(m - n) <= 1
        grouped.setdefault(n, []).append((m, src['parallel']))
    prior = -1
    for n, references in sorted(grouped.items()):
        targets, terms = zip(*references)
        assert len(set(targets)) == 1 and targets[0] > prior
        prior = targets[0]
        if lines is not None:
            hit = find(lines, n, terms)
            if hit != targets[0]:
                raise ValueError(f'L{n} found at L{hit}, differs from recorded re-read')
    counts = Counter(int(r['observed']) - int(r['then']) for r in rows)
    assert counts == {0: 5, 1: 35}
    print(f'40 loci, {len(grouped)} distinct lines, shifts {dict(counts)}, input checked={lines is not None}')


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
    cli.add_argument('--stdin', action='store_true', help='S-824 line number TAB text, including adjacent lines')
    lines = None
    if cli.parse_args().stdin:
        lines = {}
        for line in sys.stdin:
            n, body = line.rstrip('\n').split('\t', 1)
            if int(n) in lines:
                raise ValueError('duplicate input number ' + n)
            lines[int(n)] = body
    tests()
    verify(load('S824-LOCATIONS'), lines)
