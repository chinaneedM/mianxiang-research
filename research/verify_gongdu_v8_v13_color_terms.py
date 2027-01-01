"""Compare seasonal colour terms across volumes 8 and 13. No person-level input."""
import argparse
import csv
import re
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parent
SVG = ROOT.parent/"assets/research/gongdu-v8-v13-color-terms-r1.svg"
SRC = ROOT/"GONGDU-FIVE-ELEMENT-SEASONAL-CLAUSES-R1.csv"
FORMS = "木火金水土"
SEASONS = "春夏秋冬土"
LABELS = "青润 红躁 白莹 黑润 黄明 白惨 黑枯 红赤 黄黯 青腻".split()


def matrix(records):
    assert len(records)==125
    d={}
    for r in records:
        heading=r["色题原字"]
        token=re.sub(r"^.形[得以]|(?:之?色|气为本质)$","",heading)
        family=next(x for x in "青红白黑黄" if x in token)
        season=r["时令原字"][0].replace("三","土")
        key=heading[0],season,family
        assert key not in d
        d[key]=(token,r["分释时"].removeprefix("又")[0])
    result=[]
    for n,label in enumerate(LABELS):
        season=SEASONS[n%5]
        row=[d[form,season,label[0]] for form in FORMS]
        result.append(row)
    return result


def verify(m):
    same=[sum(v==term for v,_ in row) for row,term in zip(m,LABELS)]
    assert same==[0,0,5,2,1,0,0,0,1,4]
    for n,row in enumerate(m):
        for term,mark in row:
            if term==LABELS[n]:
                assert mark==("相" if n<5 else "囚")
    # Independently enable three proposed search expansions, never overwriting originals.
    for mask in range(8):
        total=0
        for n,row in enumerate(m):
            for word,_ in row:
                pair=(LABELS[n],word)
                total+=bool(word==LABELS[n] or
                    (mask&1 and pair==("红躁","红燥")) or
                    (mask&2 and pair==("黄黯","黄暗")) or
                    (mask&4 and pair==("青润","青润浮腻")))
        assert total==13+3*(mask&1)+int(bool(mask&2))+int(bool(mask&4))
    # A looser comparison by element alone preserves the four recorded exceptions.
    rare=[(n,FORMS[j],word,mark) for n,row in enumerate(m)
          for j,(word,mark) in enumerate(row) if mark!=("相" if n<5 else "囚")]
    assert rare==[(5,"木","白莹","废"),(5,"火","白莹","废")]


def render(m):
    out=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 980 840" width="980" height="840" role="img" aria-labelledby="title desc">',
         '<title id="title">卷八与卷十三的时令色词</title>',
         '<desc id="desc">十个色词分别对照五形同一时令的色题。五十格中十三格同词，另有两处春白异读。</desc>']
    def box(x,y,w,h,fill):
        out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="5" fill="{fill}"/>')
    def txt(x,y,s,size=18,fill="#1c3242",weight=400,anchor="middle"):
        out.append(f'<text x="{x}" y="{y}" fill="{fill}" font-family="Noto Sans CJK SC, Microsoft YaHei, sans-serif" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}">{s}</text>')
    box(0,0,980,840,"#fcfaf5")
    txt(38,43,"公笃相法    /    卷八 × 卷十三",16,"#306560",600,"start")
    txt(38,90,"同一时令下，哪些色词能逐字对上？",31,"#172e40",700,"start")
    txt(38,127,"每行先按五行找到五个候选，再比色词。深色格为同词，右栏统计每行的同词数。",18,"#415867",400,"start")
    txt(110,177,"卷八 · 时令与色词",16)
    for j,ch in enumerate(FORMS):
        txt(282+j*126,177,ch+"形",18,"#172e40",700)
    txt(904,177,"同词",16)
    for n,(row,label) in enumerate(zip(m,LABELS)):
        y=195+47*n+(45 if n>=5 else 0)
        txt(52,y+28,SEASONS[n%5],18,"#495b68")
        txt(116,y+28,label,20,"#172e40",700)
        for j,(word,mark) in enumerate(row):
            x=282+j*126
            eq=word==label
            rare=mark!=("相" if n<5 else "囚")
            box(x-60,y,120,42,"#16625e" if eq else "#f7e2c8" if rare else "#e8edf0")
            txt(x,y+28,word+(" *" if rare else ""),19,"#ffffff" if eq else "#81441a" if rare else "#314854",600 if eq else 400)
        txt(904,y+28,str(sum(word==label for word,_ in row))+" / 5",17,"#28534f",600)
    txt(38,454,"上五行据第六条「不忌」     /     下五行据第七条「忌」",16,"#53636b",400,"start")
    txt(38,752,"共 13 / 50 格同词。星号两格的时令分释为「废」，同排其余三格为「囚」。",18,"#193c46",600,"start")
    txt(38,789,"卷十三各格保留色题修饰字。土指三六九全月。此表只比较原书用词，未给人体颜色定标准。",16,"#415867",400,"start")
    txt(38,818,"据卷八物191及卷十三物326–338。详见研究札记516。",15,"#53636b",400,"start")
    out.append("</svg>")
    return "\n".join(out)+"\n"


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    with SRC.open(encoding="utf-8",newline="") as f:
        data=matrix(list(csv.DictReader(f)))
    verify(data)
    figure=render(data)
    ET.fromstring(figure)
    if parser.parse_args().write:
        SVG.write_text(figure,encoding="utf-8")
    assert SVG.read_text(encoding="utf-8")==figure
    print("PASS 50 comparisons, 13 exact matches, 8 search settings, 2 spring exceptions")
