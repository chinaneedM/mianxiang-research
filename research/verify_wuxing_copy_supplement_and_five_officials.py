"""Check historical name lists and archival locator labels, not anatomical equivalence."""
import csv
from pathlib import Path
from collections import defaultdict
BASE=Path(__file__).resolve().parent
def read(p):
    with (BASE/p).open(encoding="utf-8",newline="") as f:
        return list(csv.DictReader(f))
def verify():
    a=read("WUXING-DAYI-COPY-LOCATOR-SUPPLEMENT-R1.csv")
    assert [r["编号"] for r in a]==["J01","J02","J03","J04"]
    assert all(r["证据层"]=="书目元数据非刊记复验" for r in a[:3])
    assert a[3]["证据层"]=="卷五及刊记原图"
    assert a[3]["来源"]=="S-535" and "121刊记" in a[3]["定位"]
    assert "特2-1452" in a[0]["馆藏标识"]
    assert "6402838152" in a[1]["馆藏标识"] and "6402838160" in a[1]["馆藏标识"]
    assert "120页" in a[2]["定位"] and "122页" in a[3]["定位"]
    b=read("GONGDU-FIVE-OFFICIAL-HISTORICAL-LISTS-R1.csv")
    assert len(b)==15
    db=defaultdict(list)
    for r in b:
        db[r["编号"][0]].append(r)
        assert r["有限比较键"]==("口相关" if r["原录名物"] in ("口","口唇") else r["原录名物"])
    expected={"M":["鼻","目","口唇","舌","耳"],"C":["口","鼻","耳","目","人中"],"G":["眉","目","鼻","口","耳"]}
    assert set(db)==set(expected)
    for k,ns in expected.items():
        assert [r["原录名物"] for r in db[k]]==ns
        assert [int(r["录入序"]) for r in db[k]]==list(range(1,6))
    names={k:set(ns) for k,ns in expected.items()}
    keys={k:{r["有限比较键"] for r in v} for k,v in db.items()}
    assert len(names["C"]&names["G"])==4
    assert len(names["M"]&names["C"])==len(names["M"]&names["G"])==3
    assert keys["M"]&keys["C"]==keys["M"]&keys["G"]==keys["C"]&keys["G"]=={"口相关","鼻","耳","目"}
    ledger=(BASE.parent/"sources"/"SOURCE-REGISTER.md").read_text(encoding="utf-8")
    assert all(f'## {r["来源"]}｜' in ledger for r in a+b)
    return len(a),len(b)
if __name__=="__main__":
    a,b=verify()
    print(f"PASS: {a} supplementary locators, {b} historical name records; literal vs comparison key kept separate.")
