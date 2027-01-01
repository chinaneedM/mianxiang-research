#!/usr/bin/env python3
"""Validate the known volume-13 exception anchors against the line-anchor index."""
from __future__ import annotations

import csv
from collections import Counter
from pathlib import Path

BASE = Path(__file__).resolve().parent


def load(name: str) -> list[dict[str, str]]:
    with (BASE / name).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def verify() -> None:
    anchors = load("GONGDU-FIVE-ELEMENT-SEASONAL-LINE-ANCHORS-R1.csv")
    exceptions = load("GONGDU-V13-EXCEPTION-ANCHORS-R1.csv")
    assert len(anchors) == 25
    assert len(exceptions) == 12

    counts = Counter(r["异常类型"] for r in exceptions)
    assert counts["配对反序"] == 4
    assert counts["白莹第二步例外"] == 4
    assert counts["分释句法不整齐"] == 3
    assert counts["分释句法不整齐／版本异文"] == 1

    bounds = [(int(r["PDF解析行起"]), int(r["PDF解析行止"])) for r in anchors]
    for row in exceptions:
        spans = row["解析行范围"].split("；")
        for span in spans:
            parts = span.split("–")
            assert len(parts) == 2, (row, span)
            start, end = map(int, parts)
            assert start <= end
            assert any(a <= start and end <= b for a, b in bounds), (row, span)

    white = [r for r in exceptions if r["异常类型"] == "白莹第二步例外"]
    assert {(r["卷十三条序"], r["时令"]) for r in white} == {
        ("三", "春"), ("三", "夏"), ("七", "春"), ("七", "夏")
    }
    print("PASS: 12 exception anchors; 4 white-color exceptions;")
    print("      all cited line ranges fall within the 25 clause anchors.")


if __name__ == "__main__":
    verify()
