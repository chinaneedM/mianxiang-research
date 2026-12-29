"""Verify historical naming witness structure, not physiological or outcome claims."""
import csv
from pathlib import Path
from collections import Counter
BASE=Path(__file__).resolve().parent
def read(p):
    with (BASE/p).open(encoding="utf-8",newline="") as f:
        return list(csv.DictReader(f))
def verify():
    w=read("GONGDU-C24-CROSS-DOMAIN-AND-LOCAL-WITNESSES-R1.csv")
    assert [r["编号"] for r in w]==[f"W{i:02d}" for i in range(1,19)]
    assert Counter(r["考正条号"] for r in w)=={"C02":5,"C01":1,"C11":1,"C06":2,"C12":5,"C22":4}
    assert all(r["限制"] and r["位置"] and r["证据层"] for r in w)
    assert [r["编号"] for r in w if r["证据层"]=="本轮原页图像"]==["W15"]
    assert w[14]["来源"]=="S-189" and w[14]["位置"]=="物理125印107"
    assert w[9]["领域语境"]=="天文旧义" and "完整部位名" in w[9]["限制"]
    assert w[13]["领域语境"]=="陈氏考正" and "非独立旧本" in w[13]["限制"]
    assert "完整旧名出处未证" in w[17]["限制"]
    assert w[0]["原文范围摘要"]!=w[4]["原文范围摘要"]
    old=read("GONGDU-C24-PREDECESSOR-NAME-WITNESSES-R1.csv")
    assert len(old)==15 and len({r["考正条号"] for r in old})==13
    ledger=(BASE.parent/"sources"/"SOURCE-REGISTER.md").read_text(encoding="utf-8")
    assert all(f'## {r["来源"]}｜' in ledger for r in w)
    return len(w)
if __name__=="__main__":
    print(f"PASS: {verify()} context-specific witnesses; one new scan-page witness; no proof of direct borrowing or spatial equivalence.")
