"""Verify source-limited historical name mappings, not face reading."""
import csv
from collections import defaultdict
from pathlib import Path

def verify():
    base = Path(__file__).resolve().parent
    with (base / "GONGDU-HISTORICAL-REGION-MAPPINGS-R1.csv").open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 37
    groups = defaultdict(dict)
    for r in rows:
        key, w = r["比较键"], r["见证组"]
        assert r["证据层"] == "数字录文" and r["札记"] == "198"
        assert key not in groups[w]
        groups[w][key] = r
    assert set(groups) == {"P1","P2","P3","P4","P5","R1","R2","R3"}
    for w in ("P1","P2","P3","P4","P5"):
        assert len(groups[w]) == 5 and all(r["体系"] == "五岳" for r in groups[w].values())
        assert groups[w]["衡"]["原部位"] == "額" and groups[w]["嵩"]["原部位"] == "鼻"
    assert "华" not in groups["P2"] and groups["P2"]["昆仑"]["原部位"] == "權"
    assert [groups[w]["恒"]["原部位"] for w in ("P1","P2","P3","P4","P5")] == ["頂後","頤","頥","頷","頦"]
    assert [(groups[w]["泰"]["原部位"], groups[w]["华"]["原部位"]) for w in ("P3","P4","P5")] == [("左顴","右顴")]*3
    pairs = {}
    for w in ("R1","R2","R3"):
        assert len(groups[w]) == 4 and all(r["体系"] == "四渎" for r in groups[w].values())
        pairs[w] = {k: r["原名"] for k,r in groups[w].items()}
        assert set(pairs[w].values()) == {"江","河","淮","濟"}
    assert pairs["R1"] == pairs["R2"]
    assert {k for k in pairs["R1"] if pairs["R1"][k] != pairs["R3"][k]} == {"目","口"}
    register = (base.parent / "sources" / "SOURCE-REGISTER.md").read_text(encoding="utf-8")
    for r in rows:
        assert f'## {r["来源"]}｜' in register
    return len(rows)

if __name__ == "__main__":
    print(f"PASS: {verify()} historical mapping records; missing Hua in P2 and swapped eye/mouth rivers retained.")
