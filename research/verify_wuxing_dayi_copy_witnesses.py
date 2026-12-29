"""Verify archival locator and bibliographic witness layers, not edition identity or physiognomic claims."""
import csv
from pathlib import Path
BASE=Path(__file__).resolve().parent
def read(name):
    with (BASE/name).open(encoding="utf-8",newline="") as f:
        return list(csv.DictReader(f))
def verify():
    a=read("WUXING-DAYI-VOLUME-FIVE-COPY-LOCATORS-R1.csv")
    assert [r["编号"] for r in a]==[f"W{i:02d}" for i in range(1,10)]
    assert all(r["证据层"]=="书目元数据未见目标原页" for r in a)
    assert len({r["馆藏标识"] for r in a})==9
    assert a[0]["来源"]=="S-495" and "[3]册号不等于卷号" in a[0]["卷五定位"]
    assert a[3]["本轮性质"]=="旧S-496藏件细化"
    assert a[6]["机构"]==a[7]["机构"]=="台北故宫"
    assert a[6]["馆藏标识"]!=a[7]["馆藏标识"]
    assert "存卷五" in a[6]["卷五定位"]
    assert sum("1699" in r["版本著录"] for r in a)==4
    b=read("WUXING-DAYI-BIBLIOGRAPHIC-WITNESSES-R1.csv")
    assert [r["编号"] for r in b]==[f"B{i:02d}" for i in range(1,8)]
    assert b[0]["题名或关键字串"]==b[1]["题名或关键字串"]=="五行记五卷"
    assert b[2]["篇卷或页锚"]=="宋史卷206（志159）"
    assert b[2]["责任者或日期"]=="萧古（一作吉）"
    assert b[3]["责任者或日期"]=="757年十一月癸未"
    assert b[6]["证据层"]=="本轮论文原图"
    assert all("数字录文" in r["证据层"] for r in b[:6])
    ledger=(BASE.parent/"sources"/"SOURCE-REGISTER.md").read_text(encoding="utf-8")
    assert all(f'## {r["来源"]}｜' in ledger for r in a+b)
    return len(a),len(b)
if __name__=="__main__":
    a,b=verify()
    print(f"PASS: {a} copy locators and {b} historical bibliography records; no original-page or identity upgrade.")
