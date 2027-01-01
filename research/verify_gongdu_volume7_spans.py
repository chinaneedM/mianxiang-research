"""Verify historical page indexes and naming layers; never predict or classify people."""
import csv
from pathlib import Path
from collections import defaultdict
def verify():
    base=Path(__file__).resolve().parent
    def read(name):
        with (base/name).open(encoding="utf-8",newline="") as f:
            return list(csv.DictReader(f))
    sections=read("GONGDU-VOLUME-7-SECTION-SPANS-R1.csv")
    assert [r["编号"] for r in sections]==[f"V7-{i:02d}" for i in range(1,23)]
    assert all(int(r["起页"])<=int(r["止页或候选"]) for r in sections)
    assert sections[0]["起页"]=="137" and sections[-1]["止页或候选"]=="176"
    assert all(r["证据层"]=="本轮S-001-view178图像" for r in sections[:-1])
    # Keep the missing page in the earlier viewing session separate from the public edition.
    assert sections[-1]["证据层"].split("；")==[
        "S-001-view178见169–175，176未返回",
        "S-194物175–177另见图接卷见509",
    ]
    assert all(r["记录范围"]=="隐私身体篇仅目录" for r in sections if r["编号"] in {"V7-13","V7-15","V7-16","V7-17"})
    spans=read("GONGDU-VOLUME-7-NUMBERED-CLAUSE-SPANS-R1.csv")
    counts={"K":5,"M":14,"F":16,"P":16,"T":17,"H":19,"Z":15,"N":8}
    assert len(spans)==110 and len({r["编号"] for r in spans})==110
    db=defaultdict(list)
    for r in spans:
        k=r["编号"][0]
        db[k].append(r)
        assert r["编号"]==f'{k}{int(r["条次"]):02d}'
        assert 137<=int(r["起页"])<=int(r["止页"])<=150
        assert int(r["止页"])-int(r["起页"]) in (0,1)
        assert r["证据层"]=="本轮S-001-view178图像编号"
    assert set(db)==set(counts)
    for k,n in counts.items():
        assert [int(r["条次"]) for r in db[k]]==list(range(1,n+1))
    assert {r["编号"] for r in spans if r["起页"]!=r["止页"]}=={"F11","H02","H14","N02"}
    n=read("GONGDU-VOLUME-7-INTERNAL-NAMING-CONTEXTS-R1.csv")
    assert [r["编号"] for r in n]==[f"C{i:02d}" for i in range(1,11)]
    assert n[0]["本段主体"]=="口" and n[1]["本段主体"]=="颏"
    assert all("北岳" in r["本段称名或范围"] for r in n[:2])
    assert n[5]["本段主体"]=="边城骨／两颧／两腮" and n[5]["本段称名或范围"]=="六府"
    assert n[8]["关系层"]=="局部范围" and n[9]["关系层"]=="功能比喻"
    assert {r["编号"] for r in n if r["证据状态"].startswith("前次")}=={"C04","C07","C08"}
    return len(sections),len(spans),len(n)
if __name__=="__main__":
    a,b,c=verify()
    print(f"PASS: {a} historical section anchors, {b} numbered spans, {c} contextual names; page 176 absent in S-001-view178, seen in S-194.")
