"""Verify source-limited six-fu endpoint witnesses, not anatomical equivalence or efficacy."""
import csv
import re
from pathlib import Path

def verify():
    base = Path(__file__).resolve().parent
    with (base / "GONGDU-SIX-FU-ENDPOINT-WITNESSES-R1.csv").open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    ids = {r["编号"]: r for r in rows}
    assert len(rows) == 17 and set(ids) == {f"F{i:02d}" for i in range(1, 18)}
    ledger = (base.parent / "sources" / "SOURCE-REGISTER.md").read_text(encoding="utf-8")
    sources = set(re.findall(r"^## (S-\d{3})｜", ledger, re.M))
    for r in rows:
        assert all(r.values()) and r["来源"] in sources
        assert len(list(base.glob("RESEARCH-NOTE-" + r["既有或本次札记"] + "-*.md"))) == 1
    def ends(k):
        return ids[k]["起点"], ids[k]["终点"]
    assert ends("F01") == ("肩骨","地閣")
    assert ends("F02") == ("額骨","地閣")
    assert ends("F13") == ("腮骨","地閣") and ids["F13"]["证据层"] == "数字录文"
    assert ends("F08") == ("肩骨","地閣") and ends("F09") == ("虎耳","地庫")
    assert ids["F08"]["来源"] == ids["F09"]["来源"] == "S-175"
    assert "校记" in ids["F08"]["证据层"] and "E01" in ids["F08"]["关系及限制"] and "E01" in ids["F09"]["关系及限制"]
    assert ends("F14")[0] == "肩骨" and ends("F15")[0] == "颊骨"
    assert ids["F14"]["来源"] == ids["F15"]["来源"] == "S-508"
    assert ids["F15"]["证据层"] == "现代译释"
    assert "待高清" in ids["F10"]["关系及限制"]
    assert "重取失败" in ids["F06"]["关系及限制"]
    assert all(ids[f"F{i:02d}"]["证据层"].startswith("前次原图") for i in range(1,10))
    assert ends("F16") == ends("F02") and ids["F16"]["证据层"] == "数字录文"
    assert ends("F17") == ends("F13") and ids["F17"]["证据层"] == "数字录文"
    assert "F02" in ids["F16"]["关系及限制"] and "F13" in ids["F17"]["关系及限制"]
    return len(rows)

if __name__ == "__main__":
    print(f"PASS: {verify()} six-fu witness records; historic editorial event and modern translation kept separate.")
