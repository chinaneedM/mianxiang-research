"""Check the eleven sections, optionally against three local transcriptions."""
import csv
import hashlib
from pathlib import Path
import sys

INDEX = Path(__file__).with_name("GONGDU-V9-LINE-LOCATORS-R1.csv")
LENGTHS = [562,330,374,409,435,345,285,380,318,304,412]
PAGES = [205,206,206,207,207,208,208,209,209,210,210]
COUNTS = [8,4,6,6,6,7,5,10,4,4,6]
DIGESTS = ["5eec7176620aeeac7da6cf0baf12889bd8ad38999e39c34590b1403255e6c564", "c5c8eb11243ecaa7a7f2dae9616c1492a55d8090c3c23f70d722d9cfaeaeae70", "a7c80a9180705c283e2b5b2b7cc5669ab31119da3f6e8971b43f06cfa3b2232e"]
SHORT = [(1,331,'运'),(5,17,'浅'),(6,236,'贼'),(7,271,'浅'),(10,142,'诚'),(10,192,'诚')]
QUAN = [(1,99,'征','徵'),(1,182,'征','徵'),(1,320,'复','覆'),
        (8,378,'征','徵'),(11,311,'复','覆')]


def load_index():
    with INDEX.open(encoding='utf-8', newline='') as f:
        rows = list(csv.reader(f))[1:]
    assert len(rows) == sum(COUNTS) == 66
    expected = [i for i, n in enumerate(COUNTS, 1) for _ in range(n)]
    last = (0, 0)
    for n, (idx, part, page, pos, text, place, detail) in enumerate(rows, 1):
        i, p = int(part), int(pos)
        assert n == int(idx) and expected[n-1] == i and int(page) == PAGES[i-1]
        assert (i,p) > last and 1 <= p <= LENGTHS[i-1] - len(text) + 1
        assert text and place and detail
        last = (i,p)
    assert [r[4] for r in rows if '井字' in r[6] or r[4]=='井字形'] == [
        '井字形','大阴骘纹','小阴骘纹','井字纹','井印纹']
    assert [(r[1], r[5]) for r in rows if r[4]=='孤寿纹'] == [('1','两口角'),('11','口角')]
    assert [r[4] for r in rows if r[4].startswith('悬针')] == ['悬针痕','悬针纹']
    return rows


def compare(rows, paths):
    a,b,c = [Path(p).read_text(encoding='utf-8-sig').splitlines() for p in paths]
    assert list(map(len,a)) == LENGTHS and len(b) == len(c) == 11
    for _,i,_,p,word,_,_ in rows:
        assert a[int(i)-1].startswith(word, int(p)-1), (i,p,word)
    assert [(i,j,x) for i,s in enumerate(a,1) for j,x in enumerate(s,1)
            if x in '运浅贼诚'] == SHORT
    for i,s in enumerate(a,1):
        revised = list(s)
        for k,p,x,y in QUAN:
            if i == k:
                assert revised[p-1] == x
                revised[p-1] = y
        assert ''.join(revised) == b[i-1]
        assert ''.join(x for x in s if x not in '运浅贼诚') == c[i-1]
    for doc,digest in zip((a,b,c), DIGESTS):
        assert hashlib.sha256(''.join(doc).encode()).hexdigest() == digest
    print('Text comparison OK: 4154/4154/4148, 5 substitutions, 6 gaps')


if __name__ == '__main__':
    if not __debug__:
        sys.exit("Run without -O")
    rows = load_index()
    print('Index OK: 11 sections, 66 locators')
    if len(sys.argv)==4:
        compare(rows, sys.argv[1:])
    elif len(sys.argv)!=1:
        sys.exit('Supply S-194, S-527 and S-186 as 11 lines each')
