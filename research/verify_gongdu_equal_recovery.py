"""Two readings of the incomplete lists, with optional verification of source windows."""
import csv
from collections import Counter
from itertools import combinations, permutations, product
from pathlib import Path
import re
import sys
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parent
INDEX = ROOT / 'GONGDU-EQUAL-RECOVERY-R1.csv'
HEADER = ['卷','物页','段或条','S194行','劝学行','繁体行','典藏行','S824行','底稿所见','S824所见','段内分述','对读条']
FORMS = '木水金土火'
EDGE = {frozenset(pair) for pair in combinations(FORMS, 2)}
LABELS = dict(zip(FORMS, ['清贵','大贵','权贵','富丰','劳贵']))


def completions(fragments):
    """Retain only attested element names. No stroke similarity or canonical sort."""
    seen = [frozenset(ch for ch in s if ch in FORMS) for s in fragments]
    fixed = [s for s in seen if len(s)==2]
    if len(set(fixed)) != len(fixed) or len(seen) != 10:
        return []
    free = [i for i,s in enumerate(seen) if len(s)<2]
    assert len(free) <= 3
    solutions = []
    for perm in permutations(EDGE.difference(fixed)):
        if all(seen[i] <= e for i,e in zip(free,perm)):
            candidate = seen.copy()
            for i,e in zip(free,perm):
                candidate[i] = e
            solutions.append(candidate)
    return solutions


def experiments(pairs):
    tally = Counter()
    truth = list(map(frozenset,pairs))
    for i,j in combinations(range(10),2):
        for x,y in product(pairs[i],pairs[j]):
            masked = pairs.copy()
            masked[i], masked[j] = x,y
            sol = completions(masked)
            assert truth in sol and len(sol) == 1+(x==y)
            tally[len(sol)] += 1
    assert tally == {1:150, 2:30}
    print('180 masks, unique / ambiguous:',tally[1],tally[2])


def water(sequence):
    options = []
    for ch in FORMS:
        if ch == '水':
            continue
        for pos in range(len(sequence)+1):
            row = sequence[:pos]+['水'+ch]+sequence[pos:]
            if set(row)=={'水'+c for c in FORMS if c!='水'}:
                options.append(row)
    return options


def orders(rows,previous):
    # A common ordering, deleting the element that names each section.
    other = {r[2]:''.join(token[1] for token in r[8].split('/')) for r in rows}
    ordered = {ch:''.join(x['second'] for x in previous
                          if x['group']=='ordered' and x['first']==ch) for ch in FORMS}
    assert [ch for ch in FORMS if other[ch]==ordered[ch]]==['木']
    scores = {}
    held_out = {}
    for seq in permutations(FORMS):
        name = ''.join(seq)
        scores[name] = sum(name.replace(ch,'')==other[ch] for ch in FORMS)
        held_out[name] = sum(name.replace(ch,'')==other[ch] for ch in FORMS if ch!='水')
    assert Counter(scores.values())=={0:101,1:15,2:2,3:2}
    assert {s for s in scores if scores[s]==3}=={'木水金火土','木水火金土'}
    best = [s for s in held_out if held_out[s]==max(held_out.values())]
    assert best==['木水金火土']
    assert best[0].replace('水','')=='木金火土' and other['水']=='木火金土'
    print('120 orders: best fit 3/5; withholding water reverses metal and fire')


