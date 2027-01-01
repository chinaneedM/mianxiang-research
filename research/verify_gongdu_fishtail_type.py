"""Compare printed forms, never infer the missing diagram. PDF stays private."""
import argparse
import csv
import hashlib
import math
from pathlib import Path

BASE = Path(__file__).with_name("GONGDU-FISHTAIL-TYPE-R1")
SHA = "7cdf73b639a8d995d3ad086d013ed70afa967a1e42b6bdd449b6c87ad35974ad"
# Physical page and approximate centre in points from top left. The key is
# a locator from visual reading, not text extracted by the geometry test.
SITES = {
    "目所末": (306,411,138), "五代未": (299,435,644),
    "其纹印": (306,267,208), "印堂": (307,111,481),
    "庶妻即": (306,231,231), "即为离异": (306,340,254),
    "丙子": (306,363,114), "克子女": (306,99,231), "于当中": (306,340,231),
    "妻妾宫九": (117,147,177), "子女宫三": (307,279,341),
    "妻妾官三": (306,195,161), "妻妾官四": (307,171,387),
    "冲": (117,363,177), "衡": (306,75,184), "破": (307,207,411),
    "平九": (117,352,177), "平三": (306,63,184), "平四": (307,195,411),
    "爻九": (117,376,200), "爻名": (306,243,114), "爻中": (306,316,231),
    "爻再": (306,447,254), "爻四": (307,388,434),
    "棱泪": (307,110,317), "泪堂八": (117,110,82),
    "印堂平": (307,134,317), "考印堂": (307,255,293),
    "小露": (307,183,317), "不冲": (307,207,317),
    "幼小": (307,424,83), "小眼角": (117,147,154), "为不合法": (307,147,130),
}
PAIRS = [
    ("目所末","五代未"), ("其纹印","印堂"), ("其纹印","庶妻即"),
    ("其纹印","即为离异"), ("庶妻即","即为离异"),
    ("丙子","克子女"), ("丙子","于当中"),
    ("妻妾宫九","子女宫三"), ("妻妾官三","妻妾官四"),
    ("妻妾宫九","妻妾官三"), ("子女宫三","妻妾官四"),
    ("平九","平三"), ("平九","平四"), ("冲","衡"), ("冲","破"), ("衡","破"),
    *(("爻九", key) for key in ("爻名","爻中","爻再","爻四")),
    ("棱泪","泪堂八"), ("棱泪","印堂平"), ("印堂平","考印堂"), ("印堂平","印堂"),
    ("小露","幼小"), ("小露","小眼角"), ("小露","不冲"), ("不冲","为不合法"),
]
FIELDS = "甲位 乙位 甲页 乙页 甲段数 乙段数 距离pt 甲上横 甲下横 乙上横 乙下横".split()


def isolate(paths, x, y):
    # Group by overlapping horizontal projections before selecting a cell.
    pieces = sorted((min(q.x for q in p[1:]), max(q.x for q in p[1:]), j)
                    for j,p in enumerate(paths) if abs(p[1].y-y) <= 6)
    groups = []
    for lo,hi,j in pieces:
        if not groups or groups[-1][1] + .055 < lo:
            groups.append([lo,hi,[]])
        groups[-1][1] = max(hi, groups[-1][1])
        groups[-1][2].append(paths[j])
    return [p for lo,hi,parts in groups if abs((lo+hi)/2-x) < 5.6 for p in parts]


def points(parts):
    samples = set()
    for p in parts:
        for i in range(9):
            t = i / 8
            v = list(p[1:])
            while len(v) > 1:
                v = [a*(1-t) + b*t for a,b in zip(v, v[1:])]
            samples.add((v[0].x,v[0].y))
    x0 = min(x for x,_ in samples)
    y0 = min(y for _,y in samples)
    return [(x-x0,y-y0) for x,y in samples]


def distance(a,b):
    def directed(s,t):
        return max(min(math.dist(p,q) for q in t) for p in s)
    return max(directed(a,b), directed(b,a))


def spans(parts):
    # Span of horizontal straight segments, not the full ink width.
    bands = []
    for p in parts:
        if p[0] != 'l':
            continue
        a,b = p[1:]
        if abs(a.y-b.y) < .1 and abs(a.x-b.x) > 2:
            bands.append((a.y,a.x,b.x))
    split = (min(y for y,_,_ in bands) + max(y for y,_,_ in bands))/2
    result = []
    for top in (True, False):
        xs = [x for y,*ends in bands if (y < split) == top for x in ends]
        result.append(f'{max(xs)-min(xs):.2f}')
    return result


