"""Verify source-local label comparisons and conditional counting/units only."""
import csv
from collections import Counter
from fractions import Fraction
from pathlib import Path
BASE=Path(__file__).resolve().parent
def read(name):
    with (BASE/name).open(encoding="utf-8",newline="") as f:
        return list(csv.DictReader(f))
def verify():
    r=read("GONGDU-THIRTEEN-CENTRAL-NAME-COMPARISON-R1.csv")
    assert [int(x["序"]) for x in r]==list(range(1,14))
    assert Counter(x["水镜总论分组"] for x in r)=={"额五":5,"鼻四":4,"下四":4}
    assert (r[10]["水镜总论物理17"],r[10]["水镜物理16图中心候选"],r[10]["太清中央原录"])==("海口","水星","正口")
    assert r[12]["太清中央原录"]=="地閣" and r[12]["太清横列题头"]=="地角"
    old=[x for x in read("GONGDU-TAIQING-ROW-NAMES-R1.csv") if x["编号"].startswith("R00-")]
    assert [x["太清中央原录"] for x in r]==[x["原录名目"] for x in old]
    norm=lambda x:x.replace("夀","壽")
    assert sum(norm(x["水镜总论物理17"])==norm(x["太清中央原录"]) for x in r)==12
    assert sum(x["水镜物理16图中心候选"]==x["集成631总歌题头"] for x in r)==13
    assert all(x["总论与太清中央有限比较"]==("同键" if norm(x["水镜总论物理17"])==norm(x["太清中央原录"]) else "异名") for x in r)
    q=read("SHENXIANG-SONG-TWO-ROW-COUNT-CANDIDATES-R1.csv")
    assert Counter(x["横列"] for x in q)=={"天中":9,"中正":10}
    assert all(int(x["太清题头数"])==({"天中":8,"中正":9}[x["横列"]]) and x["证据层"]=="数字诗句分词候选" for x in q)
    # Conditional symmetry model; not an empirical count of any diagram.
    assert [2*n-13 for n in (120,121,128)]==[227,229,243]
    assert max(2*n for n in (120,121,128))<365
    assert (365+13)//2==189 and (365-13)//2==176
    assert (366-13)%2==1
    d=read("HISTORICAL-CELESTIAL-AND-YEAR-UNIT-WITNESSES-R1.csv")
    assert [x["编号"] for x in d]==[f"U{i:02d}" for i in range(1,11)]
    assert [x["计量类型"] for x in d]==["角度古法","日数","角度古法","日数表述","角度古法","日数","角度360制","日数历史参数","名目数自述","名目数自述"]
    assert Fraction(d[0]["数字"])==Fraction(1461,4)
    assert Fraction(d[6]["数字"])/Fraction(d[0]["数字"])==Fraction(480,487)
    assert [int(x["数字"]) for x in d[-2:]]==[365,45]
    led=(BASE.parent/"sources"/"SOURCE-REGISTER.md").read_text(encoding="utf-8")
    assert all(f'## {x["来源"]}｜' in led for x in d)
    return len(r),len(q),len(d)
if __name__=="__main__":
    a,b,c=verify()
    print(f"PASS: {a} central names, {b} two-row segmentation candidates, {c} unit witnesses; no spatial or outcome inference.")
