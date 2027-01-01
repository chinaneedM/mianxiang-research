"""卷一物6下半部双侧字签。仅重绘字签中心，不复原面部。"""
import csv
import sys
from pathlib import Path
from xml.etree.ElementTree import fromstring

ROOT = Path(__file__).resolve().parent
FIG = ROOT.parent / 'assets/research/gongdu-06-lower-labels-r1.svg'


def read(key):
    with (ROOT / f'GONGDU-{key}.csv').open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def check(rows):
    named = {int(r['岁次']): r['组与名'].split('组')[-1] for r in read('AGE-INDEX-R1')}
    assert named[46] == '左颧' and named[47] == '右颧'
    pairs = (46, 52, 54, 56, 58, 62, 66, 68)
    assert sorted(int(r['岁次']) for r in rows) == [a+i for a in pairs for i in (0, 1)]
    pos = {}
    for row in rows:
        age, side, name = int(row['岁次']), row['纸面侧'], row['检索简名']
        assert name == (named[age][1:] if age in (46, 47) else named[age])
        x,y,X,Y,b,c,B,C = (int(row[k+d]) for k in ('黑字','蓝字') for d in '左上右下')
        assert 0 <= x < X == b < B <= 724 and 0 <= min(y,c) < max(Y,C) <= 841
        assert y < Y and c < C and min(Y,C)-max(y,c) >= 28
        assert side == ('右' if age in pairs else '左')
        assert (side == '右' and x > 362) or (side == '左' and B < 362)
        pos[age] = ((x+X)/2, (y+Y)/2, name)
    for a in pairs:
        assert abs(pos[a][1]-pos[a+1][1]) < 4
    for i in (0, 1):
        assert pos[58+i][1] < pos[68+i][1] < pos[66+i][1]
    # 额部奇偶与左右不恒定，禁止推出全图偶数在右。
    upper = {int(r['age']): r['viewer_side'] for r in read('06-AGE-LABEL-WINDOWS')}
    assert upper[20] == upper[23] == upper[29] == '右'
    return pos


def render(rows):
    pos = check(rows)
    ink,green,rust,gray = '#193743','#116860','#99492b','#516673'
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="820" viewBox="0 0 1200 820" role="img" aria-labelledby="t d">',
           '<title id="t">卷一物6下半部八对字签</title>',
           '<desc id="d">纸面左侧为四十七岁右颧、五十九虎耳、六十九归来、六十七金缕等。纸面右侧为四十六岁左颧、五十八虎耳、六十八归来、六十六金缕等。</desc>',
           '<rect width="1200" height="820" fill="#f8f6ef"/>',
           '<g font-family="Noto Sans CJK SC, Microsoft YaHei, sans-serif">']
    def text(x,y,label,size,color=ink,weight=400,anchor='start'):
        out.append(f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}">{label}</text>')
    text(48,47,'公笃相法   /   卷一流年部位图      •      物理页 6',18,green,600)
    text(48,101,'从左右颧核对虎耳与归来',36,ink,700)
    text(48,143,'横向按读者所见分左右。下列岁次抄自蓝字，名称取检索简名。',20,gray)
    out.append('<path d="M48 167H1152 M48 712H1152 M600 184V691" fill="none" stroke="#c5d2d2" stroke-width="2"/>')
    text(312,205,'纸面左侧   /   卷十三称四十七为右颧',20,rust,600,'middle')
    text(888,205,'纸面右侧   /   卷十三称四十六为左颧',20,green,600,'middle')
    points = {a:(round(600+2.25*(x-354),2),round(253+1.85*(y-442),2)) for a,(x,y,_) in pos.items()}
    for i in (0,1):
        seq = ' '.join(f'{points[a+i][0]},{points[a+i][1]}' for a in (58,68,66))
        out.append(f'<polyline points="{seq}" stroke="#92a7a9" stroke-width="3" fill="none"/>')
    for a,(x,y) in points.items():
        assert all(abs(x-u)>116 or abs(y-v)>44 for b,(u,v) in points.items() if a!=b)
        color = green if x>600 else rust
        focus = a in (46,47,58,59,68,69,66,67)
        bg,fg = (color,'white') if focus else ('white',ink)
        out.append(f'<rect x="{x-58}" y="{y-22}" width="116" height="44" rx="9" stroke="{color}" fill="{bg}"/>')
        text(x,y+7,f'{pos[a][2]}  {a}',20,fg,600,'middle')
    text(48,754,'物 10 记归来在虎耳与金缕之间。两侧字签都按这个先后自上而下排列。',20,ink,600)
    text(48,791,'图中只保留黑字窗口中心的相对位置，横纵缩放比例不同。连线辅助查字，不能据以定位人体。',17,gray)
    result = '\n'.join(out+['</g>','</svg>'])+'\n'
    fromstring(result)
    return result


if __name__ == '__main__':
    svg = render(read('06-LOWER-LABELS-R1'))
    if sys.argv[1:] == ['--write']:
        FIG.write_text(svg, encoding='utf-8')
    assert FIG.read_text(encoding='utf-8') == svg
    print('物6下半部16签通过窗口、逐岁名目、方位和图件一致性核验。')