def check(rows):
    assert len(rows)==15 and all(len(r)==12 for r in rows)
    first, second = rows[:5],rows[5:]
    with (ROOT / 'GONGDU-FORM-COMBINATION-STRUCTURE-R1.csv').open(encoding='utf8') as f:
        previous = list(csv.DictReader(f))
    gold = [x['first']+x['second'] for x in previous if x['group']=='equal']
    assert [r[2] for r in second] == [str(i) for i in range(26,36)]
    assert [r[8][:2] for r in second] == gold
    assert [r[1] for r in second] == [x['physical_start'] for x in previous if x['group']=='equal']
    pairs = []
    for form,r in zip(FORMS,first):
        listed = r[8].split('/')
        assert r[0]=='十一' and r[2]==form and len(listed)==4
        assert all(z[0]==form and z[2:]==('各牛' if z[:2]=='火金' else '各半') for z in listed)
        assert r[11].split('/')==[str(gold.index(z[:2] if z[:2] in gold else z[1::-1])+26) for z in listed]
        pairs.extend(z[:2] for z in listed)
    assert set(pairs)=={a+b for a,b in permutations(FORMS,2)}
    assert Counter(map(frozenset,pairs)) == {e:2 for e in EDGE}
    tokens = [x for r in first for x in r[9].split('/')]
    assert len(tokens)==19 and all(x.endswith('各半') for x in tokens)
    assert [x for x in tokens if x[:2] not in pairs]==['木人各半','本土各半','上水各半','上火各半']
    water_options = water([x[:2] for x in first[1][9].split('/')])
    assert len(water_options)==4 and water_options[-1]==[x[:2] for x in first[1][8].split('/')]
    svg=ET.parse(ROOT.parent/'assets/research/gongdu-equal-recovery-r1.svg')
    cells={el.get('id'):el.text for el in svg.iter() if el.get('id')}
    assert [[cells[f'w{i}{j}'] for j in range(4)] for i in range(4)]==water_options
    orders(first,previous)
    assert [r[9].split('各')[0] for r in second]==['木金','本水','木火','木上','水','金土','金火','水土','水火','土火']
    fragments = [r[9].split('各')[0] for r in second]
    solutions = completions(fragments)
    assert [(r[2],r[9][-2:]) for r in second if r[8][-2:]!=r[9][-2:]]==[('30','为局')]
    truth = list(map(frozenset,gold))
    assert len(solutions)==2 and truth in solutions
    assert [i+26 for i in range(10) if solutions[0][i]!=solutions[1][i]]==[27,30]
    for r,pair in zip(second,gold):
        assert r[0]=='十三' and r[10]=='/'.join(x+'主'+LABELS[x] for x in pair)
        assert r[8]==pair+'各半而'+{'28':'成局','30':'为用'}.get(r[2],'为局')
    # These tests use the same entry's own wording, independent of the order of the list.
    assert [s for s in solutions if '金' in s[4]]==[truth]
    assert [s for s in solutions if '木' in s[1]]==[truth]
    assert [r[2] for r in second if r[8][-2:]!=Counter(
        x[8][-2:] for x in second if x!=r).most_common(1)[0][0]] == ['28','30']
    shown=[[frozenset(cells[f'r{i}{j}']) for j in (1,2)] for i in range(2)]
    assert shown[1]==[truth[1],truth[4]] and shown[0]==shown[1][::-1]
    assert [cells[f'r{i}3'] for i in range(2)]==['不符','相符']
    # Counterexample: the set constraint alone accepts a swap of two whole headings.
    swapped=gold.copy()
    swapped[1],swapped[4]=swapped[4],swapped[1]
    assert len(completions(swapped))==1 and truth not in completions(swapped)
    experiments(gold)
    print('XI: one missing pair, four insertion slots. XIII: two assignments, one with local evidence.')


import re,sys
from pathlib import Path

# Optional web text windows. No pages from the private copy are distributed.
def lines(path):
    out={}
    for s in path.read_text(encoding='utf8').splitlines():
        m=re.fullmatch(r'L(\d+)(?:@P[\d-]+)?: *(.*)',s)
        assert m and int(m[1]) not in out
        out[int(m[1])]=''.join(m[2].split())
    return out


def get(base,n,a,b):
    f=lines(Path(base)/f'{n}.txt')
    return ''.join(f[i] for i in range(a,b+1) if n!=6937 or i in f)


def norm(x):
    return re.sub('[^一-鿿]','',x).translate(str.maketrans('為貴權勞豐無爭淩兩局','为贵权劳丰无争凌两局'))


def rowkey(start,stop):
    return str(start) if start==stop else f'{start}–{stop}'


