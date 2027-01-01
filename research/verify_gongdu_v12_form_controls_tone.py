#!/usr/bin/env python3
"""Validate the ten form-controls-tone exception anchors in volume 12."""
from __future__ import annotations

import csv
from pathlib import Path

BASE = Path(__file__).resolve().parent


def load(name: str) -> list[dict[str, str]]:
    with (BASE / name).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def verify() -> None:
    exceptions = load("GONGDU-V12-FORM-CONTROLS-TONE-EXCEPTIONS-R1.csv")
    anchors = load("GONGDU-V12-VOICE-LINE-ANCHORS-R1.csv")
    base = load("GONGDU-VOICE-FORM-CLOSINGS-R1.csv")
    assert len(exceptions) == 10
    assert len(anchors) == 10
    assert len(base) == 50

    for row in exceptions:
        group = row["条序"]
        source = next(r for r in base if r["条序"] == group and r["形行"] == row["控制音行的形五行"])
        assert source["结语"] == row["原文结语"]
        anchor = next(r for r in anchors if r["条序"] == group)
        start, end = int(row["解析行起"]), int(row["解析行止"])
        assert int(anchor["解析行起"]) <= start <= end <= int(anchor["解析行止"])

        if int(group) <= 5:
            assert "得分数" in row["原文结语"]
        else:
            assert "减少分数" in row["原文结语"]

    assert all("得分数" in r["原文结语"] for r in exceptions[:5])
    assert all("减少分数" in r["原文结语"] for r in exceptions[5:])
    print("PASS: same form-controls-tone relation is gain in the first five voices")
    print("      and reduction in the latter five; all ten anchors match source rows.")


if __name__ == "__main__":
    verify()
