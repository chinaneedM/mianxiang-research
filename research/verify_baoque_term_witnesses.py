"""Check pagination and evidence labels of historical term contexts only."""
import csv
from pathlib import Path
def verify():
    base = Path(__file__).resolve().parent
    with (base / "GONGDU-BAOQUE-TERM-WITNESSES-R1.csv").open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    assert [r["编号"] for r in rows] == ["B01","B02","B03","B04"]
    assert [int(r["物理页"]) for r in rows] == [234,249,265,314]
    assert all(int(r["物理页"]) == int(r["网页P"])+1 for r in rows)
    assert [r["词形"] for r in rows] == ["棺财运","发棺财运","棺材运","发棺材运"]
    assert len({r["篇章"] for r in rows}) == 4 and "转机" in rows[2]["篇章"]
    assert all(r["来源"] == "S-194" and r["证据层"] == "公开PDF文字层" for r in rows)
    assert "未核S-001原图" in rows[2]["与既有原页关系"]
    return len(rows)
if __name__ == "__main__":
    print(f"PASS: {verify()} historical term contexts; public text not promoted to original page evidence.")
