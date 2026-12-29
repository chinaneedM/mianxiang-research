"""Check literal endpoint links in historical texts; not anatomical coverage or efficacy."""
import csv
import re
from pathlib import Path

def verify():
    base = Path(__file__).resolve().parent
    with (base / "GONGDU-THREE-STOPS-SCHEMES-R1.csv").open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    ids = {r["编号"]: r for r in rows}
    assert len(rows) == 9 and set(ids) == {f"T{i:02d}" for i in range(1,10)}
    ledger = (base.parent / "sources" / "SOURCE-REGISTER.md").read_text(encoding="utf-8")
    sources = set(re.findall(r"^## (S-\d{3})｜", ledger, re.M))
    for r in rows:
        assert all(r.values()) and r["来源"] in sources
    def links(r):
        if r["语义层"] in ("点名","身体长短语境"):
            return (None,None)
        out=[]
        for a,b in (("上止","中起或名"),("中止","下起或名")):
            out.append(None if "未定义" in (r[a],r[b]) else r[a]==r[b])
        return tuple(out)
    assert [links(r) for r in rows] == [
        (True,False),(True,False),(True,False),(False,False),
        (True,True),(True,True),(None,None),(None,True),(None,None)]
    assert ids["T01"]["下止"] == "頦" and ids["T02"]["下止"] == "頰"
    assert ids["T01"]["下起或名"] == "準人中" and ids["T03"]["下起或名"] == "準下人中"
    assert {r["编号"] for r in rows if r["证据层"] == "本轮原图"} == {"T01","T09"}
    assert ids["T09"]["语义层"] == "身体长短语境"
    return len(rows)

if __name__ == "__main__":
    print(f"PASS: {verify()} source-limited three-stops contexts; names and endpoints not merged.")
