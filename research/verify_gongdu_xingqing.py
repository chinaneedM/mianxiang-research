"""Audit the index, or add three one-paragraph-per-line text witnesses in table order."""
from pathlib import Path
import csv
import sys


def check(test, where):
    if not test:
        raise ValueError(where)


def audit(table, sources):
    check(len(table) == 45, "44 paired paragraphs plus closing")
    check(len(sources) in (0, 3), "expected none or S-194 / 劝学 / 繁体")
    check(all(len(s) == 45 for s in sources), "extract boundaries")
    for name in ('S518劝学行', 'S518繁体行'):
        n = [int(row[name]) for row in table]
        check(sorted(set(n)) == n, name)
    for j, row in enumerate(table):
        key = (j+1, row['组'])
        check(row['组'] == ('末' if j == 44 else str(1+j//2)), key)
        check(row['版层'] == ('收束' if j == 44 else ('蓝解' if j%2 else '黑文')), key)
        check(row['S194物页'] == ('128' if j<9 else '129' if j<24 else '130' if j<40 else '130–131' if j==40 else '131'), key)
        check(row['劝学异位'] == {8:'4', 9:'15'}.get(j,'无'), key)
        if not sources:
            continue
        a, b, c = (src[j] for src in sources)
        check(len(a) == len(b) == len(c) == int(row['排本字位']), key)
        check(all(t.startswith('解：') == bool(j%2) for t in (a,b,c)), key)
        check(j%2 or a.startswith(row['起句定位']), key)
        diff = [(k, x, y) for k,(x,y) in enumerate(zip(a,b),1) if x != y]
        check(diff == ({8:[(4,'竖','竪')],9:[(15,'竖','竪')]}).get(j,[]), key)
    sizes = [sum(int(row['排本字位']) for row in table if row['版层']==k) for k in ('黑文','蓝解','收束')]
    check(sizes == [633,1390,55], sizes)
    print('PASS', 'index + three extracts' if sources else 'index only', sizes, sum(sizes))


if __name__ == '__main__':
    with Path(__file__).with_name('GONGDU-V6-XINGQING-PAIRS-R1.csv').open(encoding='utf-8', newline='') as f:
        rows = list(csv.DictReader(f))
    docs = [[''.join(line.split()) for line in Path(p).read_text(encoding='utf-8').splitlines() if line.strip()] for p in sys.argv[1:]]
    audit(rows, docs)
