"""Check transcribed coordinates. Optional source check requires PyMuPDF."""
import argparse
import csv
import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def rows(stem):
    with (ROOT / ('GONGDU-' + stem + '-R1.csv')).open(encoding='utf-8-sig') as file:
        return list(csv.DictReader(file))


def check(witness, endings):
    old = rows('BAOQUE-PAGE-COLLATION')
    colors = rows('SUPPLEMENT-FIVE-COLOR-CLAUSES')
    assert len(witness) == len(old) == 8 and len(endings) == len(colors) == 6
    for record, other, line in zip(witness, old, (18, 15, 2, 13, 13, 14, 21, 3)):
        assert all(record[k] == other[k] for k in ('key', 'page', 'literal'))
        assert int(record['row']) == line

    def index(ref):
        page, line = map(int, ref.split('.'))
        assert page in (313, 314) and 1 <= line <= 26
        return (page - 313) * 26 + line

    for i, (row, prior) in enumerate(zip(endings, colors)):
        assert all(row[k] == prior[k] for k in ('条', '色名', '血缕记载'))
        assert prior['反有利益条件'] == '有'
        a, b, c, d = [index(row[k]) for k in ('条首', '如反有利益', '于', '后')]
        assert a < b <= c <= d
        assert a == (12, 16, 21, 25, 29, 33)[i]
        assert b == (15, 19, 24, 27, 31, 35)[i]
        assert d + 1 == (index(endings[i + 1]['条首']) if i < 5 else 37)
        assert d - c == int(i == 4)
        assert row['结语'] == ('失败' if not i else '应证' if i < 3 else '以应证') + '于后也'


def main():
    if not __debug__:
        raise RuntimeError('Run without -O')
    parser = argparse.ArgumentParser()
    parser.add_argument('--pdf', type=Path)
    pdf = parser.parse_args().pdf
    w, e = rows('BAOQUE-ORIGINAL'), rows('BAOQUE-ENDINGS')
    check(w, e)
    for table, i, key, bad in [(w, 2, 'literal', '棺财运'), (e, 0, '结语', '应证于后也'),
                               (e, 4, '于', '314.06')]:
        saved = table[i][key]
        table[i][key] = bad
        try:
            check(w, e)
        except AssertionError:
            pass
        else:
            raise AssertionError('Missed mutation')
        finally:
            table[i][key] = saved
    if pdf:
        import fitz
        assert pdf.stat().st_size == 102386595
        with pdf.open('rb') as f:
            digest = hashlib.sha256()
            for chunk in iter(lambda: f.read(1048576), b''):
                digest.update(chunk)
        assert digest.hexdigest() == '7cdf73b639a8d995d3ad086d013ed70afa967a1e42b6bdd449b6c87ad35974ad'
        with fitz.open(pdf) as doc:
            assert len(doc) == 338
        print('S-001 identity OK')
    print('8 witnesses, 6 endings, 3 mutations OK')


if __name__ == '__main__':
    main()
