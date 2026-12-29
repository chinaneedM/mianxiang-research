"""Verify witness-specific historical strings; no anatomy or prediction."""
import csv
from pathlib import Path
from itertools import product
BASE=Path(__file__).resolve().parent
def read(p):
    with (BASE/p).open(encoding="utf-8",newline="") as f:
        return list(csv.DictReader(f))
def verify():
    rows=read("GONGDU-TAIQING-ROW-NAMES-R1.csv")
    main={r["编号"]:r["原录名目"] for r in rows if r["分项层"]=="题头约束主名候选"}
    assert len(main)==len(set(main.values()))==121
    v=read("GONGDU-TAIQING-ROW-VARIANTS-R1.csv")
    assert len(v)==9 and len({r["基线编号"] for r in v})==9
    assert all(main[r["基线编号"]]==r["S-319原录"] for r in v)
    x,y=v[0],v[2]
    assert (x["分组"],x["S-319原录"],x["S-525原录"])==("天中","轉角","輔角")
    assert (y["分组"],y["S-319原录"],y["S-525原录"])==("中正","輔角","輔骨")
    outcomes={}
    for i,j in product((0,1),repeat=2):
        modified=dict(main)
        for flag,r in ((i,x),(j,y)):
            if flag:
                modified[r["基线编号"]]=r["S-525原录"]
        assert len(modified)==121
        outcomes[(i,j)]=len(set(modified.values()))
    assert outcomes=={(0,0):121,(0,1):121,(1,0):120,(1,1):121}
    c=read("GONGDU-PURPOSE-SPECIFIC-NAMING-CONTEXTS-R1.csv")
    assert [r["编号"] for r in c]==[f"A{i:02d}" for i in range(1,9)]
    assert all(r["证据"]=="本轮S-001-view178图像" and r["限制"] for r in c)
    assert [(r["参照语境"],r["本段关系对象"]) for r in c if r["关系类型"]=="方向轴"]==[("运限","左／右"),("气色","上／下")]
    assert c[0]["关系类型"]=="原文别名" and c[1]["关系类型"]=="兼摄"
    return len(v),len(c),outcomes
if __name__=="__main__":
    v,c,o=verify()
    print(f"PASS: {v} digital-reading variants, {c} contextual records, {o}; no spatial equivalence.")
