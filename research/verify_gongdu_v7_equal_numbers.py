"""Compare labels attached to the same printed number WITHIN a passage.

Only the two repository transcriptions are read. Blank slots stay blank.
"""
import csv
from collections import Counter, defaultdict
from pathlib import Path


def index(suffix):
    path = Path(__file__).with_name('GONGDU-' + suffix + '-R1.csv')
    with path.open(encoding='utf8', newline='') as f:
        rows = list(csv.DictReader(f))
    db = {r['条']: r for r in rows}
    if len(db) != len(rows):
        raise ValueError('duplicate row')
    return db


def require(ok, why):
    if not ok:
        raise ValueError(why)


def main():
    source = index('AGE-BASES-AND-ENDPOINTS')
    detail = index('V7-SINGLE-FORM-NUMBERS')
    main_keys = ['七基数', '七提前', '七提后']
    minor = ['加一','加二','加三','加四','加五','一后','二前重','二后','三前','三后','四前','五后']
    expected = {('加一','三前'), ('七提后','加二','四前'), ('加三','一后'),
                ('加四','二后'), ('加五','三后')}
    labelled = ('七基数','二前重')
    sizes = Counter()
    for i in range(1, 8):
        key = 'M' + str(i)
        groups = defaultdict(list)
        for row, fields in [(source[key], main_keys), (detail[key], minor)]:
            for field in fields:
                if row[field]:
                    groups[int(row[field])].append(field)
        require(len(groups) == 8, key)
        repeated = {tuple(v) for v in groups.values() if len(v) > 1}
        require(repeated == (expected if i < 3 else expected | {labelled}), key)
        sizes.update(map(len, groups.values()))
    require(sizes == {1: 16, 2: 33, 3: 7}, sizes)
    print('PASS 7 passages, printed slots:', sum(n*c for n,c in sizes.items()),
          'groups:', sum(sizes.values()), 'multiplicity:', dict(sorted(sizes.items())))


if __name__ == '__main__':
    main()
