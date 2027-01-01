#!/usr/bin/env python3
"""Validate S-194 parser-line anchors for the 25 volume-13 clauses."""
from __future__ import annotations

import csv
from pathlib import Path

BASE = Path(__file__).resolve().parent
ANCHORS = BASE / "GONGDU-FIVE-ELEMENT-SEASONAL-LINE-ANCHORS-R1.csv"
CLAUSES = BASE / "GONGDU-FIVE-ELEMENT-SEASONAL-CLAUSES-R1.csv"


def load(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def verify() -> None:
    anchors = load(ANCHORS)
    clauses = load(CLAUSES)
    assert len(anchors) == 25
    assert len(clauses) == 125
    assert [r["条序"] for r in anchors] == [
        "一", "二", "三", "四", "五", "六", "七", "八", "九", "十",
        "十一", "十二", "十三", "十四", "十五", "十六", "十七",
        "十八", "十九", "二十", "廿一", "廿二", "廿三", "廿四", "廿五"
    ]
    expected_forms = ["木"] * 5 + ["火"] * 5 + ["金"] * 5 + ["水"] * 5 + ["土"] * 5
    assert [r["形五行"] for r in anchors] == expected_forms

    previous_end = 7765
    for row in anchors:
        start, end = int(row["PDF解析行起"]), int(row["PDF解析行止"])
        assert start == previous_end + 1, (row["条序"], start, previous_end)
        assert end >= start
        previous_end = end
    assert previous_end == 8033

    for i, row in enumerate(anchors):
        clause = clauses[i * 5]
        assert row["条序"] == clause["形序"]
        assert row["色题原字"] == clause["色题原字"]
        assert row["段页"] == clause["段页"]

    print("PASS: 25 clause anchors cover S-194 parser lines 7766–8033 contiguously.")
    print("      125 seasonal clauses remain separately indexed.")


if __name__ == "__main__":
    verify()
