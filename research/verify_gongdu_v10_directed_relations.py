#!/usr/bin/env python3
"""Validate directed five-element edges in the V10 B-C-T evidence table."""
from __future__ import annotations

import csv
from pathlib import Path

BASE = Path(__file__).resolve().parent
DATA = BASE / "GONGDU-V10-THREE-NODE-DIRECTED-RELATIONS-R1.csv"
CYCLE = "木火土金水"


def relation(source: str, target: str, source_label: str, target_label: str) -> str:
    delta = (CYCLE.index(target) - CYCLE.index(source)) % 5
    if delta == 0:
        return "同"
    if delta == 1:
        return f"{source_label}生{target_label}"
    if delta == 2:
        return f"{source_label}克{target_label}"
    if delta == 3:
        return f"{target_label}克{source_label}"
    if delta == 4:
        return f"{target_label}生{source_label}"
    raise AssertionError(delta)


def verify() -> None:
    with DATA.open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 18
    assert sum(r["条目"].startswith("D8") for r in rows) == 6
    assert sum(r["条目"].startswith("D9") for r in rows) == 8
    assert sum(r["条目"].startswith("C22") for r in rows) == 4

    for r in rows:
        cb = relation(r["气色五行"], r["部位五行"], "C", "B")
        ct = relation(r["气色五行"], r["时令五行"], "C", "T")
        assert cb == r["C相对B有向关系"], (r["条目"], cb, r["C相对B有向关系"])
        assert ct == r["C相对T有向关系"], (r["条目"], ct, r["C相对T有向关系"])
        if cb == "同":
            assert r["C-B施事者"] == r["C-B受事者"] == "不适用（同气）"
        elif cb.startswith("C"):
            assert r["C-B施事者"] == "C" and r["C-B受事者"] == "B"
        else:
            assert r["C-B施事者"] == "B" and r["C-B受事者"] == "C"
        if ct == "同":
            assert r["C-T施事者"] == r["C-T受事者"] == "不适用（同气）"
        elif ct.startswith("C"):
            assert r["C-T施事者"] == "C" and r["C-T受事者"] == "T"
        else:
            assert r["C-T施事者"] == "T" and r["C-T受事者"] == "C"
        assert r["解析行范围"]

    black = {r["时令"]: r for r in rows if r["条目"].startswith("D9") and r["气色C"] == "黑惨"}
    assert black["春令"]["C相对T有向关系"] == "C生T"
    assert black["夏令"]["C相对T有向关系"] == "C克T"
    assert black["秋令"]["C相对T有向关系"] == "T生C"
    assert black["冬令"]["C相对T有向关系"] == "同"
    assert black["春令"]["条内结论"] == black["夏令"]["条内结论"]
    assert black["秋令"]["条内结论"] == black["冬令"]["条内结论"]

    d8_summer = next(r for r in rows if r["条目"] == "D8夏青")
    d8_autumn = next(r for r in rows if r["条目"] == "D8秋青")
    assert d8_summer["C相对T有向关系"] == "C生T"
    assert d8_summer["条内结论"] == "木气受泄，主不大害"
    assert d8_autumn["C相对T有向关系"] == "T克C"
    assert d8_autumn["条内结论"] == "木气受克，虽有疾厄而不至危险"

    print("PASS: 18 directed B-C-T cases; D8=6, D9=8, C22=4.")
    print("      D8 summer release/autumn control and D9 black seasonal groups verified.")


if __name__ == "__main__":
    verify()
