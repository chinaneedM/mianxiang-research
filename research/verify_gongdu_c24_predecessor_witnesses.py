"""Finite historical name matching and source-local witness checks only."""
import csv
from pathlib import Path
BASE=Path(__file__).resolve().parent
def read(p):
    with (BASE/p).open(encoding="utf-8",newline="") as f:
        return list(csv.DictReader(f))
TRANSLATION=str.maketrans({"華":"华","魚":"鱼","門":"门","倉":"仓","準":"准","頭":"头","漿":"浆","壽":"寿","夀":"寿","竈":"灶","蘭":"兰","臺":"台","塚":"冢","國":"国","陽":"阳","顴":"颧","祿":"禄","寶":"宝","關":"关","輔":"辅","衛":"卫","樞":"枢","氣":"气","脈":"脉","靈":"灵","頤":"颐","濁":"浊","宮":"宫","樓":"楼","僕":"仆"})
def norm(x): return x.translate(TRANSLATION)
def matches(text, names):
    parts={norm(x) for x in text.split("／")}
    return "／".join(k+":"+n for k,n in names if norm(n) in parts) or "-"
def verify():
    old=read("GONGDU-C24-NAMING-ACTIONS-R1.csv")
    tai=[(r["编号"],r["原录名目"]) for r in read("GONGDU-TAIQING-ROW-NAMES-R1.csv") if r["分项层"]=="题头约束主名候选"]
    water=[(r["编号"],n) for r in read("SHUIJING-THIRTEEN-REGION-GROUP-RELATIONS-R1.csv") for k in ("主名组","后接名目组") for n in r[k].split("／")]
    assert len(tai)==121 and len(water)==27
    m=read("GONGDU-C24-OLDER-LIST-COVERAGE-R1.csv")
    assert len(m)==len(old)==24
    for r,a in zip(m,old):
        for k in ("条号","条内旧称或起始名物","修订名或沿用名"):
            assert r[k]==a[k]
        for field,names in (("太清",tai),("水镜",water)):
            assert r[field+"旧名命中"]==matches(a["条内旧称或起始名物"],names)
            assert r[field+"修订名命中"]==matches(a["修订名或沿用名"],names)
    fields=("太清旧名命中","太清修订名命中","水镜旧名命中","水镜修订名命中")
    assert [sum(r[k]!="-" for r in m) for k in fields]==[9,2,7,0]
    assert sum(r[fields[0]]!="-" or r[fields[2]]!="-" for r in m)==10
    assert {r["条号"] for r in m if r[fields[1]]!="-" or r[fields[3]]!="-"}=={"C03","C18"}
    assert all(m[18][k]=="-" for k in fields)
    w=read("GONGDU-C24-PREDECESSOR-NAME-WITNESSES-R1.csv")
    assert [r["编号"] for r in w]==[f"E{i:02d}" for i in range(1,16)]
    assert len({r["考正条号"] for r in w})==13
    assert {r["考正条号"] for r in w}<={r["条号"] for r in old}
    assert [r["证据性质"] for r in w if r["考正条号"]=="C19"]==["旧赋词组","旧注报告的竞争释义","旧注竞争解释"]
    assert w[1]["证据性质"]=="既有词组" and "两眉" in w[1]["限制"]
    led=(BASE.parent/"sources"/"SOURCE-REGISTER.md").read_text(encoding="utf-8")
    assert all(f'## {r["来源"]}｜' in led for r in w)
    return len(m),len(w)
if __name__=="__main__":
    a,b=verify()
    print(f"PASS: {a} finite-list comparisons, {b} historical witness statements; no claim of coinage or spatial equivalence.")
