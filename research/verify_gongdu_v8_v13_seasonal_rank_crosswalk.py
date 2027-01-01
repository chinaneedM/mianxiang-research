#!/usr/bin/env python3
"""Validate the five-form rank reversal between volume 8 and volume 13."""
from __future__ import annotations

import csv
from pathlib import Path

BASE = Path(__file__).resolve().parent
DATA = BASE / "GONGDU-V8-V13-SEASONAL-RANK-CROSSWALK-R1.csv"


def verify() -> None:
    with DATA.open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 5
    assert {r["形质F"] for r in rows} == {"木", "火", "金", "水", "土"}

    for row in rows:
        assert row["H1下最忌关系"] == "T克F（克我）"
        assert row["H1下次忌关系"] == "T生F（生我）"
        assert row["卷十三第一步最忌关系对应词"] == "囚气"
        assert row["卷十三第一步最忌总说"] == "又次之"
        assert row["卷十三第一步次忌关系对应词"] == "死气"
        assert row["卷十三第一步次忌总说"] == "不吉"
        assert "反序" in row["对照结论"]
        assert "复合条件" in row["H2限制"]

    print("PASS: all five forms show the same H1 rank reversal.")
    print("      H2 remains a composite-condition alternative, not discarded.")


if __name__ == "__main__":
    verify()
