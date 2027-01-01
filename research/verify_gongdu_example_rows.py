"""卷八、十三的例词序列。--stdin 复验同次提取的分行材料，--write 仅重绘。"""
import argparse
import csv
import re
import sys
from pathlib import Path
from xml.etree import ElementTree as ET

R = Path(__file__).resolve().parent
DATA = R / 'GONGDU-V8-V13-RED-TERMS-R1.csv'
SVG = R.parent / 'assets/research/gongdu-v8-v13-example-rows-r1.svg'
BASE = 'S-194'
SHORT = 'S-187'
SOURCES = [BASE, 'S-524/559', 'Nangwol', SHORT, 'S-186']
STATES = '浮沉定'
KEYS = [(s, v, t) for s in SOURCES for v in ('8', '13')
        if (s, v) != ('S-186', '13') for t in STATES]
TRAD = str.maketrans('膩黃紅絳慘', '腻黄红绛惨')
# 字形归并只在查找列使用。
FIFTH = str.maketrans('绦降', '绛绛')


def read_rows():
    out = {}
    with DATA.open(encoding='utf-8') as f:
        for row in csv.DictReader(f):
            name = row['见证']
            s = ('S-524/559' if name.startswith('劝学') else
                 'Nangwol' if name.startswith('낭월') else name)
            for t,neg in zip(STATES, ('浮句近看','沉句远看',None)):
                terms = row[t].split('／')
                assert all(len(x)==2 and x[1]==t for x in terms)
                n = row[neg][1] if neg else '—'
                assert n == ('—' if not neg else '此' if s == SHORT else '比')
                key = (s,row['卷'],t)
                assert key not in out
                out[key] = ''.join(x[0] for x in terms), n
    # S-186 卷八第三章 42–44，未取其卷十三。
    for t,chars,n in zip(STATES,('青腻滑黄黯','红赤燥绛紫','白惨黑枯'),'比比—'):
        out['S-186','8',t] = chars,n
    assert list(out) == KEYS
    return out


def labels(rows, raw=None):
    with (R/'GONGDU-V8-V13-LABEL-CHECKS-R1.csv').open(encoding='utf-8') as f:
        _, *items = csv.reader(f)
    marks = {}
    for src,k,loc,a,b,c in items:
        key=src,k,loc
        assert key not in marks
        marks[key]=(a,b,c)
    assert len(marks)==34
    for s in SOURCES:
        part={k:val for (src,k,loc),val in marks.items() if s==src}
        fourth,fifth=part['八4'],part['八5']
        assert fourth==('亦' if s==SHORT else '赤','赤','—')
        assert fifth==('陈' if s==SHORT else fifth[1],rows[s,'8','沉'][0][3],'—')
        if s=='S-186':
            continue
        for t in STATES:
            assert rows[s,'13',t][0][-1]==fifth[1]
        gl=['红而淳光' if s==SHORT else '红而浮光','红色之深','红中代黑之猪肝色']
        for i in range(6):
            a,b,c=part['补'+str(i+1)]
            tr=str.maketrans('紅潤豬','红润猪')
            assert a.translate(tr)==['燥浮','红润','赤暗'][i%3]
            assert b.translate(tr)==(gl[i] if i<3 else '—')
            assert c==('未明言' if i<3 else '加')
    if raw:
        seen=set()
        for rec in raw:
            s,k,loc,txt=rec.rstrip().split('\t')
            key=s,k,loc
            assert key not in seen
            if k.startswith('八'):
                a=re.search('(.)色',txt)[1]
                b=re.search('是[為为](.)色',txt)[1]
                c='—'
            else:
                # 只读色名后紧接的「即」，不能选到第六条后段的「一时即为」。
                a,tail=re.search('中堂[。，,]有(..)色(.*)',txt).groups()
                m=re.match('[。，,]即([^。，,]*)也',tail)
                b=m[1] if m else '—'
                c='加' if re.match('[。，,]?而加血[缕縷]',tail) else '未明言'
            assert marks[key]==(a,b,c),key
            seen.add(key)
        assert seen==set(marks)
    return len(marks)


