#!/usr/bin/env python3
"""Check all 16 V10 seasonal pairs preserve directed five-element relations."""
from __future__ import annotations

import csv
from pathlib import Path

BASE = Path(__file__).resolve().parent
TABLE = BASE / "GONGDU-V10-SEASON-PAIR-R1.csv"
CYCLE = ["木", "火", "土", "金", "水"]
SEASONS = {"春": "木", "夏": "火", "秋": "金", "冬": "水"}


def load() -> list[dict[str, str]]:
    with TABLE.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def relation(a: str, b: str) -> str:
    ia, ib = CYCLE.index(a), CYCLE.index(b)
    if ia == ib:
        return "同"
    if (ia + 1) % 5 == ib:
        return "生"       # a produces b
    if (ib + 1) % 5 == ia:
        return "受生"     # b produces a
    if (ia + 2) % 5 == ib:
        return "克"       # a overcomes b
    if (ib + 2) % 5 == ia:
        return "受克"     # b overcomes a
    raise AssertionError((a, b))


def verify() -> None:
    rows = load()
    assert len(rows) == 18
    for row in rows:
        c, b = row["颜色行"], row["部位行"]
        t = SEASONS[row["季名"]]
        assert relation(c, b) == row["色对部"], (row, relation(c, b))
        assert relation(c, t) == row["色对令"], (row, relation(c, t))
    # Explicitly guard the two GCA-413 additions: summer wood is drained by
    # producing fire (C生T), while autumn metal overcomes wood (T克C).
    summer = next(r for r in rows if r["条号"] == "D8" and r["季名"] == "夏" and r["颜色行"] == "木")
    autumn = next(r for r in rows if r["条号"] == "D8" and r["季名"] == "秋" and r["颜色行"] == "木")
    assert summer["色对令"] == "生"
    assert autumn["色对令"] == "受克"

    print("PASS: all 18 V10 seasonal pairs retain directed C-B and C-T relations.")
    print("      D8 summer C生T (木气受泄); D8 autumn T克C (木气受克).")


if __name__ == "__main__":
    verify()
