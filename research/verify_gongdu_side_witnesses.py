"""Check historical text/diagram side witnesses; never infer a person's traits."""
import csv
from pathlib import Path
BASE=Path(__file__).resolve().parent
def read(name):
    with (BASE/name).open(encoding="utf-8",newline="") as f:
        return list(csv.DictReader(f))
def reverse(side):
    return {"左":"右","右":"左"}[side]
def score(rows, flipped):
    return sum((reverse(r["画面侧别"]) if flipped else r["画面侧别"])==r["文字侧别"] for r in rows)
def verify():
    s=read("GONGDU-TEXT-AND-VIEWER-SIDE-WITNESSES-R1.csv")
    assert [r["编号"] for r in s]==[f"S{i:02d}" for i in range(1,9)]
    usable=[r for r in s if r["比较级别"]=="可比"]
    assert [r["编号"] for r in usable]==["S01","S02","S03"]
    assert (score(usable,False),score(usable,True),len(usable))==(0,3,3)
    uncertain=[r for r in s if r["比较级别"]=="疑读试算"]
    assert (score(uncertain,False),score(uncertain,True))==(1,1)
    # Hypothesis only: change left diagram label from 日角 to 月角.
    trial=[dict(r,文字侧别="右") if r["编号"]=="S05" else dict(r) for r in uncertain]
    assert (score(trial,False),score(trial,True))==(0,2)
    assert all(r["文字侧别"]=="未定" for r in s if r["比较级别"]=="不可比")
    labels={r["id"]:r for r in read("GONGDU-177-LABELS-R1.csv")}
    for r,k in zip(s[2:],("P05L","P05R","P01L","P01R","P19L","P19R")):
        assert r["图签原录"]==labels[k]["reading"]
        assert r["画面侧别"]==labels[k]["viewer_side"]
    c=read("GONGDU-LATERAL-NAMING-CONTEXTS-R1.csv")
    assert [r["编号"] for r in c]==[f"C{i:02d}" for i in range(1,10)]
    assert all(r["证据"] and r["限制"] for r in c)
    assert [r["本段称名或条件"] for r in c[:5]]==["左鼻孔之全部","右鼻孔之全部","井灶","井灶","两孔"]
    assert c[5]["名称"]=="左兰台／右兰台" and c[5]["关系层"]=="竞争读法"
    assert c[6]["关系层"]=="方向条件"
    assert c[8]["名称"]=="俞门／命门" and c[8]["关系层"]=="竞争读法"
    return len(s),len(c),score(usable,False),score(usable,True)
if __name__=="__main__":
    a,b,c,d=verify()
    print(f"PASS: {a} diagram/text side records; {b} contextual records; same/reversed {c}/{d} of 3 (local candidate only).")
