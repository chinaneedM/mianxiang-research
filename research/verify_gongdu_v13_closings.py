"""Verify quoted clause positions and word matches, with optional local witnesses."""
import csv
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent


def read(stem):
    with (HERE / f"GONGDU-V13-{stem}-R1.csv").open(encoding="utf-8") as stream:
        return list(csv.DictReader(stream))


def check(ok, key):
    if not ok:
        raise ValueError(key)


def compare(rows):
    check(len(rows) == 24, "9+15")
    left, right = rows[:9], rows[9:]
    for group,name in [(left,"第四则"), (right,"补遗一")]:
        for i,row in enumerate(group,1):
            site, matter = row["部位词"], row["事项词"]
            verb = {2:"间",6:"求"}.get(i,"问")
            phrase = site+"主"+matter if group is left else verb+matter+"在"+site
            check([row["篇段"], row["项"], row["原词组"]] == [name,str(i),phrase], phrase)
    def hits(col, strict=True):
        def match(a,b):
            return a == b if strict else bool(set(a) & set(b))
        return {(i,j) for i,a in enumerate(left,1) for j,b in enumerate(right,1)
                if match(a[col],b[col])}
    sites, matters = hits("部位词"), hits("事项词")
    check(sites == {(1,12),(3,8),(4,10)} and matters == {(4,10),(8,11)}, "exact")
    check(hits("部位词",False) & hits("事项词",False) == {(1,12),(4,10),(9,7)}, "loose")
    return ["。".join(r["原词组"] for r in group) for group in (left,right)]


def run(paths):
    one, two = compare(read("REGION-CLAUSES"))
    rows = read("CLOSINGS")
    labels = list("一二三四五六七八九十") + ["十一"]
    check([r["编号"] for r in rows] == labels, "十一则")
    endings = [r["结句"] for r in rows]
    check(endings[:2] == ["则到十分成绩矣"]*2, "一二")
    check(endings[2:] == [x+"自无错误也" for x in
          "判断 事实 标准 吉凶 准绳 寿夭 主因 认定 其惊损死生".split()], "三至十一")
    check([i for i,r in enumerate(rows,1) if "认定确实" in r["条件"] + r["中间句"]]
          == [3,4,5,6,8,9,11], "语序")
    print("2 + 9 endings. 9 × 15 phrase comparisons, 1 exact pair.")
    if not paths:
        return
    check(len(paths)==3, "S-194 7119–7178, S-559 81–99, S-194 7225–7232")
    a,b,c = ["".join(Path(x).read_text(encoding="utf-8-sig").split()) for x in paths]
    check(len(a) == len(b) == 1931 and len(c) == 265, "长度")
    diff = [(i,x,y) for i,(x,y) in enumerate(zip(a,b),1) if x != y]
    check(diff == [(i,"它","他") for i in [17,195,231]] +
          [(i,"绛","绦") for i in [293,362,400,436]], "异位")
    body, end = a.split("公笃曰上列十一则")
    parts = re.split(r"(?=(?<!十)(?:十一|[一二三四五六七八九十])．)",body)[1:]
    check(len(parts) == 11 and end.count("知之而") == 5 and "以上十一则" in end, "次序")
    for part,r in zip(parts,rows):
        tail = "。".join(x for x in (r["条件"],r["中间句"],r["结句"]) if x!="—")+"。"
        check(part.startswith(r["编号"]+"．"+r["首句"]+"。") and part.endswith(tail)
              and len(part)==int(r["全条字位含题序"]),r["编号"])
    opposite = parts[9].split("如格局")[1].split("之类是也")[0].split("。")
    check(len(opposite) == 6 and all(x.count("反")==1 for x in opposite),"反例句")
    check("如"+one+"之类是也" in parts[3] and "故古人有"+two+"之类是也" in c,"举例")
    print("1931 positions, 7 variants, 6 reversal phrases, 5 uses.")


if __name__ == "__main__":
    run(sys.argv[1:])
