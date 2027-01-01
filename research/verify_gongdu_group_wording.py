"""核卷十三八段条件与评语摘词。图色只标逐字复现，不代表结果强度。"""
import argparse
import csv
from itertools import groupby
from pathlib import Path
from xml.etree.ElementTree import fromstring

HERE = Path(__file__).resolve().parent
SVG = HERE.parent / 'assets/research/gongdu-v13-group-wording-r1.svg'


def read(name):
    with (HERE / f'GONGDU-{name}-R1.csv').open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def table(rows):
    era = read('ERA-GROUP-CLAUSES')
    assert len(era) == 9 and era[-1]['段'] == '地支'
    assert [r['段'] for r in rows] == [r['段'] for r in era[:-1] for _ in range(3)]
    result = {}
    for name, group in groupby(rows, key=lambda r: r['段']):
        triplet = list(group)
        assert [r['组'] for r in triplet] == list('123')
        for side in ('好','不好'):
            terms = [r[side+'条件'] for r in triplet]
            phrases = [r[side+'评语摘词'] for r in triplet]
            assert len(set(phrases)) == 3
            result[name, side] = (terms, phrases)
    assert [len(set(t)) for t, p in result.values()] == [
        3,3, 3,3, 3,2, 1,2, 2,2, 3,3, 1,1, 1,1]
    assert result['两目','好'][1] == result['归来','好'][1]
    assert result['两目','不好'][0] == ['浊淡不足','浊浮不足','浊淡不足']
    assert result['承浆','好'][0] == result['归来','好'][0] == ['丰隆宽突']*3
    assert all(a != b for a,b in zip(result['承浆','好'][1],result['归来','好'][1]))
    return result


def verify_sources(rows, pdf, web):
    lines = {}
    for item in Path(pdf).read_text(encoding='utf-8-sig').splitlines():
        n, text = item.split(maxsplit=1)
        assert int(n) not in lines
        lines[int(n)] = ''.join(text.split())
    assert list(lines) == list(range(6990,7051))
    a = ''.join(lines.values())
    b = ''.join(Path(web).read_text(encoding='utf-8-sig').split())
    assert len(a) == len(b) == 2059
    assert [(i,x,y) for i,(x,y) in enumerate(zip(a,b),1) if x!=y] == [
        (451,'冢','塚'),(1317,'复','覆')]
    for row in rows:
        nums = list(map(int, row['S194行'].split('–')))
        excerpt = ''.join(lines[k] for k in range(nums[0], nums[-1]+1))
        start = excerpt.index('第'+ '一二三'[int(row['组'])-1]+'组')
        part = excerpt[start:]
        for side in (('不好','好') if row['段'] in ('两耳','南岳','两眉') else ('好','不好')):
            for field in ('条件','评语摘词'):
                word = row[side+field]
                part = part[part.index(word)+len(word):]


def draw(data):
    ink,soft,teal = '#193844','#546870','#10645e'
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="1190" height="1250" viewBox="0 0 1190 1250" role="img" aria-labelledby="t d">',
           '<title id="t">部位轻重法八段三组用词对照</title>',
           '<desc id="d">每横行是一段中的一种评价方向。三组条件完全相同的五行是两目好、承浆好坏两行、归来好坏两行。另有四行只两组条件相同。</desc>',
           '<g font-family="Noto Sans CJK SC, Microsoft YaHei, sans-serif">']
    def box(x,y,w,h,c,rad=0):
        out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rad}" fill="{c}"/>')
    def label(x,y,t,size=19,c=ink,b=400,anchor='start'):
        out.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{c}" font-weight="{b}" text-anchor="{anchor}">{t}</text>')
    box(0,0,1190,1250,'#f9f8f3')
    label(46,46,'公笃相法    /    卷十三    •    部位轻重法要诀',18,teal,600)
    label(46,98,'同一句形容，三组怎样接着写？',35,ink,700)
    label(46,139,'每格左列为形容词，右列为评语摘词。只比较同一横行的形容词，底色不表示吉凶。',19,soft)
    for k,(color,key) in enumerate([('#bfe4da','三组同词 · 5 行'),('#f5d9ac','两组同词 · 4 行'),('#e8edef','三组各异 · 7 行')]):
        box(47+k*274,167,23,18,color,4)
        label(82+k*274,183,key,17,ink,500)
    box(39,210,1112,47,ink,5)
    label(60,241,'原段',18,'white',600)
    label(132,241,'分栏',18,'white',600)
    for j in range(3):
        label(350+j*317,241,'第'+'一二三'[j]+'组',19,'white',600,'middle')
    for i, ((name,side),(terms,phrases)) in enumerate(data.items()):
        y=261+i*54
        if i%2==0:
            box(39,y,1112,107,'#ffffff' if i%4==0 else '#eff3f2')
            label(58,y+61,name,21,ink,600)
        label(151,y+34,side,17,soft,500,'middle')
        for j,(term,phrase) in enumerate(zip(terms,phrases)):
            x=197+j*317
            color=['','#e8edef','#f5d9ac','#bfe4da'][terms.count(term)]
            box(x,y+8,114,38,color,6)
            label(x+57,y+34,term,19,ink,500,'middle')
            label(x+128,y+34,phrase,19)
    box(39,1135,1112,2,'#cad6d5')
    label(47,1176,'承浆与归来都用“丰隆宽突”，同组的三处评语却各有不同。',21,teal,600)
    label(47,1216,'物理页 295–298。“好、不好”沿用耳段概括语。第九段地支仅援引前法，未逐组写这两栏。',17,soft)
    svg = '\n'.join(out+['</g>','</svg>'])+'\n'
    fromstring(svg)
    return svg


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true')
    parser.add_argument('--texts', nargs=2, metavar=('S194','S559'))
    args = parser.parse_args()
    rows = read('V13-GROUP-WORDING')
    data = table(rows)
    if args.texts:
        verify_sources(rows, *args.texts)
        print('九段2059字位及48组摘词次序核合。')
    svg = draw(data)
    if args.write:
        SVG.write_text(svg, encoding='utf-8')
    assert SVG.read_text(encoding='utf-8') == svg
    print('八段各六条。16行中5行三组同词，4行两组同词，7行各异。')
