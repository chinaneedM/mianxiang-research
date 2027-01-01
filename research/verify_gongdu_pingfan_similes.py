"""Recover the two lists from each witness. Use only local transcribed fragments."""
import argparse
import csv
from pathlib import Path
import re
import sys

TABLE = Path(__file__).with_name('GONGDU-PINGFAN-SIMILES-R1.csv')
NORMAL = str.maketrans('雞蓮櫻蜆狀', '鸡莲樱蚬状')


def extract(key, text):
    cleaned = re.sub(r'[\s、，；。,;]', '', text.translate(NORMAL))
    pattern = '大如(.+)之状小如(.+)之形' if key[0] == 'J' else '大者若(.+)等状小者如(.+)之形'
    match = re.fullmatch(pattern, cleaned)
    if not match or any(len(part) % 2 for part in match.groups()):
        raise ValueError(key)
    return [re.findall('..', part) for part in match.groups()]


def lists():
    with TABLE.open(encoding='utf-8-sig') as f:
        header, *rows = csv.reader(f)
    assert header == ['譬形', '医鉴大', '医鉴小', '正宗大', '正宗小']
    assert len(rows) == len(set(r[0] for r in rows)) == 13
    assert all(len(r) == 5 and any(r[1:]) for r in rows)
    groups = []
    for column, size in enumerate((3, 3, 6, 6), 1):
        seq = sorted((int(r[column]), r[0]) for r in rows if r[column])
        assert [i for i, _ in seq] == list(range(1, size+1))
        groups.append([x for _, x in seq])
    a, b, c, d = map(set, groups)
    assert not (a & b or c & d)
    assert a & c == {'鸡冠', '莲花'} and b & d == {'牛奶', '鸡心'}
    assert a & d == {'核桃'} and not b & c
    assert b - d == {'樱桃'} and '樱珠' in d - b
    return groups


def check(stream, groups):
    seen = set()
    for key, text in csv.reader(stream, delimiter='\t'):
        assert key in ('J1', 'J2', 'JQ', 'W1', 'W2') and key not in seen
        seen.add(key)
        assert extract(key, text) == (groups[:2] if key[0] == 'J' else groups[2:]), key
    assert len(seen) == 5


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run without -O')
    parser = argparse.ArgumentParser()
    parser.add_argument('--stdin', action='store_true')
    args = parser.parse_args()
    groups = lists()
    if args.stdin:
        check(sys.stdin, groups)
    print('13 terms, 5 shared, 1 switches groups. Five excerpts checked:', args.stdin)
