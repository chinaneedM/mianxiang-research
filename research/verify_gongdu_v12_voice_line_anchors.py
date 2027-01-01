#!/usr/bin/env python3
"""Validate the ten volume-12 voice-category line anchors."""
from __future__ import annotations

import csv
from collections import Counter
from pathlib import Path

BASE = Path(__file__).resolve().parent


def load(name: str) -> list[dict[str, str]]:
    with (BASE / name).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def verify() -> None:
    anchors = load("GONGDU-V12-VOICE-LINE-ANCHORS-R1.csv")
    clauses = load("GONGDU-VOICE-FORM-CLOSINGS-R1.csv")
    assert len(anchors) == 10
    assert len(clauses) == 50
    counts = Counter(r["条序"] for r in clauses)
    assert len(counts) == 10 and set(counts.values()) == {5}

    previous_end = 6573
    for i, row in enumerate(anchors, start=1):
        assert row["条序"] == str(i)
        start, end = int(row["解析行起"]), int(row["解析行止"])
        assert start == previous_end + 1, (i, start, previous_end)
        assert end >= start
        previous_end = end
        source = next(r for r in clauses if r["条序"] == str(i))
        assert row["总列"] == source["总列"]
        assert row["小题"] == source["小题"]
        assert row["承句"] == source["承句"]
    assert previous_end == 6673

    print("PASS: 10 voice categories; 50 five-form entries;")
    print("      S-194 parser lines 6574–6673 are continuously anchored.")


if __name__ == "__main__":
    verify()
