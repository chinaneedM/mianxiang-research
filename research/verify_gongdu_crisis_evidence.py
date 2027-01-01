"""Evidence locations, not assessments of the named people. Optional line files per note."""
import csv
from collections import Counter
from pathlib import Path
import re
import sys
from xml.etree import ElementTree as ET

root = Path(__file__).resolve().parent
events = root/'GONGDU-V12-CRISIS-EVIDENCE-R1.csv'
fig = root.parent/'assets/research/gongdu-v12-crisis-evidence-r1.svg'
titles = ['睢水','濮阳','檀汉','遇虎']
letters = 'ABCDEFG'


def check(rows, labels):
    sizes = [3,4,4,3,1,2,1]
    assert [r['序'] for r in rows]==[ch+str(i+1) for ch,n in zip(letters,sizes) for i in range(n)]
    assert all(len(r)==11 and all(r.values()) for r in rows)
    data = {r['序']: r for r in rows}
    for ch,name in zip(letters,['刘邦','曹操','刘备','王守仁','严颜','谢安','王华']):
        assert {r['举例'] for r in rows if r['序'][0]==ch}=={name}
        assert labels[ch]==name
    assert [labels[k] for k in ['a','b','c','d']]==titles
    assert Counter(r['当场神色'] for r in rows[:14])=={'未述':11,'掩面':1,'非本场':2}
    assert [r['序'] for r in rows if r['当场神色'].startswith('明写')]==['E1','F1','G1']
    assert data['C1']['叙事位置']=='人物总述' and data['C1']['当场神色']=='非本场'
    assert data['C2']['材料']==data['C3']['材料']=='h3'
    assert [data['B'+str(i)]['行'] for i in (1,2,3)]==['282-284','285-286','287-288']
    assert data['D1']['检索乙']==data['D2']['检索乙']=='方熟睡呼始醒'
    assert data['D3']['检索甲']=='先生茫然不知'
    assert data['E1']['检索乙']=='顏色不變'
    assert (data['F2']['检索甲'],data['F2']['检索乙'])==('了無喜色','心喜甚')
    assert len(set(r['材料'] for r in rows))==14
    print('14 source passages for 4 examples; 4 comparison passages; 11 SVG labels')


def extract(folder,key,span):
    lo,*rest = map(int,span.split('-'))
    lines = {}
    for s in (folder/(key+'.txt')).read_text(encoding='utf8').splitlines():
        m = re.match(r'^L(\d+)(?:@P[\d-]+)?: *(.*)$',s)
        if m:
            n = int(m[1])
            assert n not in lines
            lines[n] = m[2]
    return re.sub(r'[^一-鿿]','',''.join(lines[i] for i in range(lo,(rest or [lo])[0]+1)))


def sources(folder, rows):
    for r in rows:
        t = extract(folder,r['材料'],r['行'])
        a,b = r['检索甲'],r['检索乙']
        assert a in t and b in t[t.index(a)+len(a):],r['序']
    # Do not interpret a figure's general description as part of the stream episode.
    h = extract(folder,'h3','140')
    assert h.index('世語') < h.index('檀溪水中') < h.index('孫盛曰') < h.index('非事實也')
    assert '喜怒不形於色' not in h
    assert '僧大驚曰' in extract(folder,'wrr','231')
    inscription=extract(folder,'fa2','863-864')
    order=['海日先生墓誌銘','楊一清撰','王守仁伯安','其父南京吏部尚書王公',
           '有傳伯安遇害者','鄉人竊視公晏然如常時','公姓王氏諱華']
    assert all(a in inscription and inscription.index(a)<inscription.index(b)
               for a,b in zip(order,order[1:]))
    year=extract(folder,'wp32full','433-440')
    sequence=['正德元年','二年丁夘','夏赴謫至錢塘','至閩界','野廟','虎遶廊','方熟睡',
              '題詩壁間','由武夷而歸','三年戊辰','春至龍場']
    pos=[year.index(x) for x in sequence]
    assert pos==sorted(pos)
    poem=extract(folder,'wpf','1239-1241')
    assert len(poem)==28 and poem in year and '虎' not in poem
    assert extract(folder,'wpf','1237')=='泛海'
    assert '虎遶廊' in extract(folder,'wfull','526-532')
    assert '由武夷而歸' in extract(folder,'wfull','548')
    assert '春至龍場' in extract(folder,'wfull','563')
    novel=extract(folder,'wrr','218-235')
    assert novel.index('七日之後') < novel.index('江西廣信府') < novel.index('一日夜') < novel.index('福建北界') < novel.index('群虎')
    miscellany=extract(folder,'pc2','267')
    segment=miscellany.split('一又云')[0]
    assert segment.index('漂凡七晝夜') < segment.index('伯安驚慌') < segment.index('福建界') < segment.index('廣信')
    assert '虎' not in segment
    for key,start,end,expected in [
        ('bb4','6426-6431','6450-6453',titles),
        ('b1','5','18',titles),
        ('b2','61','74',['睢水','濮陽','檀漢','遇虎']),
        ('bb3','2963-2969','2992-2996',['眼水','楼阳','檀溪','遇虎'])]:
        t = extract(folder,key,start)
        u = extract(folder,key,end)
        m = re.search('如[漢汉]高祖(..)之[敗败]曹孟德(..)之危[劉刘]先帝(..)之[險险]王守仁(..)之[災灾]',t)
        assert m and list(m.groups())==expected,key
        assert '如常態' in t or '如常态' in t
        assert '不變形色' in t or '不变形色' in t
        assert '臨危變色' in u or '临危变色' in u
    print('36 anchors; three itineraries, 28-character poem, father/son and four lists verified')


if __name__=='__main__':
    with events.open(encoding='utf8') as f:
        records = list(csv.DictReader(f))
    check(records,{e.get('id'):e.text for e in ET.parse(fig).iter() if e.get('id')})
    if sys.argv[1:]:
        sources(Path(sys.argv[1]),records)
