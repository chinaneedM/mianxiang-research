#!/usr/bin/env python3
"""Validate the ten volume-10 five-color seasonal quality clauses."""
from __future__ import annotations

import csv
from collections import Counter
from pathlib import Path

BASE = Path(__file__).resolve().parent
DATA = BASE / "GONGDU-V10-FIVE-COLOR-SEASONAL-QUALITY-R1.csv"


def verify() -> None:
    with DATA.open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 10
    assert Counter(r["色态分类"] for r in rows) == {"正色": 5, "不正色": 5}
    assert {r["色五行C"] for r in rows} == {"木", "土", "水", "金", "火"}
    expected = {"木": "春令", "土": "土令", "水": "冬令", "金": "秋令", "火": "夏令"}
    for row in rows:
        assert row["对应时令T"] == expected[row["色五行C"]]
        assert row["部位B是否指定"].startswith("未指定")
        assert row["物理页"] == "240"
    positive = {r["色五行C"] for r in rows if r["色态分类"] == "正色"}
    negative = {r["色五行C"] for r in rows if r["色态分类"] == "不正色"}
    assert positive == negative == set(expected)
    print("PASS: five colors, each with one positive and one negative seasonal quality.")
    print("      all ten clauses are volume-10 page-240 general rules without a named B.")


if __name__ == "__main__":
    verify()
