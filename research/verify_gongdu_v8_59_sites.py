"""Check the 59 preselected sites. Optional four input files described in the note."""
import csv
import re
import sys
from collections import Counter
from difflib import SequenceMatcher
from hashlib import sha256
from pathlib import Path

ROOT = Path(__file__).resolve().parent
INDEX = ROOT / 'GONGDU-V8-59-SITES-R1.csv'
HEADER = '篇 条 S524行 条内位 S524字 524邻文 5908行 5909行 824对文 824邻文 最短对齐'.split()
WITNESS = 'ab41ac3610101beb0b52b40a6ec7bd9ba594c2c36d23abb537c423dfd6f35cdc'
UPPER = '27eb58723c7cc66526af86d1570d695e01f53605943c13b9e5f62b1d61839255'


def table(name):
    with (ROOT / ('GONGDU-V8-' + name + '-R1.csv')).open(encoding='utf8') as stream:
        return list(csv.DictReader(stream))


def load(path):
    lines = {}
    for line in Path(path).read_text(encoding='utf8').splitlines():
        match = re.fullmatch(r'L?(\d+)(?:: |\t)(.*)', line)
        if match:
            n = int(match[1])
            assert n not in lines, n
            lines[n] = ''.join(match[2].split())
    return lines


def distances(x, y):
    """Unit insert/delete/substitute costs for every pair of prefixes."""
    matrix = [list(range(len(y) + 1))]
    for i, a in enumerate(x, 1):
        row = [i]
        prev = matrix[-1]
        for j, b in enumerate(y, 1):
            row.append(min(row[-1]+1, prev[j]+1, prev[j-1]+(a != b)))
        matrix.append(row)
    return matrix


def align(x, y):
    """For a marked character, list every possible deletion or pairing on an optimal path."""
    targets = list(re.finditer('[谋贼运诚绦]', x))
    if not targets:
        return
    before, after = distances(x, y), distances(x[::-1], y[::-1])
    cost = before[-1][-1]
    blocks = SequenceMatcher(None, x, y, autojunk=False).get_opcodes()
    for mark in targets:
        i = mark.start()
        choices = []
        for j in range(len(y)+1):
            for width in (0, 1):
                k = j + width
                if k > len(y):
                    continue
                value = before[i][j] + (x[i] != y[j:k]) + after[len(x)-i-1][len(y)-k]
                if value == cost:
                    choices.append((j, k))
        _, a, b, left, right = next(block for block in blocks if block[1] <= i < block[2])
        if b-a == right-left:
            left += i-a
            right = left+1
        if len(choices) == 1:
            assert choices == [(left, right)], (i, choices)
        else:
            assert x[i] == '运' and y[left:right] == '一工'
            assert choices == [(left, left+1), (left+1, right)]
        yield i, left, right, len(choices)


def headings(u, r):
    starts = [n for n in range(200,433) if re.match(r'^\d+[.:,、]',r[n])]
    differences = {}
    same = Counter()
    for row,n in zip(table('QINGZHONG-66'),starts,strict=True):
        number = int(row['no'])
        left = u[int(row['line524'])].split('．',1)[1][:len(row['heading'])]
        assert left == row['heading']
        right = re.sub(r'^\d+[.:,、]','',r[n])[:len(left)]
        if left != right:
            differences[number] = (n,[(i,x,y) for i,(x,y) in enumerate(zip(left,right,strict=True),1) if x != y])
        else:
            same[row['group']] += 1
        if number == 40:
            assert n == 336 and left == right == '黑色红惨之气色'
    assert same == {'1':22,'2':19,'3':19}
    assert differences == {
        27:(280,[(4,'惨','侈')]), 29:(286,[(4,'惨','侈')]), 34:(313,[(4,'掺','惨')]),
        50:(371,[(3,'澡','躁')]), 52:(378,[(5,'之','这')]), 58:(400,[(7,'色','也')])}


