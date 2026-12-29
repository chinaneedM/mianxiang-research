"""Verify historical text categories and lexical comparison; never infer personal traits."""
import csv
from collections import defaultdict
from pathlib import Path
BASE=Path(__file__).resolve().parent
def read(p):
    with (BASE/p).open(encoding="utf-8",newline="") as f:
        return list(csv.DictReader(f))
def verify():
    rows=read("GONGDU-FIVE-OFFICIAL-CONTEXT-EXTENSION-R1.csv")
    db=defaultdict(list)
    for r in rows:
        db[r["编号"][0]].append(r)
        assert r["有限比较键"]==("口相关" if r["原录名物"] in ("口","唇","口唇") else r["原录名物"])
    assert len(rows)==25 and len({r["编号"] for r in rows})==25
    expect={"X":["耳","目","鼻","口","形"],"M":["鼻","目","口唇","舌","耳"],"C":["口","鼻","耳","目","人中"],"P":["目","舌","鼻","耳","唇"],"G":["眉","目","鼻","口","耳"]}
    assert set(db)==set(expect)
    for k,ns in expect.items():
        assert [r["原录名物"] for r in db[k]]==ns
        assert [int(r["录入序"]) for r in db[k]]==list(range(1,6))
        assert all(("非明题五官" in r["分类层"])==(k=="P") for r in db[k])
    assert all("第21幅图像旁证" in r["证据层"] for r in db["C"])
    assert all("第24幅配页数字文" in r["证据层"] for r in db["P"])
    original={k:set(v) for k,v in expect.items()}
    key={k:{r["有限比较键"] for r in v} for k,v in db.items()}
    assert set.intersection(*original.values())=={"鼻","目","耳"}
    assert set.intersection(*key.values())=={"鼻","目","耳","口相关"}
    assert len(original["C"]&original["P"])==3
    assert len(key["C"]&key["P"])==4
    # Preserve the previous three groups' literal lists; new witness layers are additive.
    old=read("GONGDU-FIVE-OFFICIAL-HISTORICAL-LISTS-R1.csv")
    assert len(old)==15
    for k in ("M","C","G"):
        assert [r["原录名物"] for r in old if r["编号"].startswith(k)]==expect[k]
    led=(BASE.parent/"sources"/"SOURCE-REGISTER.md").read_text(encoding="utf-8")
    assert all(f'## {r["来源"]}｜' in led for r in rows)
    return len(rows)
if __name__=="__main__":
    print(f"PASS: {verify()} historical name records across five distinct contexts; no spatial or causal inference.")
