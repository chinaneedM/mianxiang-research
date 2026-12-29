"""Recompute historical header sums and literal text overlap; no anatomical or outcome inference."""
import csv
import re
from collections import defaultdict
from pathlib import Path

BASE=Path(__file__).resolve().parent
def read(name):
    with (BASE/name).open(encoding="utf-8",newline="") as f:
        return list(csv.DictReader(f))

def compare(dots,names):
    counts=defaultdict(list)
    for d in dots:
        counts[d["reading"]].append(d["id"])
    return counts, {k: ids for k,ids in counts.items() if k in names}

def verify():
    heads=read("TAIQING-HORIZONTAL-HEADER-COUNTS-R1.csv")
    assert [r["行名"] for r in heads]==["天中","天庭","司空","中正","印堂","山根","年上","寿上","准头","人中","正口","承浆","地角"]
    assert [int(r["四库数字题头数"]) for r in heads]==[8,8,8,9,8,10,10,10,8,8,8,6,7]
    assert sum(int(r["四库数字题头数"]) for r in heads)==108
    assert sum(int(r["四库数字题头数"]) for r in heads)+13==121
    assert sum(r["秦校本物理页图像旁证"]!="未取" for r in heads)==5
    dots=read("GONGDU-177-LABELS-R1.csv")
    ages=read("GONGDU-AGE-INDEX-R1.csv")
    names={re.sub(r"^[123]组","",part) for row in ages if row["编录依据"]=="条列" for part in row["组与名"].split("／")}
    assert len(names)==56
    counts,match=compare(dots,names)
    assert (len(dots),len(counts),len(match),sum(map(len,match.values())))==(50,31,6,9)
    assert set(match)=={"印堂","人中","承浆","日角","辅角","法令"}
    table=read("GONGDU-COMPLEXION-AGE-LITERAL-NAMES-R1.csv")
    assert len(table)==31
    for r,(k,ids) in zip(table,counts.items()):
        assert r["图签原录字串"]==k and int(r["出现处数"])==len(ids) and r["图签编号"]=="+".join(ids)
        assert r["在明确流年条列中原字匹配"]==("是" if k in names else "否")
        assert r["范围"]=="字面比较非区域等价"
    assert {d["id"] for d in dots if d["id"].startswith("P01")}=={"P01L","P01R"}
    trimmed=[d for d in dots if not d["id"].startswith("P01")]
    c,m=compare(trimmed,names)
    assert (len(trimmed),len(c),len(m),sum(map(len,m.values())))==(48,30,5,7)
    hypothetical=[dict(d,reading="月角") if d["id"]=="P01L" else d for d in dots]
    c,m=compare(hypothetical,names)
    assert (len(hypothetical),len(c),len(m),sum(map(len,m.values())))==(50,32,7,9)
    return 121,len(match),sum(map(len,match.values()))
if __name__=="__main__":
    a,b,c=verify()
    print(f"PASS: header arithmetic {a}; {b} exact name strings, {c} label occurrences. No geometry or predictive inference.")
