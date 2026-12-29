"""Check S-001 clause order and render a concordance. No subject-level inputs."""
from collections import Counter
import csv
from itertools import combinations, permutations
from pathlib import Path
import sys

BASE = Path(__file__).resolve().parent
INDEX = BASE / "GONGDU-FOUR-FACTOR-PAIR-PASSAGES-R1.csv"
SVG = BASE.parent / "assets/research/gongdu-four-factor-pairs-r1.svg"
NAMES = dict(zip("形神色声", ("形质", "精神", "气色", "声音")))
PAIRS = list(combinations(NAMES, 2))


def require(ok, clue):
    if not ok:
        raise ValueError(clue)


def clauses():
    with INDEX.open(encoding="utf-8", newline="") as f:
        rows = list(csv.reader(f))
    require(rows.pop(0) == "记录 物理页 篇内定位 句式 第一组原序 第二组原序 合值 说明".split(), "header")
    require(len(rows) == 31 and all(len(z) == 8 and z[-1] for z in rows), "shape")
    directed = list(permutations(NAMES, 2))
    pages = ["201"] * 8 + ["201–202"] + ["202"] * 8 + ["202–203"]
    positive = "".join(NAMES)
    originals = directed + list(zip("形神 形色 形声 神色 神声 色声".split(),
                                   "声色 声神 色神 形声 形色 形神".split()))
    for i, (a, b) in enumerate(originals, 1):
        key = f"V9-{i:02}"
        require(rows[i-1][:-1] == [key, pages[i-1], str(i), "有余与不足", a, b, ""], key)
        if i > 12:
            require(Counter(a+b) == Counter(positive), key + " partition")
    for i, (a, b) in enumerate(zip(("形神", "形声", "神声"), ("声", "情神", "形"))):
        key = f"V10-A{i+1}"
        require(rows[18+i][:-1] == [key, "217", "举例"+"一二三"[i], "合度与不足", a, b, ""], key)
    for i, a in enumerate("形色 声神 神色 神形 声形".split()):
        key = f"V10-B{i+1}"
        page = ["217", "217–218", "218", "218", "218"][i]
        lead = ["又如", "或一", "或二", "或三", "或四"][i]
        require(rows[21+i][:-1] == [key, page, lead, "得二列举", a, "", ""], key)
    with (BASE / "GONGDU-METHOD3-CLAUSE-AUDIT-R1.csv").open(encoding="utf-8") as f:
        reference = {r["entry"]: r for r in csv.DictReader(f)}
    pos = 26
    for num, han, group, amount in [(7, "七", ["神色", "色声"], "25"),
                                    (8, "八", ["神色", "色声", "声神"], "20")]:
        record = reference[f"M3-{num:02}"]
        require(record["配对数_择一"] == str(len(group)) and
                record["明列分量_按文序"].split("+")[-1] == amount, str(num))
        for k, pair in enumerate(group):
            key = f"V12-{num}" + "abc"[k]
            require(rows[pos][:-1] == [key, "285", "第三法第"+han, "配对合值", pair, "", amount], key)
            pos += 1
    return rows


def matrix(rows):
    def groups(first, last):
        return {frozenset(z[4]): z for z in rows[first:last]}
    v9, a, b, seven, eight = [groups(i,j) for i,j in [(12,18),(18,21),(21,26),(26,28),(28,31)]]
    require(set(v9) - set(b) == {frozenset("色声")}, "missing pair")
    require(set(a) <= set(b), "additional examples")
    result = []
    for pair in PAIRS:
        key = frozenset(pair)
        result.append((" ＋ ".join(NAMES[k] for k in pair), "第 "+v9[key][2]+" 条",
                       a[key][2] if key in a else "—", b[key][2] if key in b else "未列",
                       seven[key][6]+" 分" if key in seven else "—",
                       eight[key][6]+" 分" if key in eight else "—"))
    return result


def render(data):
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="664" viewBox="0 0 1080 664" role="img" aria-labelledby="ttl desc">',
           '<title id="ttl">四项取二的六种配对与三卷原文</title>',
           '<desc id="desc">卷九六条俱全。卷十得二段列举五种，缺气色与声音。卷十二第三法第七八条各有该配对。</desc>',
           '<rect width="1080" height="664" fill="#faf9f5"/>',
           '<g font-family="Noto Sans CJK SC, Microsoft YaHei, sans-serif" fill="#192f37">']
    def txt(x,y,label,size=20,weight=400,tone="#192f37",align="middle"):
        out.append(f'<text x="{x}" y="{y}" text-anchor="{align}" font-size="{size}" font-weight="{weight}" fill="{tone}">{label}</text>')
    txt(40,44,"公笃相法   /   跨卷对读                                     S-001     ·     201–203、217–218、285",16,500,"#37635d","start")
    txt(40,99,"四项取二，卷十「得二」这段少列了哪一对？",36,700,"#18353d","start")
    xs = [155,340,495,650,806,957]
    out.append('<rect x="40" y="130" width="1000" height="82" fill="#193f48"/>')
    for x, h, sub in zip(xs, ["核对对象","卷九","卷十","卷十","卷十二","卷十二"],
                        ["两项名称","两项有余","附条件举例","得二列举","第三法 · 七","第三法 · 八"]):
        txt(x,161,h,16,400,"#bddbd9")
        txt(x,192,sub,20,600,"white")
    for i, row in enumerate(data):
        y = 212 + 54*i
        color = "#f6e6d0" if i == 5 else ("#ebf2ef" if i % 2 else "#ffffff")
        out.append(f'<rect x="40" y="{y}" width="1000" height="54" fill="{color}"/>')
        for j, (x, cell) in enumerate(zip(xs,row)):
            ink = "#98401f" if i == 5 else ("#839797" if cell=="—" else "#193f48")
            txt(x, y+35, cell, 20, 600 if i==5 or j==0 else 400, ink)
    txt(40,578,"「又如」领起卷十的五组，后接四个「或」。横线只表示此处没有明列该组合。",19,500,"#193f48","start")
    txt(40,614,"卷十二各条内的配对择一。分数是两项合值，不能分配给个人，也不能补写到卷十。",18,400,"#43626a","start")
    return "\n".join(out+["</g>", "</svg>",""])


def verify(refresh=False):
    output = render(matrix(clauses()))
    if refresh:
        SVG.write_text(output, encoding="utf-8")
    else:
        require(SVG.read_text(encoding="utf-8") == output, "stale concordance")
    print("31 passages verified: 12 directional, 6 complementary, 3 qualified, 5 listed, 2+3 alternatives")


if __name__ == "__main__":
    require(sys.argv[1:] in ([], ["--render"]), "use --render to refresh")
    verify(refresh=bool(sys.argv[1:]))
