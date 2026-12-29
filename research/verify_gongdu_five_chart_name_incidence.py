"""Verify source-local figure strings and references only; no human attribute inference."""
import csv
from pathlib import Path
from collections import Counter
from itertools import combinations
BASE=Path(__file__).resolve().parent
PAGES=(177,223,239,241,253)
def read(p):
    with (BASE/p).open(encoding="utf-8",newline="") as f:
        return list(csv.DictReader(f))
def verify():
    d={p:read(f"GONGDU-{p}-LABELS-R1.csv") for p in PAGES}
    c={p:Counter(x["reading"] for x in d[p]) for p in PAGES}
    u={p:Counter(x["reading"] for x in d[p] if x["relation"] in ("疑读","异字")) for p in PAGES}
    f={p:set(x["reading"] for x in d[p] if x["relation"] not in ("疑读","异字")) for p in PAGES}
    assert [(len(d[p]),len(c[p])) for p in PAGES]==[(50,31),(39,28),(39,27),(38,26),(18,12)]
    assert [(len(d[p])-sum(u[p].values()),len(f[p])) for p in PAGES]==[(39,25),(17,13),(36,24),(33,23),(18,12)]
    names=set().union(*(set(c[p]) for p in PAGES))
    assert len(names)==86 and sum(map(len,d.values()))==184
    assert len(set().union(*f.values()))==65 and sum(len(d[p])-sum(u[p].values()) for p in PAGES)==143
    assert not set.intersection(*(set(c[p]) for p in PAGES))
    assert set.intersection(*(set(c[p]) for p in (177,239,241,253)))=={"命门"}
    m=read("GONGDU-FIVE-CHART-NAME-INCIDENCE-R1.csv")
    assert len(m)==len({r["原录字串"] for r in m})==86
    assert {r["原录字串"] for r in m}==names
    for r in m:
        for p in PAGES:
            assert int(r[f"P{p}处数"])==c[p][r["原录字串"]]
            assert int(r[f"P{p}疑读或异字处数"])==u[p][r["原录字串"]]
    pair=read("GONGDU-FIVE-CHART-PAIRWISE-LITERAL-R1.csv")
    assert len(pair)==10
    def parse(s): return set() if s=="无" else set(s.split("／"))
    for r,(i,j) in zip(pair,combinations(PAGES,2)):
        assert (int(r["图A"]),int(r["图B"]))==(i,j)
        a=set(c[i])&set(c[j]); b=f[i]&f[j]
        assert int(r["原录交集种数"])==len(a) and parse(r["原录交集"])==a
        assert int(r["排除疑读异字后交集种数"])==len(b) and parse(r["排除疑读异字后交集"])==b
    assert set(c[177])&set(c[239])=={"命门","命符"}
    assert len(set(c[239])&set(c[241]))==20 and len(f[239]&f[241])==16
    idx={p:{r["id"]:r for r in d[p]} for p in PAGES}
    old=read("GONGDU-24-12-REGION-CROSSWALK-R1.csv")
    entrysets={239:{r["entry"] for r in old if r["scheme"]=="C"},241:{r["entry"] for r in read("GONGDU-242-251-ENTRIES-R1.csv")},253:{r["entry"] for r in old if r["scheme"]=="H"}}
    links=read("GONGDU-177-TO-REVISED-CHART-CONTEXT-LINKS-R1.csv")
    assert [r["编号"] for r in links]==[f"K{i:02d}" for i in range(1,13)]
    for r in links:
        assert r["限制"] and r["物理页锚"]
        ids=r["177签ID"].split("|")
        assert all(i in idx[177] for i in ids)
        assert {idx[177][i]["reading"] for i in ids}==set(r["卷八图名"].split("／"))
        for p,field in ((239,"考正条ID"),(241,"疾厄条ID"),(253,"危险条ID")):
            if r[field]!="-":
                assert r[field] in entrysets[p]
            if r[f"{p}签ID"]!="-":
                assert all(i in idx[p] and idx[p][i]["entry"]==r[field] for i in r[f"{p}签ID"].split("|"))
    assert links[8]["关系类型"]=="同名候选" and "俞门待校" in links[8]["限制"]
    assert links[10]["关系类型"]=="整体关联候选"
    assert links[11]["疾厄条ID"]=="L5" and links[11]["241签ID"]=="-"
    return len(m),len(pair),len(links)
if __name__=="__main__":
    a,b,c=verify()
    print(f"PASS: {a} literal-string rows, {b} pairwise comparisons, {c} local historical links; no anatomical equivalence.")
