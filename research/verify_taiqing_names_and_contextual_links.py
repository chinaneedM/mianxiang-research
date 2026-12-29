"""Audit historical text segmentation and contextual links, not anatomy or predictive validity."""
import csv
from pathlib import Path
from collections import Counter
from itertools import product
BASE=Path(__file__).resolve().parent
def read(p):
    with (BASE/p).open(encoding="utf-8",newline="") as f:
        return list(csv.DictReader(f))
def verify():
    rows=read("GONGDU-TAIQING-ROW-NAMES-R1.csv")
    main=[r for r in rows if r["分项层"]=="题头约束主名候选"]
    extra=[r for r in rows if r["分项层"]=="附见待分项"]
    assert len(main)==121 and len(extra)==3 and len({r["编号"] for r in rows})==124
    c=Counter(r["分组"] for r in main)
    assert len(c)==14 and all(c[r["分组"]]==int(r["题头数"]) for r in main)
    assert [r["原录名目"] for r in extra]==["頦頥","商旅","天子巷"]
    assert all(r["字串来源"]=="S-319数字录文" for r in rows)
    assert Counter(121+sum(p) for p in product((0,1),repeat=3))=={121:1,122:3,123:3,124:1}
    links=read("GONGDU-COMPLEXION-NAME-RELATIONS-R1.csv")
    assert [r["编号"] for r in links]==[f"R{i:02d}" for i in range(1,13)]
    assert all(r["限制"] and r["物理页锚"] and r["证据状态"].startswith("既有") for r in links)
    for row in links:
        for note in row["依据札记"].split("／"):
            assert len(list(BASE.glob(f"RESEARCH-NOTE-{note}-*.md")))==1
    assert links[5]["关系类型"]=="竞争异文" and links[7]["关系类型"]=="语境异说"
    assert links[8]["关系类型"]=="并列名物"
    return len(main),len(extra),len(links)
if __name__=="__main__":
    a,b,c=verify()
    print(f"PASS: {a} header-conditioned names, {b} unresolved extra candidates, {c} contextual links.")
