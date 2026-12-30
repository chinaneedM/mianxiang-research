"""Keep observed clusters, counted strings, and a reported total separate."""
from collections import Counter
from pathlib import Path
from functools import lru_cache
from itertools import combinations
import argparse
import csv
import re

BASE = Path(__file__).resolve().parent


def read(name):
    with (BASE / name).open(encoding='utf8', newline='') as f:
        return list(csv.DictReader(f))


def inspect_layout():
    rows = read('SHUIJING-99042-RIGHT-ROW-CENTRES-R1.csv')
    centres = read('GONGDU-THIRTEEN-CENTRAL-NAME-COMPARISON-R1.csv')
    earlier = read('SHUIJING-UPPER-ROW-CLUSTER-CANDIDATES-R1.csv')
    assert [r['中线参照'] for r in rows] == [r['水镜物理16图中心候选'] for r in centres]
    assert [int(r['行次']) for r in rows] == list(range(1,14))
    ys, lengths = [], []
    for r in rows:
        xs = list(map(int, r['主列簇心约x'].split()))
        ys.append(int(r['行高约y']))
        assert r['分行说明'] and xs == sorted(set(xs)) and 0 < min(xs) < max(xs) < 800
        lengths.append(len(xs))
    assert ys == sorted(set(ys)) and 0 < min(ys) < max(ys) < 1332
    assert [(r['中线参照'],r['另框约x']) for r in rows if r['另框约x']] == [('準頭','425')]
    assert Counter(lengths) == {9:4,10:9}
    old = [int(r['显示图人工分簇候选数']) for r in earlier]
    assert [i+1 for i in range(4) if lengths[i] != old[i]] == [2]
    assert (sum(old), sum(lengths[:4])) == (37,38)
    variants = {(upper, box): upper + sum(lengths[4:]) + box
                for upper in [sum(old),sum(lengths[:4])] for box in (0,1)}
    assert sorted(variants.values()) == [125,126,126,127]
    return variants


def analyse_lines(text):
    """Input: the consecutive nonempty label lines, starting at 玄武 and ending at 太陽."""
    raw = [re.sub(r'^L\d+:\s*', '', line.strip()) for line in text.splitlines()]
    clean = [re.sub(r'[\s、。，,]', '', line) for line in raw if line]
    if not clean or not clean[0].startswith('玄武') or not clean[-1].endswith('太陽'):
        raise ValueError('Check the two textual boundaries')
    if any(len(line) % 2 for line in clean):
        raise ValueError('Odd-length line. Inspect the source before segmenting.')
    words = [s[i:i+2] for s in clean for i in range(0, len(s), 2)]
    first = {}
    repeated = {}
    for i, word in enumerate(words, 1):
        if word in first:
            repeated[i] = first[word]
        else:
            first[word] = i
    return [len(line) for line in clean], repeated, words


def inspect_segments(excerpt=None):
    rows = read('SHENXIANG-HY1392-DIAGRAM-TEXT-LINE-SIZES-R1.csv')
    assert [int(r['检视行']) for r in rows] == list(range(107,208,2))+list(range(208,333,2))
    counts = [int(r['去标点字数']) for r in rows]
    assert Counter(counts) == {2:108, 6:4, 8:2}
    total = 0
    repeats = {}
    for row, n in zip(rows, counts):
        assert int(row['首序']) == total + 1
        total += n // 2
        assert int(row['末序']) == total
        if row['同形复见首序']:
            assert n == 2
            repeats[total] = int(row['同形复见首序'])
    assert sum(counts) == 256 and total == 128 and repeats == {126:125}
    assert total-len(repeats) == 127
    if excerpt is not None:
        measured, seen, words = analyse_lines(excerpt)
        assert measured == counts and seen == repeats
        assert words[124:126] == ['額角','額角']
        assert words.count('外陽') == 1 and words.count('父墓') == 1
    return total