def gather(base):
    xi = [(6324,6325,2833,2834),(6337,6337,2847,2848),(6352,6353,2867,2868),
          (6367,6368,2885,2885),(6381,6382,2903,2904)]
    def entries(text):
        return re.findall('[木水金土火上本][木水金土火人]各[半牛]',text)
    heads = [[7692,7698,7701,7706,7711,7715,7721,7725,7729,7733,7738],
             [45,47,48,50,52,53,55,57,58,60,61],
             [291,293,294,296,298,299,301,303,304,306,307],
             [6937,6993,7019,7060,7102,7141,7191,7227,7262,7302,7340],
             [4501,4508,4512,4517,4522,4528,4535,4540,4544,4549,4554]]
    raw=[]
    for j,seq in enumerate(heads):
        end=[7740,61,307,7365,4556][j]
        blocks=[]
        for k,start in enumerate(seq[:-1]):
            line=get(base,seq[0],start,start)
            if j==4:
                assert re.match(str(k+26)+r'\.?',line)
                body=re.sub(r'^\d+\.?','',line)
            else:
                body=line.split('．',1)[1]
            body+=get(base,seq[0],start+1,seq[k+1]-1)
            if j==0 and k==4:  # L7715 ends 30 and starts 31 on the same extraction line
                body+=get(base,7692,7715,7715).split('卅一．')[0]
            blocks.append(norm(body))
        assert '客凌其主下犯其上' in blocks[5]
        assert '相用而不相容' in blocks[4]
        assert '金主劳贵而有为也' in norm(get(base,seq[0],seq[-1],end))
        raw.append(blocks)
    pairs = [x[:2] for x in raw[0]]
    for idx,(a,b,c,d) in enumerate(xi):
        part=entries(get(base,6324,a,b))
        assert part==entries(get(base,16,16+idx,16+idx))==entries(get(base,154,154+idx,154+idx))
        alt=entries(get(base,2833,c,d))
        ref=[str(next(k for k,p in enumerate(pairs,26) if set(p)==set(s[:2]))) for s in part]
        yield ['十一',str(268+idx//2),FORMS[idx],rowkey(a,b),str(idx+16),str(idx+154),
               '-',rowkey(c,d),'/'.join(part),'/'.join(alt),'-','/'.join(ref)]
    for idx,x in enumerate(raw[0]):
        assert x[19:25]=='而无主客之分' and all(v[idx][:25]==x[:25] for v in raw[1:4])
        y=raw[4][idx]
        alt=y.split('各半',1)[0]+'各半而'+y.split('各半而',1)[1][:2]
        if idx==4:
            assert '金水相争而无主各已分' in y and '金水相争' in y[22:]
        elif idx==1:
            assert '木主清贵水主大贵' in y
        assert y[len(alt):len(alt)+8]==(x[7:15] if idx!=2 else '木上清贵火主劳贵')
        yield ['十三',str(324+idx//5),str(idx+26),*[str(seq[idx]) for seq in heads],
               x[:7],alt,x[7:11]+'/'+x[11:15],'-']
    early=norm(get(base,7573,7573,7688))
    assert '金为权贵任劳有为' in early and '金形本为权贵任劳有为' in early
    assert early.count('火形本主劳贵机智')==4


def crosscheck(rows):
    for n in (11,13):
        with (ROOT/f'GONGDU-V{n}-HALVES-R1.csv').open(encoding='utf8') as f:
            known=list(csv.DictReader(f))
        if n==11:
            for r in rows[:5]:
                g=[p for p in known if p['组']==r[2]]
                assert [x['排印词'] for x in g]==r[8].split('/')
                assert [x['S824录文'] for x in g if x['S824录文']!='未见']==r[9].split('/')
                assert [x['卷十三条'] for x in g]==r[11].split('/')
        else:
            for r,p in zip(rows[5:],known,strict=True):
                assert r[8]==p['配对']+'各半'+p['各半之后'] and r[2]==p['条']
                assert [s[2:] for s in r[10].split('/')]==[p['前项'],p['后项']]


if __name__=='__main__':
    with INDEX.open(encoding='utf8') as f:
        header,*rows=csv.reader(f)
    assert header==HEADER
    check(rows)
    crosscheck(rows)
    if sys.argv[1:]:
        assert list(gather(sys.argv[1]))==rows
        print('Source windows agree with 15 rows')