def extract(pdf):
    import fitz
    with open(pdf,'rb') as f:
        if hashlib.file_digest(f,'sha256').hexdigest() != SHA:
            raise ValueError('S-001 fingerprint mismatch')
    parts = {}
    with fitz.open(pdf) as doc:
        for page in sorted({v[0] for v in SITES.values()}):
            paths = [p for d in doc[page-1].get_drawings()
                     if d['type']=='f' and d['rect'].width < 500
                     for p in d['items'] if p[0] in ('l','c')]
            for name,(n,x,y) in SITES.items():
                if n == page:
                    parts[name] = isolate(paths,x,y)
    clouds = {k:points(v) for k,v in parts.items()}
    rows = []
    for a,b in PAIRS:
        widths = spans(parts[a])+spans(parts[b]) if a=='目所末' else ['']*4
        rows.append([a,b,str(SITES[a][0]),str(SITES[b][0]),str(len(parts[a])),
                     str(len(parts[b])),f'{distance(clouds[a],clouds[b]):.4f}',*widths])
    return rows


def check(rows):
    assert [tuple(r[:2]) for r in rows] == PAIRS
    assert all(len(r)==len(FIELDS) for r in rows)
    counts = {}
    for i,(a,b,p,q,m,n,d,*widths) in enumerate(rows):
        assert (int(p),int(q)) == (SITES[a][0],SITES[b][0])
        for key,val in ((a,m),(b,n)):
            assert counts.setdefault(key,int(val)) == int(val) > 0
        assert math.isfinite(float(d)) and float(d) >= 0
        if i:
            assert widths == ['']*4
        else:
            assert widths == ['10.30','8.20','8.40','10.20']
            assert m == n == '33'
    assert set(counts) == set(SITES)
    assert [counts[k] for k in ('冲','衡','破')] == [47,106,67]
    assert [counts[k] for k in ('其纹印','庶妻即','丙子','于当中')] == [36,51,29,24]
    assert {counts[k] for k in counts if k.startswith('爻')} == {28}
    d = [float(r[6]) for r in rows]
    assert max(d[1],d[4]) < min(d[2:4])
    assert d[5] < d[6]
    assert max(d[7:9]) < min(d[9:11])
    assert max(d[11:13]) < min(d[13:16])
    assert max(d[16:20]) <= .051  # observed range in this file, not a classifier
    assert d[0] > 1 and d[7] > .5
    assert max(d[20],d[22],d[23]) < d[21]
    assert max(d[24],d[25],d[27]) < d[26]
    assert counts['小露'] == counts['幼小'] == 25
    assert counts['不冲'] == counts['为不合法'] == 24


def chart(rows):
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="920" height="510" viewBox="0 0 920 510" role="img" aria-labelledby="title desc">',
           '<title id="title">末、未两横和印、即三处对读</title>',
           '<desc id="desc">上图横线表示所选直线段跨度。下图比较其纹印与三处参照字的采样点集距离。两图刻度不同。</desc>',
           '<rect width="920" height="510" fill="#fcfaf5"/>',
           '<g font-family="Noto Sans CJK SC,Microsoft YaHei,sans-serif" fill="#223942">',
           '<text x="42" y="49" font-size="26" font-weight="bold">同一排本里，怎样辨认两个疑字？</text>',
           '<text x="42" y="89" font-size="18">一　两横的直线段跨度（pt）</text>']
    for j,label in enumerate(('物306　目所末覩','物299　五代未有')):
        x = 45 + j*437
        out.append(f'<text x="{x}" y="130" font-size="18">{label}</text>')
        for k in range(2):
            v = rows[0][7+j*2+k]
            y = 164+38*k
            out.append(f'<text x="{x}" y="{y+5}" font-size="16">{"上下"[k]}横</text>')
            out.append(f'<path d="M{x+52} {y} h{float(v)*23:.2f}" stroke="#19756e" stroke-width="7"/>')
            out.append(f'<text x="{x+308}" y="{y+6}" font-size="17">{v}</text>')
    out += ['<path d="M42 235 H878" stroke="#c5ccca"/>',
            '<text x="42" y="273" font-size="18">二　以物306「其纹印」的「印」为参照，比较字形距离（pt）</text>']
    for j,label in enumerate(('物307　印堂','物306　庶妻即','物306　即为离异')):
        v = rows[j+1][6]
        y = 316+j*46
        color = '#19756e' if not j else '#9d5139'
        out.append(f'<text x="45" y="{y+6}" font-size="17">{label}</text>')
        out.append(f'<path d="M250 {y} h{float(v)*340:.2f}" stroke="{color}" stroke-width="12"/>')
        out.append(f'<text x="780" y="{y+6}" font-size="17">{v}</text>')
    out += ['<text x="42" y="471" font-size="16">S-001　按物理页定位。线段只表示测值。字形接近不能判定作者原意。</text>',
            '</g></svg>']
    return '\n'.join(out)+'\n'


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--pdf',type=Path)
    args = parser.parse_args()
    with BASE.with_suffix('.csv').open(encoding='utf-8',newline='') as f:
        header,*rows = csv.reader(f)
    assert header == FIELDS
    check(rows)
    assert BASE.with_suffix('.svg').read_text(encoding='utf-8') == chart(rows)
    if args.pdf:
        assert extract(args.pdf) == rows
    print('33 sites / 28 comparisons / diagram OK' + (' / PDF matched' if args.pdf else ' / public data only'))
