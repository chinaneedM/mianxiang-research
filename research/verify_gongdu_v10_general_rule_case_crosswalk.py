#!/usr/bin/env python3
"""Check the 18 V10 cases against the generic double/single/no-harm rule buckets."""
from __future__ import annotations

import csv
from collections import Counter
from pathlib import Path

BASE = Path(__file__).resolve().parent
DATA = BASE / "GONGDU-V10-GENERAL-RULE-CASE-CROSSWALK-R1.csv"
DIRECTED = BASE / "GONGDU-V10-THREE-NODE-DIRECTED-RELATIONS-R1.csv"


def load(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def classify(cb: str, ct: str) -> str:
    if cb == "C克B" and ct == "C克T":
        return "双克"
    if cb == "C克B":
        return "单克部位"
    if ct == "C克T":
        return "单克时令"
    if cb == "同" and ct in {"T生C", "同"}:
        return "候选相同相生"
    return "未归入相同相生"


def verify() -> None:
    rows = load(DATA)
    directed = load(DIRECTED)
    assert len(rows) == len(directed) == 18
    counts = Counter(r["总则类别"] for r in rows)
    assert counts == {
        "双克": 2,
        "单克部位": 10,
        "单克时令": 1,
        "候选相同相生": 2,
        "未归入相同相生": 3,
    }

    for row in rows:
        source = next(r for r in directed if r["条目"] == row["条目"])
        assert row["C-B有向关系"] == source["C相对B有向关系"]
        assert row["C-T有向关系"] == source["C相对T有向关系"]
        assert row["总则类别"] == classify(row["C-B有向关系"], row["C-T有向关系"])

    assert {r["条目"] for r in rows if r["总则类别"] == "双克"} == {"D9冬黄", "C22冬黄"}
    assert {r["条目"] for r in rows if r["总则类别"] == "单克时令"} == {"D9夏黑"}
    assert {r["条目"] for r in rows if r["总则类别"] == "候选相同相生"} == {"D9秋黑", "D9冬黑"}
    assert {r["条目"] for r in rows if r["总则类别"] == "未归入相同相生"} == {"D8冬黑", "D8春黑", "D9春黑"}

    print("PASS: 18 cases mapped to 2 double, 10 body-only, 1 season-only,")
    print("      2 candidate same/generative, and 3 unclassified combinations.")
    print("      generic buckets remain separate from each instance's original outcome.")


if __name__ == "__main__":
    verify()