def gather(upper, lower, short, long):
    u, v, r, t = map(load, (upper, lower, short, long))
    assert all(r[i] == t[i+1] for i in range(194, 692))
    sample = '\n'.join(r[i] for i in range(194, 692))
    assert sha256(sample.encode()).hexdigest() == WITNESS
    headings(u, r)
    digests = {z['series']:z['sha256'] for z in table('FOUR-WEB-DIGESTS') if z['source']=='524'}
    digests['轻重'] = UPPER
    for series, src, lo, hi, start, end, size in [
        ('轻重', u, 92, 210, 200, 432, 66),
        ('部位', v, 19, 64, 464, 525, 25),
        ('秘诀', v, 67, 104, 527, 673, 24),
    ]:
        web = [(k, src[k]) for k in range(lo, hi+1) if src[k]]
        assert sha256(''.join(s for _, s in web).encode()).hexdigest() == digests[series]
        starts = [n for n in range(start,end+1) if re.match(r'^\d+[.:,、]',r[n])]
        assert len(web) == len(starts) == size
        for ix, ((n, whole), l, w) in enumerate(zip(web, starts, starts[1:]+[end+1]), 1):
            x = whole.split('．', 1)[1]
            prefix = re.match(r'^(\d+)[.:,、]', r[l])
            assert int(prefix[1]) == ix
            y = ''.join(r[q] for q in range(l,w))[prefix.end():]
            lines = [q for q in range(l,w) for _ in r[q]][prefix.end():]
            for i, j, k, count in align(x,y):
                line = lines[j]
                yield list(map(str, [series, ix, n, i+1, x[i], x[i-2:i+3],
                                     line, line+1, y[j:k] or '∅', y[j-2:k+2], count]))


def check(rows):
    assert len(rows) == 59
    known = [(r['series'],r['entry'],r['pos_in_entry'],r['S524'])
             for r in table('FOUR-WEB-VARIANTS') if r['S186']=='∅' or r['S524']=='绦']
    assert [(r[0],r[1],r[3],r[4]) for r in rows if r[0]!='轻重'] == known
    prior, fifth = table('FOUR-WEB-VARIANTS'), table('FIFTH-WITNESS')
    assert len(prior) == len(fifth) == 51 and len(known) == 39
    assert [(q['series'],q['entry'],q['pos524'],q['S524']) for q in prior] == [
        (q['series'],q['entry'],q['pos524'],q['char524']) for q in fifth]
    assert [q['reading824'] for p,q in zip(prior,fifth)
            if p['S186']=='∅' or p['S524']=='绦'] == [r[8] for r in rows if r[0]!='轻重']
    expected = Counter()
    for r in table('QINGZHONG-66'):
        for col, char in [('mou','谋'),('zei','贼')]:
            expected[r['no'],r['line524'],char] += int(r[col])
    assert Counter((r[1],r[2],r[4]) for r in rows if r[0]=='轻重') == +expected
    assert Counter((r[4],r[8]) for r in rows) == {
        ('谋','谋'):36, ('贼','贼'):3, ('诚','诚'):1, ('谋','∅'):1,
        ('运','一工'):1, ('绦','降'):16, ('绦','线'):1}
    for s, entry, _, _, x, left, n, m, y, right, count in rows:
        assert int(m) == int(n)+1 and left[2] == x
        assert right[2:-2] == ('' if y == '∅' else y)
        assert int(count) == 1 + (x=='运')
        if y in {'∅','线'}:
            assert (s,entry) == ('秘诀','6')
    assert list(align('水运之','水一工之')) == [(1,1,3,2)]
    assert list(align('有谋必','有必')) == [(1,1,1,1)]


if __name__ == '__main__':
    with INDEX.open(encoding='utf8') as f:
        head, *saved = csv.reader(f)
    assert head == HEADER
    check(saved)
    if sys.argv[1:]:
        assert list(gather(*sys.argv[1:])) == saved
        print('Sources: 498 paired lines, 60/66 identical headings, 115 entries, 58 unique target alignments, one ambiguous')
    print('Index: 42 gaps (40 literal, one absent, one split), 17 color sites (16+1)')
