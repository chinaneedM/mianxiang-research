#!/usr/bin/env python3
"""Validate the two-step F-T / T-C reference-object and output crosswalk."""
from __future__ import annotations

import csv
from pathlib import Path

BASE = Path(__file__).resolve().parent
DATA = BASE / "GONGDU-V13-TWO-STEP-REFERENCE-AND-OUTPUT-R1.csv"

EXPECTED = {
    "生我": ("T生F", "C生T", "生我之时令", "生时令之气色", "不吉", "不吉", "死", "死气"),
    "我克": ("F克T", "T克C", "我克之时令", "时令所克之气色", "次之", "次之", "废", "废气"),
    "克我": ("T克F", "C克T", "克我之时令", "克时令之气色", "又次之", "又次之", "囚", "囚气"),
    "我生": ("F生T", "T生C", "我生之时令", "时令所生之气色", "大吉", "大旺", "旺", "吐气"),
    "同我": ("F与T同", "T与C同", "同我之时令", "同时令之气色", "次之", "次之", "相", "相气"),
}


def verify() -> None:
    with DATA.open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 5
    assert {r["五关系"] for r in rows} == set(EXPECTED)
    for r in rows:
        e = EXPECTED[r["五关系"]]
        observed = (
            r["第一步有向关系F—T"],
            r["第二步有向关系T—C"],
            r["第一步原句关系短语"],
            r["第二步原句关系短语"],
            r["第一步总说结果"],
            r["第二步总说结果"],
            r["125段分例词"],
            r["338卷末类名"],
        )
        assert observed == e, (r["五关系"], observed, e)
        assert r["第一步“我”"] == "形质F"
        assert r["第二步“我”"] == "时令T"

    print("PASS: five relation classes; first-step I=F, second-step I=T.")
    print("      the 我生 output difference (大吉 vs 大旺) remains explicit.")


if __name__ == "__main__":
    verify()