def parse(v,t,line):
    # 两种句法分别取出完整片段，不能只选可识别的色字跳过生字。
    line = re.sub(r'\s+', '', line)
    if v == '8':
        chunk, = re.findall('故有(.*?)其[它他]', line)
        names = re.split('[。，,]', chunk.rstrip('。，,'))
        assert all(len(x) == 4 and x[1:] == t+'之色' for x in names)
        chars = ''.join(x[0] for x in names)
    else:
        chunk, = re.findall('故有([^。，,；;]*'+t+')之各色', line)
        assert len(chunk) % 2 == 0 and set(chunk[1::2]) == {t}
        chars = chunk[::2]
    if t == '定':
        pattern = '[远遠]看有此色[。，,]近看有此色' if v == '8' else '[远遠]近看之[。，,]均有此色'
        assert re.search(pattern, line)
        return chars, '—'
    pattern = ('[远遠]看有此色[。，,]近看[无無](.)色' if t == '浮'
               else '[远遠]看[无無](.)色[。，,]近看有此色')
    neg, = re.findall(pattern, line)
    return chars, neg


def check_input(rows, records):
    seen = set()
    for line in records:
        s,v,t,txt = line.rstrip('\n').split('\t')
        k = s,v,t
        assert k not in seen and parse(v,t,txt) == rows[k], k
        seen.add(k)
    assert seen == set(rows)


def words(rows, src):
    return [c.translate(TRAD)+t for (s,v,t),(a,_) in rows.items() if s == src for c in a]


def count(seq):
    a = set(seq)
    b = {w.replace('枯定', '惨定') for w in a}
    c = {w.replace('躁', '燥') for w in b}
    return len(seq),len(a),len(b),len(c)


def verify(rows):
    ref = ['青腻滑黄黯', '红赤燥绛紫', '白惨黑枯'] + ['红紫赤躁绛'] * 3
    for s in SOURCES:
        a = [word for (src,v,t),(word,_) in rows.items() if src == s]
        if s == SHORT:
            assert a == ['青滑黄黯','红赤燥降','白惨黑枯','红紫赤躁降','红赤躁降','红紫赤躁降']
            assert count(words(rows,s)) == (26,23,22,21)
            continue
        assert [z.translate(TRAD).translate(FIFTH) for z in a] == ref[:len(a)]
        if s != 'S-186':
            assert count(words(rows,s)) == (29,25,24,23)
        assert ''.join(a).count({'S-524/559':'绦','Nangwol':'絳'}.get(s,'绛')) == (1 if s=='S-186' else 4)
    assert ''.join(x[0] for k,x in rows.items() if k[0]=='Nangwol') == '青膩滑黃黯紅赤燥絳紫白慘黑枯'+'紅紫赤躁絳'*3
    changes = []
    for (s,v,t),(a,_) in rows.items():
        if s != BASE:
            continue
        b = rows[SHORT,v,t][0].translate(FIFTH)
        if a != b:
            i, = [i for i in range(len(a)) if a[:i]+a[i+1:] == b]
            changes.append((v,t,i+1,a[i]+t))
    assert changes == [('8','浮',2,'腻浮'),('8','沉',5,'紫沉'),('13','沉',2,'紫沉')]
    # 不同的漏项位置可能产生完全相同的跨卷并集。
    full = words(rows, BASE)
    ids = [i for i,w in enumerate(full) if w=='紫沉']
    assert len(ids) == 2
    for i in ids:
        assert count(full[:i]+full[i+1:]) == (28,25,24,23)
    assert count([w for w in full if w!='紫沉']) == (27,24,23,22)
    assert set(full)-{w.translate(FIFTH) for w in words(rows,SHORT)} == {'紫沉','腻浮'}


def mutations(rows):
    bad = 0
    for k, (a,n) in rows.items():
        for z in [a[:i]+a[i+1:] for i in range(len(a))] + [a[1]+a[0]+a[2:],a+a[-1]]:
            try:
                verify({**rows,k:(z,n)})
            except (AssertionError, ValueError):
                bad += 1
            else:
                raise AssertionError((k,z))
    return bad


