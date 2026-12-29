"""Audit historical naming-action markers and scoped references only."""
import csv
from collections import Counter
from pathlib import Path
from fractions import Fraction
BASE=Path(__file__).resolve().parent
def read(name):
    with (BASE/name).open(encoding="utf-8",newline="") as f:
        return list(csv.DictReader(f))
def verify():
    a=read("GONGDU-C24-NAMING-ACTIONS-R1.csv")
    old=read("GONGDU-24-12-REGION-CROSSWALK-R1.csv")
    c={r["entry"]:r for r in old if r["scheme"]=="C"}
    assert [r["条号"] for r in a]==[f"C{i:02d}" for i in range(1,25)]
    assert set(c)=={r["条号"] for r in a}
    assert all(r["物理页锚"]==c[r["条号"]]["S001_条首页"] for r in a)
    assert Counter(r["措辞分类"] for r in a)=={"明确更名":21,"明确沿用":3}
    assert {r["条号"] for r in a if r["措辞分类"]=="明确沿用"}=={"C12","C18","C22"}
    assert Fraction(21,24)==Fraction(7,8)
    assert a[2]["表达方式"]=="更名及分段" and a[4]["表达方式"]=="更名及别名"
    assert a[20]["表达方式"]=="更名及分述"
    assert a[21]["条内旧称或起始名物"]!=a[21]["修订名或沿用名"]
    b=read("GONGDU-SCOPED-NAMING-CONSTRAINTS-R1.csv")
    aliases=[r for r in b if r["记录"].startswith("A")]
    restrictions=[r for r in b if not r["记录"].startswith("A")]
    assert len(b)==11 and len(aliases)==8 and len(restrictions)==3
    # Deliberately invalid comparison baseline: ignore all scope and treat aliases as global equivalence.
    parent={}
    def root(k):
        parent.setdefault(k,k)
        while parent[k]!=k:
            k=parent[k]
        return k
    for r in aliases:
        parent[root(r["名物甲"])]=root(r["名物乙"])
    assert set(parent)=={"命宫","印堂","元首","灵合","山根","后卫"}
    assert len({root(k) for k in parent})==1
    clashes=[r["记录"] for r in restrictions if root(r["名物甲"])==root(r["名物乙"])]
    assert clashes==["O01","O02"]
    assert restrictions[-1]["关系层"]=="明确非同一称名"
    assert restrictions[-1]["语境"]=="C03"
    d=read("GONGDU-CROSS-SCHEME-BOUNDARY-CONTEXTS-R1.csv")
    ids=set(r["entry"] for r in old)|set(r["entry"] for r in read("GONGDU-242-251-ENTRIES-R1.csv"))
    assert [r["编号"] for r in d]==[f"B{i:02d}" for i in range(1,8)]
    assert all(r["语境甲"] in ids and r["语境乙"] in ids and r["限制"] for r in d)
    assert all(r["范围摘要甲"]!=r["范围摘要乙"] for r in d)
    return len(a),len(b),len(d),len(clashes)
if __name__=="__main__":
    a,b,c,d=verify()
    print(f"PASS: {a} naming actions, {b} scoped statements, {c} boundary contrasts; {d} failures of deliberately unscoped alias model.")
