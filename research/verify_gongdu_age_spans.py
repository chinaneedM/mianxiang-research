"""复核卷一段长、卷十二条序及逐岁索引，按需重绘。只处理书中名义岁次。"""
import csv
import sys
from collections import Counter
from itertools import groupby
from pathlib import Path
from xml.etree.ElementTree import fromstring

ROOT = Path(__file__).resolve().parent
FIG = ROOT.parent / 'assets/research/gongdu-v12-age-spans-r1.svg'


def read(key):
    with (ROOT / f'GONGDU-{key}-R1.csv').open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def ranges(rows, key):
    for label, run in groupby(rows, key=lambda r: r[key]):
        span = list(run)
        yield int(span[0]['索引起']), int(span[-1]['索引止']), label


def audit(rows, index):
    ancient = list(ranges(rows, '卷一拟读'))
    numbered = list(ranges(rows, '卷十二条'))
    assert [x for _, _, x in ancient] == '耳 额 眉 目 鼻 人中 水星 四围地支'.split()
    assert [b-a+1 for a,b,_ in ancient] == [14,16,4,6,10,10,15,24]
    assert [x for _, _, x in numbered] == list('一二三四五六七八九')
    assert [b-a+1 for a,b,_ in numbered] == [14,7,9,4,6,10,10,15,24]
    assert len(index) == 99 and len(rows) == 17
    expected = {i for i in (3,4,10,11,22,25,28,33,36,38,41,48,51,58,64,71,
                            76,77,82,83,88,89,94,95)}
    seen, flags = [], {}
    for r in rows:
        lo, hi = int(r['索引起']), int(r['索引止'])
        marked = {int(t) for t in r['明系正受岁'].split()}
        assert lo <= hi and marked == expected.intersection(range(lo, hi+1))
        assert int(r['卷一段长']) == next(b-a+1 for a,b,s in ancient if s == r['卷一拟读'])
        for age in range(lo, hi+1):
            seen.append(age)
            source = index[age-1]
            assert int(source['岁次']) == age and r['物页'] == source['卷十二页']
            assert r['统率名'] == source['本段统率名']
            flags[age] = '列岁' if age in marked else '段内' if marked else '仅列名'
            assert flags[age] == source['统率岁说明']
    assert seen == list(range(1,100))
    assert Counter(flags.values()) == {'列岁':24, '仅列名':7, '段内':68}
    assert rows[13]['附带摘语'] == '法令右虎耳水星'
    assert rows[-1]['附带摘语'] == '丑寅辰已末申戌亥'
    return ancient, numbered, flags


def render(rows, index):
    ancient, numbered, flags = audit(rows, index)
    leads = list(ranges(rows, '统率名'))
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="1250" height="868" viewBox="0 0 1250 868" role="img" aria-labelledby="title desc">',
           '<title id="title">同一至九十九岁，三层分段</title>',
           '<desc id="desc">按卷一八段、卷十二九条和编者十七段统率索引对齐。十五至二十一岁的统率名没有在本段明系单岁。数字只标书中岁次。</desc>',
           '<rect width="1250" height="868" fill="#fbf8f0"/>',
           '<g font-family="Noto Sans CJK SC,Microsoft YaHei,sans-serif">']
    ink, rust, teal = '#173940', '#9d482c', '#175856'
    def txt(x,y,label,size=16,col=ink,bold=400,anchor='start'):
        out.append(f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" font-weight="{bold}" fill="{col}">{label}</text>')
    def bar(x,y,w,h,color):
        out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{color}" rx="3"/>')
    txt(40,44,'《公笃相法》   /   卷一与卷十二',17,rust,600)
    txt(40,93,'九十九岁怎样分成八段、九条和十七段',33,ink,700)
    txt(1209,92,'从上往下读，同一列是同一岁',18,teal,400,'end')
    palette = {'列岁':(teal,'white'), '仅列名':('#f5d5ac','#703312'), '段内':('#e7e8e3',ink)}
    for x, key, label in [(40,'列岁','24 个岁次明系统率'),(310,'仅列名','7 个岁次所在两段只列统率名'),(710,'段内','68 个岁次为其余段内位置')]:
        bar(x,122,24,21,palette[key][0])
        txt(x+34,139,label,17)
    for k,(lo,hi) in enumerate([(1,30),(31,60),(61,75),(76,99)]):
        y = 170 + k*148
        for j,(title, layer, colors) in enumerate([
            ('卷一拟读',ancient,('#d5e4dc','#e4ece5')),
            ('卷十二条次',numbered,('#e8ddcb','#f2eada')),
            ('统率索引',leads,('#ccdfdf','#dfeded'))]):
            top = y + j*31
            txt(40,top+20,title,16,ink,500)
            for n,(a,b,name) in enumerate(layer):
                if b < lo or a > hi:
                    continue
                assert lo <= a <= b <= hi
                x, w = 142+(a-lo)*35, (b-a+1)*35-2
                bar(x,top,w,29,colors[n%2])
                label = f'{name} · {b-a+1}年' if j==0 else ('第'+name+'条' if j==1 else name)
                txt(x+w/2,top+21,label,16,ink,500,'middle')
        txt(40,y+116,'岁次',16,ink,500)
        for age in range(lo,hi+1):
            x = 142+(age-lo)*35
            bg,fg = palette[flags[age]]
            bar(x,y+93,33,31,bg)
            txt(x+16.5,y+115,age,16,fg,600,'middle')
    txt(40,783,'卷一“水星十五年”按段长与卷十二北岳段对齐。卷十二单指水星时写六十岁，切勿据同名跨段移位。',17,rust,500)
    txt(40,820,'卷十二第九条合列四正，未把四正各自分管的起止年写出。这里合为一段。',16)
    txt(40,850,'据底本物理页 7、288–291。图示为文献索引，未作顺逆与定根加推。',15,'#4c6367')
    out.extend(['</g>','</svg>'])
    result = '\n'.join(out)+'\n'
    fromstring(result)
    return result


if __name__ == '__main__':
    data = render(read('V12-AGE-SPANS'), read('AGE-INDEX'))
    if sys.argv[1:] == ['--write']:
        FIG.write_text(data, encoding='utf-8')
    assert FIG.read_text(encoding='utf-8') == data
    print('物7八段、物289–291九条、17个统率区间与99个逐岁条目相合。')
