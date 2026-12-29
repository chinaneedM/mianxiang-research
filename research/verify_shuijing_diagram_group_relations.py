"""Verify historical diagram-cluster hypotheses and group-level textual links only."""
import csv
from pathlib import Path
BASE=Path(__file__).resolve().parent
def read(name):
    with (BASE/name).open(encoding="utf-8",newline="") as f:
        return list(csv.DictReader(f))
def verify():
    a=read("SHUIJING-UPPER-ROW-CLUSTER-CANDIDATES-R1.csv")
    assert [r["编号"] for r in a]==["C01","C02","C03","C04"]
    assert [r["行名"] for r in a]==["天中","天庭","司空","中正"]
    headers={r["行名"]:int(r["四库数字题头数"]) for r in read("TAIQING-HORIZONTAL-HEADER-COUNTS-R1.csv")}
    for r in a:
        assert int(r["太清数字题头数"])==headers[r["行名"]]
        assert r["证据层"]=="本轮截图局部人工初分非定数" and r["限制"]
    assert sum(int(r["显示图人工分簇候选数"]) for r in a)==37
    assert sum(int(r["太清数字题头数"]) for r in a)==33
    b=read("SHUIJING-THIRTEEN-REGION-GROUP-RELATIONS-R1.csv")
    assert [r["编号"] for r in b]==["G01","G02","G03"]
    counts=[]
    for r in b:
        x=r["主名组"].split("／")
        y=r["后接名目组"].split("／")
        assert len(x)==int(r["主名分词数"]) and len(y)==int(r["后接分词数"])
        assert r["映射限制"]=="不生成逐项配对"
        counts.append((len(x),len(y)))
    assert counts==[(5,5),(4,4),(4,5)]
    assert [r["关系原词"] for r in b]==["照應","照應","弔動"]
    assert sum(x for x,y in counts)==13 and sum(y for x,y in counts)==14
    assert counts[-1][0]!=counts[-1][1]
    ledger=(BASE.parent/"sources"/"SOURCE-REGISTER.md").read_text(encoding="utf-8")
    for source in ("S-171","S-174","S-319","S-150"):
        assert f"## {source}｜" in ledger
    return len(a),len(b)
if __name__=="__main__":
    a,b=verify()
    print(f"PASS: {a} tentative visual rows, {b} group relations; no whole-diagram count or point-to-point inference.")