def draw(rows):
    ink, muted, teal, rust = '#172f3b','#496173','#096a64','#a83c1b'
    out=['<svg xmlns="http://www.w3.org/2000/svg" width="990" height="736" viewBox="0 0 990 736" role="img" aria-labelledby="title desc">',
         '<title id="title">卷八、卷十三例词逐位对读</title>',
         '<desc id="desc">S-187较第180、181、301页少腻浮、紫沉、紫沉。两个紫沉的位置分别为第五与第二。空框为校者对齐所加。</desc>',
         '<rect width="990" height="736" fill="#f5f7f6"/>',
         '<g font-family="Noto Sans CJK SC, sans-serif">']
    def text(x,y,s,size=18,color=ink,weight=400,align='start'):
        out.append(f'<text x="{x}" y="{y}" text-anchor="{align}" font-size="{size}" fill="{color}" font-weight="{weight}">{s}</text>')
    def box(x,y,w,h,fill,stroke='none'):
        out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="7" fill="{fill}" stroke="{stroke}"/>')
    text(38,42,'《公笃相法》    /    卷八、卷十三    /    例词校读',16,teal,600)
    text(38,91,'两处「紫沉」，一处在行末，一处在行中',32,ink,700)
    text(38,128,'上行为底本例词，下行为 S-187 可见录文。按底本顺序对齐，空框由校者添加。',18,muted)
    for i,(v,t,page) in enumerate([('8','浮',180),('8','沉',181),('13','沉',301)]):
        y=153+137*i
        box(32,y,926,125,'#ffffff')
        text(53,y+50,('卷八' if v=='8' else '卷十三')+' · '+t,20,ink,700)
        text(53,y+85,'物理页 '+str(page),16,muted)
        a=rows[BASE,v,t][0]
        b=rows[SHORT,v,t][0]
        text(201,y+43,'S-001',16,teal,700)
        text(201,y+95,'S-187',16,muted,700)
        for j,c in enumerate(a):
            x=283+108*j
            idx=b.translate(FIFTH).find(c)
            gap=idx<0
            box(x,y+13,99,44,'#ffe8da' if gap else '#e4f3f1')
            box(x,y+65,99,44,'#fffaf7' if gap else '#edf1f4',rust if gap else 'none')
            text(x+49,y+43,c+t,21,rust if gap else teal,600,'middle')
            text(x+49,y+95,'缺' if gap else b[idx]+t,19,rust if gap else ink,500,'middle')
            if gap:
                text(846,y+71,'缺第'+str(j+1)+'项',18,rust,600)
    box(32,574,926,104,ink)
    text(51,615,'逐处数，少 3 次',22,'white',700)
    text(323,615,'按词去重，少 2 种',22,'white',700)
    text(625,615,'若只少一处紫沉',22,'white',700)
    text(51,652,'腻浮一次，紫沉两次',17,'#d8e8e6')
    text(323,652,'腻浮、紫沉',17,'#d8e8e6')
    text(625,652,'两卷合起来仍能查到这个词',17,'#d8e8e6')
    text(38,712,'图中只列有缺项的三行。绛、降按对应位置排在同列，仍保留原字。缺项只指所核录文。',16,muted)
    return '\n'.join(out+['</g>','</svg>',''])


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--write',action='store_true')
    p.add_argument('--stdin',action='store_true')
    p.add_argument('--labels',type=Path,help='34条题释定位原行 TSV')
    opts=p.parse_args()
    rows=read_rows()
    verify(rows)
    if opts.labels:
        with opts.labels.open(encoding='utf-8') as raw:
            print(labels(rows,raw),'label segments matched')
    else:
        labels(rows)
    if opts.stdin:
        check_input(rows,sys.stdin)
        print('27 source segments matched')
    fig=draw(rows)
    ET.fromstring(fig)
    if opts.write:
        SVG.write_text(fig, encoding='utf-8')
    assert SVG.read_text(encoding='utf-8')==fig
    print('27 rows, 3 gaps / 2 distinct terms, SVG OK, mutations rejected:',mutations(rows))


if __name__=='__main__':
    main()
