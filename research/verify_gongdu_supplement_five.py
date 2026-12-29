"""Check supplement V historical text structure, not predictive efficacy."""
import csv
from pathlib import Path

def verify():
    path = Path(__file__).with_name("GONGDU-SUPPLEMENT-FIVE-COLOR-CLAUSES-R1.csv")
    with path.open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    assert [r["条"] for r in rows] == list(map(str, range(1, 7)))
    assert [r["色名"] for r in rows] == ["燥浮", "红润", "赤暗"] * 2
    assert [r["血缕记载"] for r in rows] == ["未明说"] * 3 + ["明说有"] * 3
    assert [r["通常损失明示级"] for r in rows] == ["轻微", "较大", "最大"] + ["未同尺度标级"] * 3
    assert all(r["反有利益条件"] == "有" and r["证据层"] == "数字转录" for r in rows)
    # Direct form-to-fire relation only, explicitly NOT the two-step season model.
    cycle = ["木", "火", "土", "金", "水"]
    labels = ["相", "吐", "废", "囚", "死"]
    rel = {x: labels[(cycle.index("火") - i) % 5] for i, x in enumerate(cycle)}
    assert [rel[x] for x in ["火", "木", "金", "土", "水"]] == ["相", "吐", "囚", "死", "废"]
    return rows

if __name__ == "__main__":
    print(f"PASS: {len(verify())} supplement V digital-witness clauses; five direct relation checks (not efficacy).")
