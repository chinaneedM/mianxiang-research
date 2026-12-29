"""Verify source-local historical terminology and count hypotheses only."""
import csv
from pathlib import Path
BASE=Path(__file__).resolve().parent
def read(name):
    with (BASE/name).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))
def verify():
    b=read("HISTORICAL-BAOSHOU-AND-FIVE-OFFICIAL-VARIANTS-R1.csv")
    assert [r["编号"] for r in b]==[f"B{i:02d}" for i in range(1,7)]
    assert b[1]["异文标记或状态"]=="中一作眉"
    assert b[2]["异文标记或状态"]=="人中一作眉"
    assert b[1]["证据层"]=="扫描检索文字层" and "未校配页" in b[2]["证据层"]
    assert b[3]["原录名单或候选"]=="耳日口鼻眉" and b[4]["原录名单或候选"]=="口鼻耳目人中"
    assert b[3]["来源"]==b[4]["来源"]=="S-544"
    q=read("HISTORICAL-SEVEN-GATES-WITNESSES-R1.csv")
    assert [r["编号"] for r in q]==[f"Q{i:02d}" for i in range(1,6)]
    slots=["奸门原录","关阙门原录","命门原录","庭原录"]
    assert all(q[0][k]=="未列" for k in slots)
    assert q[0]["计数候选"]=="不逐项列名"
    for r in q[1:]:
        assert all(r[k]!="未列" for k in slots)
        assert sum(map(int,r["计数候选"].split("+")))==7
    assert q[2]["关阙门原录"]=="眉頭兩關門" and q[3]["关阙门原录"]=="眉頭兩鬥門"
    assert q[2]["庭原录"]=="年壽一庭中" and q[3]["庭原录"]=="年脊一庭中"
    assert q[4]["庭原录"]=="一庭" and "分词候选" in q[4]["证据层"]
    ledger=(BASE.parent/"sources"/"SOURCE-REGISTER.md").read_text(encoding="utf-8")
    assert all(f'## {r["来源"]}｜' in ledger for r in b+q)
    return len(b),len(q)
if __name__=="__main__":
    a,b=verify()
    print(f"PASS: {a} historical official-name witnesses, {b} gate witnesses; no spatial or outcome inference.")