def count_unanchored(rows, hits):
    """Keep the chosen slots and all literal anchors. Forget the 18 inferred readings."""
    missing = sorted(k for row, pos in zip(rows, hits) for k, j in zip(row, pos) if not j)
    bits = {k: 1 << i for i, k in enumerate(missing)}
    groups = []
    for row, pos in zip(rows, hits):
        anchored = [(-1,129)] + [(i,k) for i,k in enumerate(row) if pos[i]] + [(len(row),0)]
        for (a, upper), (b, lower) in zip(anchored, anchored[1:]):
            size = b - a - 1
            if not size:
                continue
            # One descending arrangement per subset between consecutive anchors.
            candidates = [k for k in missing if lower < k < upper]
            groups.append([sum(bits[k] for k in subset)
                           for subset in combinations(candidates, size)])
    groups.sort(key=len)

    @lru_cache(None)
    def ways(i, used):
        if i == len(groups):
            return int(used == (1 << len(missing)) - 1)
        return sum(ways(i+1, used | mask) for mask in groups[i] if not used & mask)

    return ways(0, 0)


def inspect_alignment(excerpt=None, songs=None):
    tab = read('SHENXIANG-HY1392-SONG-TO-DIAGRAM-INDEX-R1.csv')
    layout = read('SHUIJING-99042-RIGHT-ROW-CENTRES-R1.csv')
    assert [int(r['组次']) for r in tab] == list(range(1,14))
    assert [r['行名'] for r in tab] == [r['中线参照'] for r in layout]
    assert len({r['识典总歌章节'] for r in tab}) == 13
    rows = [list(map(int, r['推定图序由内向外'].split())) for r in tab]
    hits = [list(map(int, r['对应歌内起字序零为未直中'].split())) for r in tab]
    assert sorted(k for row in rows for k in row) == list(range(1,129))
    assert all(r == sorted(r, reverse=True) for r in rows)
    assert all(len(row) == len(pos) for row, pos in zip(rows,hits))
    assert all(0 <= j <= 27 for pos in hits for j in pos)
    assert [sum(j == 0 for j in pos) for pos in hits] == [1,2,1,1,1,2,2,1,1,1,3,0,2]
    assert sum(j > 0 for pos in hits for j in pos) == 110
    assert [i for i,pos in enumerate(hits,1) if (h := [j for j in pos if j]) != sorted(h)] == [8]
    assert rows[7][-2:] == [12,2] and hits[7][-2:] == [26,24]
    assert rows[2][0] == 125 and rows[3][0] == 126
    assert rows[1][4] == 74 and not hits[1][4]
    assert rows[5][3] == 85 and hits[5][3] == 13
    for i,(d,r) in enumerate(zip(tab,layout),1):
        n, box = int(d['59167框外簇']), int(d['59167鼻翼另框'])
        assert n == len(r['主列簇心约x'].split()) and box == int(bool(r['另框约x']))
        assert len(rows[i-1]) == n + box + int(i == 6)
    if songs is not None:
        if excerpt is None:
            raise ValueError('--songs also needs --excerpt')
        lines = [''.join(c for c in line if c.isalpha()) for line in songs.splitlines() if line.strip()]
        assert len(lines) == 13
        assert all(len(s) == 28 and s[2:4] == d['行名'] for s,d in zip(lines,tab))
        words = analyse_lines(excerpt)[2]
        choices = [[i for i, s in enumerate(lines,1) if word in s] for word in words]
        assert Counter(map(len,choices)) == {0:18, 1:108, 2:2}
        assert choices[124:126] == [[3,4],[3,4]]
        for s,row,pos in zip(lines,rows,hits):
            assert [s.find(words[k-1])+1 for k in row] == pos
            assert all(bool(j) == bool(choices[k-1]) for k,j in zip(row,pos))
    count = count_unanchored(rows,hits)
    assert count == 65520
    return count


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--excerpt', type=Path, help='optional local text, one display line per line')
    parser.add_argument('--songs', type=Path, help='optional 13 lines, each containing only one song')
    args = parser.parse_args()
    layout = inspect_layout()
    excerpt = args.excerpt.read_text(encoding='utf-8') if args.excerpt else None
    count = inspect_segments(excerpt)
    alternatives = inspect_alignment(excerpt, args.songs.read_text(encoding='utf-8') if args.songs else None)
    print(f'PASS: 110 literal anchors including two repeated forms, {alternatives} order-only fillings.')
    mode = 'with local excerpt' if args.excerpt else 'stored metadata only'
    if args.songs:
        mode += ' and 13 songs'
    print(f'PASS: right-hand scenarios {sorted(layout.values())}, {count} two-character units ({mode}).')
