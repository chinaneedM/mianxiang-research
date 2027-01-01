#!/usr/bin/env python3
"""Cross-check key physical-page and parser-line anchors across volumes 8, 10, 12, 13."""
from __future__ import annotations

import csv
from pathlib import Path

BASE = Path(__file__).resolve().parent


def load(name: str) -> list[dict[str, str]]:
    with (BASE / name).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def verify() -> None:
    matrix = load("GONGDU-CROSS-VOLUME-RELATION-SEMANTICS-R1.csv")
    v8 = [r for r in matrix if r["卷次"] == "卷八"]
    assert len(v8) == 20
    assert all("物理页190" in r["物理页"] or "190" in r["物理页"] for r in v8)
    assert all("解析行冲突" in r["解析行"] for r in v8)

    v8_alternatives = load("GONGDU-V8-FIVE-FORMS-SUBJECT-ALTERNATIVES-R1.csv")
    assert len(v8_alternatives) == 5
    assert all("待统一" in r["解析行"] for r in v8_alternatives)

    scope = load("GONGDU-FIVE-ELEMENT-RELATION-SCOPE-INDEX-R1.csv")
    d8 = next(r for r in scope if r["section"] == "卷十·D8宝仓")
    d9 = next(r for r in scope if r["section"] == "卷十·D9命符")
    c22 = next(r for r in scope if r["section"] == "卷十·C22")
    assert d8["line_range"] == "5783-5793"
    assert d9["line_range"] == "5794-5801"
    assert c22["line_range"] == "5633-5640"
    assert c22["pdf_physical_page"] == "236–237"

    v10 = load("GONGDU-V10-THREE-NODE-RELATION-SCHEMA-R1.csv")
    assert len(v10) == 18
    assert all(r["解析行范围"] for r in v10)
    assert {r["解析行范围"] for r in v10 if r["条目"].startswith("C22")} == {"5633–5640"}

    v12 = load("GONGDU-V12-VOICE-LINE-ANCHORS-R1.csv")
    assert len(v12) == 10
    previous = 6573
    for r in v12:
        start, end = int(r["解析行起"]), int(r["解析行止"])
        assert start == previous + 1
        assert end >= start
        previous = end
    assert previous == 6673

    v13 = load("GONGDU-FIVE-ELEMENT-SEASONAL-LINE-ANCHORS-R1.csv")
    assert len(v13) == 25
    previous = 7765
    for r in v13:
        start, end = int(r["PDF解析行起"]), int(r["PDF解析行止"])
        assert start == previous + 1
        assert end >= start
        previous = end
    assert previous == 8033

    print("PASS: V8 page anchor preserved with parser-line conflict explicitly flagged.")
    print("      V10 D8/D9/C22 line/page anchors agree with the scope index.")
    print("      V12 lines 6574–6673 and V13 lines 7766–8033 are continuous.")


if __name__ == "__main__":
    verify()
